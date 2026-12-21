import threading
from datetime import datetime

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import House, Quote, User, UserRole
from app.services import quotes as quote_service
from app.services.errors import ConflictError
from tests.support import accept_quote as accept
from tests.support import as_user, create_house, make_user
from tests.support import send_quote as send


@pytest.fixture
def installers(db):
    return [make_user(db, f"inst{i}@example.com", UserRole.INSTALLER) for i in range(3)]


@pytest.fixture
def house_with_quotes(client, homeowner, installers):
    house = create_house(client, homeowner)
    a, b, c = installers
    q = {
        "a": send(
            client, house["id"], a, total_price="21000", system_size_kw="7.5", warranty_years=25
        ),
        "b": send(
            client, house["id"], b, total_price="18000", system_size_kw="6", warranty_years=10
        ),
        "c": send(
            client, house["id"], c, total_price="26000", system_size_kw="10", warranty_years=30
        ),
    }
    return house, q


def statuses(client, homeowner, house_id) -> dict[int, str]:
    res = client.get(f"/api/houses/{house_id}/quotes", headers=as_user(homeowner))
    return {x["id"]: x["status"] for x in res.json()}


def test_accept_closes_project_and_declines_others(
    client, homeowner, installers, house_with_quotes
):
    house, q = house_with_quotes
    res = accept(client, q["a"], homeowner)
    assert res.status_code == 200
    assert res.json()["status"] == "accepted"

    assert statuses(client, homeowner, house["id"]) == {
        q["a"]["id"]: "accepted",
        q["b"]["id"]: "declined",
        q["c"]["id"]: "declined",
    }
    detail = client.get(f"/api/houses/mine/{house['id']}", headers=as_user(homeowner)).json()
    assert detail["status"] == "closed"


def test_concurrent_accepts_produce_one_winner(engine):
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
        owner_id, house_id = owner.id, house.id
        seen = [(q.id, q.updated_at) for q in quotes]

    barrier = threading.Barrier(len(seen))
    results: list[str] = []

    def worker(quote_id: int, version: datetime):
        with Session(engine) as s:
            owner = s.get(User, owner_id)
            barrier.wait()
            try:
                quote_service.accept_quote(s, quote_id, owner, expected_updated_at=version)
                results.append("ok")
            except ConflictError:
                results.append("conflict")

    try:
        threads = [threading.Thread(target=worker, args=pair) for pair in seen]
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
