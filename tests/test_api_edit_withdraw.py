import threading

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import House, Quote, User, UserRole
from app.schemas.quote import QuoteCreate
from app.services import quotes as quote_service
from app.services.errors import ConflictError
from tests.support import QUOTE, as_user, create_house
from tests.support import send_quote as send


@pytest.fixture
def house(client, homeowner):
    return create_house(client, homeowner)


def edit(client, quote_id, installer, **overrides):
    return client.put(f"/api/quotes/{quote_id}", json=QUOTE | overrides, headers=as_user(installer))


def compare(client, house_id, homeowner) -> list[dict]:
    res = client.get(f"/api/houses/{house_id}/quotes", headers=as_user(homeowner))
    assert res.status_code == 200
    return res.json()


def accept(client, quote_id, homeowner, expected_updated_at):
    return client.post(
        f"/api/quotes/{quote_id}/accept",
        headers=as_user(homeowner),
        json={"expected_updated_at": expected_updated_at},
    )


def test_accept_refused_if_quote_changed_since_seen(client, homeowner, installer, house):
    quote = send(client, house["id"], installer)
    seen = compare(client, house["id"], homeowner)[0]
    assert edit(client, quote["id"], installer, total_price="30000").status_code == 200

    res = accept(client, quote["id"], homeowner, seen["updated_at"])
    assert res.status_code == 409
    assert res.json()["code"] == "quote_changed"
    assert "changed this quote" in res.json()["detail"]

    fresh = compare(client, house["id"], homeowner)[0]
    assert fresh["status"] == "pending" and fresh["total_price"] == "30000.00"
    detail = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert detail["status"] == "open"

    assert accept(client, quote["id"], homeowner, fresh["updated_at"]).status_code == 200


@pytest.mark.parametrize("action", ["withdraw", "edit"])
def test_change_racing_accept_has_one_outcome(engine, action):
    with Session(engine) as s:
        owner = User(
            email="race2-owner@example.com", password_hash="x", name="o", role=UserRole.HOMEOWNER
        )
        inst = User(
            email="race2-inst@example.com", password_hash="x", name="i", role=UserRole.INSTALLER
        )
        s.add_all([owner, inst])
        s.flush()
        house = House(
            owner_id=owner.id,
            street_address="2 Race St",
            zip_code="10001",
            state="NY",
            avg_monthly_bill=100,
            roof_type="flat",
        )
        s.add(house)
        s.flush()
        quote = Quote(
            house_id=house.id,
            installer_id=inst.id,
            system_size_kw=5,
            total_price=10000,
            panel_manufacturer="X",
            panel_count=10,
            warranty_years=10,
            annual_production_kwh=5000,
        )
        s.add(quote)
        s.commit()
        owner_id, inst_id, house_id, quote_id = owner.id, inst.id, house.id, quote.id
        seen_version = quote.updated_at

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
        owner = s.get(User, owner_id)
        quote_service.accept_quote(s, quote_id, owner, expected_updated_at=seen_version)

    def change(s):
        installer = s.get(User, inst_id)
        if action == "withdraw":
            quote_service.withdraw_quote(s, quote_id, installer)
        else:
            data = QuoteCreate(**(QUOTE | {"total_price": "1"}))
            quote_service.update_quote(s, quote_id, installer, data)

    try:
        threads = [
            threading.Thread(target=run, args=("accept", accept)),
            threading.Thread(target=run, args=("change", change)),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        with Session(engine) as s:
            final = s.get(Quote, quote_id)
            assert final is not None
            assert sorted(results.values()) == ["conflict", "ok"]
            if results["accept"] == "ok":
                assert final.status == "accepted"
                assert final.total_price == 10000
            elif action == "withdraw":
                assert final.status == "withdrawn"
            else:
                assert final.status == "pending"
                assert final.total_price == 1
    finally:
        with Session(engine) as s:
            s.execute(delete(House).where(House.id == house_id))
            s.execute(delete(User).where(User.email.like("race2-%")))
            s.commit()
