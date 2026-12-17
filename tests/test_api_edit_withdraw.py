import threading

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import House, Quote, User, UserRole
from app.schemas.quote import QuoteCreate
from app.services import quotes as quote_service
from app.services.errors import ConflictError
from tests.test_api_houses_quotes import QUOTE, as_user, create_house, make_user


@pytest.fixture
def homeowner(db):
    return make_user(db, "home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def installer(db):
    return make_user(db, "installer@example.com", UserRole.INSTALLER)


@pytest.fixture
def other_installer(db):
    return make_user(db, "other-installer@example.com", UserRole.INSTALLER)


@pytest.fixture
def house(client, homeowner):
    return create_house(client, homeowner)


def send(client, house_id, installer, **overrides) -> dict:
    res = client.post(f"/api/houses/{house_id}/quotes", json=QUOTE | overrides,
                      headers=as_user(installer))
    assert res.status_code == 201, res.json()
    return res.json()


def edit(client, quote_id, installer, **overrides):
    return client.put(f"/api/quotes/{quote_id}", json=QUOTE | overrides,
                      headers=as_user(installer))


def withdraw(client, quote_id, user):
    return client.post(f"/api/quotes/{quote_id}/withdraw", headers=as_user(user))


def compare(client, house_id, homeowner) -> list[dict]:
    res = client.get(f"/api/houses/{house_id}/quotes", headers=as_user(homeowner))
    assert res.status_code == 200
    return res.json()


# ---------- edit ----------


def test_edit_pending_quote(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)

    res = edit(client, quote["id"], installer, total_price="24000", system_size_kw="8",
               warranty_years=30, message="")
    assert res.status_code == 200, res.json()
    body = res.json()
    assert body["total_price"] == "24000.00"
    assert body["system_size_kw"] == "8.00"
    assert body["price_per_watt"] == "3.00"  # recomputed: 24000 / 8000 W
    assert body["warranty_years"] == 30
    assert body["message"] is None
    assert body["status"] == "pending"
    assert body["house"]["id"] == house["id"]

    seen = compare(client, house["id"], homeowner)
    assert seen[0]["total_price"] == "24000.00"


def test_edit_validates_values(client, installer, house):
    quote = send(client, house["id"], installer)
    res = edit(client, quote["id"], installer, system_size_kw="0", total_price="-5")
    assert res.status_code == 422
    fields = {e["field"] for e in res.json()["errors"]}
    assert fields == {"system_size_kw", "total_price"}


def test_cannot_edit_someone_elses_quote(client, installer, other_installer, house):
    quote = send(client, house["id"], installer)
    assert edit(client, quote["id"], other_installer).status_code == 404
    assert withdraw(client, quote["id"], other_installer).status_code == 404


def test_homeowner_cannot_edit_or_withdraw(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    assert edit(client, quote["id"], homeowner).status_code == 403
    assert withdraw(client, quote["id"], homeowner).status_code == 403


def test_edit_missing_quote(client, installer):
    assert edit(client, 999999, installer).status_code == 404
    assert withdraw(client, 999999, installer).status_code == 404


def test_cannot_edit_or_withdraw_after_decision(client, homeowner, installer, other_installer, house):
    winner = send(client, house["id"], installer)
    loser = send(client, house["id"], other_installer)
    accept = client.post(f"/api/quotes/{winner['id']}/accept", headers=as_user(homeowner))
    assert accept.status_code == 200

    res = edit(client, winner["id"], installer, total_price="1")
    assert res.status_code == 409
    assert res.json()["detail"] == "Only pending quotes can be edited (this one is accepted)"
    res = withdraw(client, loser["id"], other_installer)
    assert res.status_code == 409
    assert res.json()["detail"] == "Only pending quotes can be withdrawn (this one is declined)"


# ---------- withdraw ----------


def test_withdraw_hides_quote_from_homeowner(client, homeowner, installer, other_installer, house):
    mine = send(client, house["id"], installer)
    send(client, house["id"], other_installer)

    res = withdraw(client, mine["id"], installer)
    assert res.status_code == 200
    assert res.json()["status"] == "withdrawn"

    assert mine["id"] not in [q["id"] for q in compare(client, house["id"], homeowner)]
    detail = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert detail["quote_count"] == 1

    # The installer still sees it in their list, marked withdrawn.
    own = client.get("/api/quotes/mine", headers=as_user(installer)).json()
    assert [(q["id"], q["status"]) for q in own] == [(mine["id"], "withdrawn")]


def test_withdrawn_quote_cannot_be_edited_withdrawn_or_accepted(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    assert withdraw(client, quote["id"], installer).status_code == 200

    assert edit(client, quote["id"], installer).status_code == 409
    assert withdraw(client, quote["id"], installer).status_code == 409
    accept = client.post(f"/api/quotes/{quote['id']}/accept", headers=as_user(homeowner))
    assert accept.status_code == 409


def test_installer_can_quote_again_after_withdrawing(client, installer, house):
    first = send(client, house["id"], installer)
    withdraw(client, first["id"], installer)
    second = send(client, house["id"], installer, total_price="19000")
    assert second["status"] == "pending"


# ---------- accepting a quote that changed meanwhile ----------


def accept(client, quote_id, homeowner, expected_updated_at):
    return client.post(f"/api/quotes/{quote_id}/accept", headers=as_user(homeowner),
                       json={"expected_updated_at": expected_updated_at})


def test_accept_with_current_version(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    seen = compare(client, house["id"], homeowner)[0]
    res = accept(client, quote["id"], homeowner, seen["updated_at"])
    assert res.status_code == 200, res.json()
    assert res.json()["status"] == "accepted"


def test_accept_refused_if_quote_changed_since_seen(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    seen = compare(client, house["id"], homeowner)[0]
    assert edit(client, quote["id"], installer, total_price="30000").status_code == 200

    res = accept(client, quote["id"], homeowner, seen["updated_at"])
    assert res.status_code == 409
    assert res.json()["code"] == "quote_changed"
    assert "changed this quote" in res.json()["detail"]

    # Nothing happened: still pending, project still open.
    fresh = compare(client, house["id"], homeowner)[0]
    assert fresh["status"] == "pending" and fresh["total_price"] == "30000.00"
    detail = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert detail["status"] == "open"

    # After reviewing the new values, accepting works.
    assert accept(client, quote["id"], homeowner, fresh["updated_at"]).status_code == 200


def test_other_errors_have_no_code(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    withdraw(client, quote["id"], installer)
    res = accept(client, quote["id"], homeowner, quote["updated_at"])
    assert res.status_code == 409
    assert "code" not in res.json()  # withdrawn wins over "changed": it can't be accepted at all


def test_accept_rejects_bad_timestamp(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    res = accept(client, quote["id"], homeowner, "yesterday")
    assert res.status_code == 422
    assert res.json()["errors"][0]["field"] == "expected_updated_at"


# ---------- concurrency: withdraw/edit vs accept ----------


@pytest.mark.parametrize("action", ["withdraw", "edit"])
def test_change_racing_accept_has_one_outcome(engine, action):
    """Installer changes a quote while the homeowner accepts it: exactly one of them wins."""
    with Session(engine) as s:
        owner = User(email="race2-owner@example.com", password_hash="x", name="o",
                     role=UserRole.HOMEOWNER)
        inst = User(email="race2-inst@example.com", password_hash="x", name="i",
                    role=UserRole.INSTALLER)
        s.add_all([owner, inst])
        s.flush()
        house = House(owner_id=owner.id, street_address="2 Race St", zip_code="10001",
                      state="NY", avg_monthly_bill=100, roof_type="flat")
        s.add(house)
        s.flush()
        quote = Quote(house_id=house.id, installer_id=inst.id, system_size_kw=5,
                      total_price=10000, panel_manufacturer="X", panel_count=10,
                      warranty_years=10, annual_production_kwh=5000)
        s.add(quote)
        s.commit()
        owner_id, inst_id, house_id, quote_id = owner.id, inst.id, house.id, quote.id

    barrier = threading.Barrier(2)
    results: dict[str, str] = {}

    def run(name, fn):
        with Session(engine) as s:
            barrier.wait()
            try:
                fn(s)
                results[name] = "ok"
            except ConflictError:
                results[name] = "conflict"

    def accept(s):
        quote_service.accept_quote(s, quote_id, s.get(User, owner_id))

    def change(s):
        installer = s.get(User, inst_id)
        if action == "withdraw":
            quote_service.withdraw_quote(s, quote_id, installer)
        else:
            data = QuoteCreate(**(QUOTE | {"total_price": "1"}))
            quote_service.update_quote(s, quote_id, installer, data)

    try:
        threads = [threading.Thread(target=run, args=("accept", accept)),
                   threading.Thread(target=run, args=("change", change))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        with Session(engine) as s:
            final = s.get(Quote, quote_id)
            if action == "withdraw":
                # Either accepted (withdraw lost) or withdrawn (accept lost), never both "ok".
                assert sorted(results.values()) == ["conflict", "ok"]
                expected = "accepted" if results["accept"] == "ok" else "withdrawn"
                assert final.status == expected
            else:
                # The accept always succeeds; the edit either landed before it or was refused.
                assert results["accept"] == "ok"
                assert final.status == "accepted"
                if results["change"] == "ok":
                    assert final.total_price == 1
                else:
                    assert final.total_price == 10000
    finally:
        with Session(engine) as s:
            s.execute(delete(House).where(House.id == house_id))
            s.execute(delete(User).where(User.email.like("race2-%")))
            s.commit()
