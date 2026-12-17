import threading

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import House, Quote, User, UserRole
from app.services import quotes as quote_service
from app.services.errors import ConflictError
from tests.support import HOUSE, QUOTE, as_user, create_house, make_user
from tests.support import send_quote as send


@pytest.fixture
def installers(db):
    return [make_user(db, f"inst{i}@example.com", UserRole.INSTALLER) for i in range(3)]


@pytest.fixture
def house_with_quotes(client, homeowner, installers):
    """Three quotes that order differently by price, price per watt and warranty."""
    house = create_house(client, homeowner)
    a, b, c = installers
    q = {
        # 21000 / 7500 W = 2.80 $/W, 25 yrs
        "a": send(
            client, house["id"], a, total_price="21000", system_size_kw="7.5", warranty_years=25
        ),
        # 18000 / 6000 W = 3.00 $/W, 10 yrs: cheapest in total, most expensive per watt
        "b": send(
            client, house["id"], b, total_price="18000", system_size_kw="6", warranty_years=10
        ),
        # 26000 / 10000 W = 2.60 $/W, 30 yrs: most expensive in total, best per watt and warranty
        "c": send(
            client, house["id"], c, total_price="26000", system_size_kw="10", warranty_years=30
        ),
    }
    return house, q


def ids(res) -> list[int]:
    return [q["id"] for q in res.json()]


# ---------- comparing ----------


@pytest.mark.parametrize(
    "sort, order",
    [
        (None, "bac"),  # default: total price, ascending
        ("total_price", "bac"),
        ("price_per_watt", "cab"),
        ("warranty", "cab"),  # longest warranty first
    ],
)
def test_compare_sorted(client, homeowner, house_with_quotes, sort, order):
    house, q = house_with_quotes
    params = {"sort": sort} if sort else {}
    res = client.get(f"/api/houses/{house['id']}/quotes", params=params, headers=as_user(homeowner))
    assert res.status_code == 200
    assert ids(res) == [q[k]["id"] for k in order]


def test_compare_includes_installer_and_price_per_watt(client, homeowner, house_with_quotes):
    house, q = house_with_quotes
    res = client.get(f"/api/houses/{house['id']}/quotes", headers=as_user(homeowner)).json()
    assert {x["price_per_watt"] for x in res} == {"2.80", "3.00", "2.60"}
    assert res[0]["installer"] == {"id": res[0]["installer"]["id"], "name": "inst1@example.com"}


def test_compare_rejects_unknown_sort(client, homeowner, house_with_quotes):
    house, _ = house_with_quotes
    res = client.get(
        f"/api/houses/{house['id']}/quotes", params={"sort": "cheapest"}, headers=as_user(homeowner)
    )
    assert res.status_code == 422


def test_compare_hides_withdrawn(client, db, homeowner, house_with_quotes):
    house, q = house_with_quotes
    db.get(Quote, q["a"]["id"]).status = "withdrawn"
    db.flush()
    res = client.get(f"/api/houses/{house['id']}/quotes", headers=as_user(homeowner))
    assert q["a"]["id"] not in ids(res)


def test_other_homeowner_cannot_see_quotes(client, db, house_with_quotes):
    house, _ = house_with_quotes
    stranger = make_user(db, "stranger@example.com", UserRole.HOMEOWNER)
    res = client.get(f"/api/houses/{house['id']}/quotes", headers=as_user(stranger))
    assert res.status_code == 404
    res = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(stranger))
    assert res.status_code == 404


def test_installer_cannot_compare(client, installers, house_with_quotes):
    house, _ = house_with_quotes
    res = client.get(f"/api/houses/{house['id']}/quotes", headers=as_user(installers[0]))
    assert res.status_code == 403


def test_owner_house_detail(client, homeowner, house_with_quotes):
    house, _ = house_with_quotes
    res = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert res["street_address"] == HOUSE["street_address"]
    assert res["quote_count"] == 3


# ---------- accepting ----------


def statuses(client, homeowner, house_id) -> dict[int, str]:
    res = client.get(f"/api/houses/{house_id}/quotes", headers=as_user(homeowner))
    return {x["id"]: x["status"] for x in res.json()}


def test_accept_closes_project_and_declines_others(
    client, homeowner, installers, house_with_quotes
):
    house, q = house_with_quotes
    res = client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    assert res.status_code == 200
    assert res.json()["status"] == "accepted"

    assert statuses(client, homeowner, house["id"]) == {
        q["a"]["id"]: "accepted",
        q["b"]["id"]: "declined",  # other installers
        q["c"]["id"]: "declined",
    }
    detail = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert detail["status"] == "closed"


def test_accept_declines_same_installers_alternatives(client, homeowner, installers):
    house = create_house(client, homeowner)
    first = send(client, house["id"], installers[0])
    alternative = send(client, house["id"], installers[0], system_size_kw="9", total_price="24300")
    client.post(f"/api/quotes/{first['id']}/accept", headers=as_user(homeowner))
    assert statuses(client, homeowner, house["id"])[alternative["id"]] == "declined"


def test_accept_leaves_withdrawn_alone(client, db, homeowner, house_with_quotes):
    house, q = house_with_quotes
    db.get(Quote, q["b"]["id"]).status = "withdrawn"
    db.flush()
    client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    db.expire_all()
    assert db.get(Quote, q["b"]["id"]).status == "withdrawn"


def test_cannot_accept_second_quote(client, homeowner, house_with_quotes):
    house, q = house_with_quotes
    client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    res = client.post(f"/api/quotes/{q['b']['id']}/accept", headers=as_user(homeowner))
    assert res.status_code == 409
    assert "already closed" in res.json()["detail"]


def test_cannot_accept_withdrawn_quote(client, db, homeowner, house_with_quotes):
    house, q = house_with_quotes
    db.get(Quote, q["a"]["id"]).status = "withdrawn"
    db.flush()
    res = client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    assert res.status_code == 409
    assert res.json()["detail"] == "Only pending quotes can be accepted (this one is withdrawn)"


def test_closed_project_takes_no_new_quotes_after_accept(
    client, homeowner, installers, house_with_quotes
):
    house, q = house_with_quotes
    client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    res = client.post(
        f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installers[1])
    )
    assert res.status_code == 409


def test_accepted_installer_now_sees_address(client, homeowner, installers, house_with_quotes):
    house, q = house_with_quotes
    client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(homeowner))
    winner = client.get(f"/api/houses/{house['id']}", headers=as_user(installers[0])).json()
    loser = client.get(f"/api/houses/{house['id']}", headers=as_user(installers[1])).json()
    assert winner["street_address"] == HOUSE["street_address"]
    assert loser["street_address"] is None


def test_only_owner_can_accept(client, db, installers, house_with_quotes):
    _, q = house_with_quotes
    stranger = make_user(db, "stranger@example.com", UserRole.HOMEOWNER)
    assert (
        client.post(f"/api/quotes/{q['a']['id']}/accept", headers=as_user(stranger)).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/quotes/{q['a']['id']}/accept", headers=as_user(installers[0])
        ).status_code
        == 403
    )


def test_accept_missing_quote(client, homeowner):
    assert client.post("/api/quotes/999999/accept", headers=as_user(homeowner)).status_code == 404


# ---------- concurrency: real commits, several connections ----------


def test_concurrent_accepts_produce_one_winner(engine):
    """5 threads accept 5 different quotes on the same house at once → exactly 1 wins."""
    with Session(engine) as s:
        owner = User(
            email="race-owner@example.com", password_hash="x", name="o", role=UserRole.HOMEOWNER
        )
        inst = User(
            email="race-inst@example.com", password_hash="x", name="i", role=UserRole.INSTALLER
        )
        s.add_all([owner, inst])
        s.flush()
        house = House(
            owner_id=owner.id,
            street_address="1 Race St",
            zip_code="10001",
            state="NY",
            avg_monthly_bill=100,
            roof_type="flat",
        )
        s.add(house)
        s.flush()
        quotes = [
            Quote(
                house_id=house.id,
                installer_id=inst.id,
                system_size_kw=5,
                total_price=10000 + i,
                panel_manufacturer="X",
                panel_count=10,
                warranty_years=10,
                annual_production_kwh=5000,
            )
            for i in range(5)
        ]
        s.add_all(quotes)
        s.commit()
        owner_id, house_id, quote_ids = owner.id, house.id, [q.id for q in quotes]

    barrier = threading.Barrier(len(quote_ids))
    results: list[str] = []

    def worker(quote_id: int):
        with Session(engine) as s:
            owner = s.get(User, owner_id)
            barrier.wait()
            try:
                quote_service.accept_quote(s, quote_id, owner)
                results.append("ok")
            except ConflictError:
                results.append("conflict")

    try:
        threads = [threading.Thread(target=worker, args=(qid,)) for qid in quote_ids]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert sorted(results) == ["conflict"] * 4 + ["ok"]
        with Session(engine) as s:
            final = s.scalars(select(Quote.status).where(Quote.house_id == house_id)).all()
            assert sorted(final) == ["accepted"] + ["declined"] * 4
            assert s.get(House, house_id).status == "closed"
    finally:
        with Session(engine) as s:
            s.execute(delete(House).where(House.id == house_id))
            s.execute(delete(User).where(User.email.like("race-%")))
            s.commit()
