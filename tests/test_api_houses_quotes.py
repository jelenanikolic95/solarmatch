from decimal import Decimal

import pytest
from sqlalchemy.orm import Session

from app.models import House, HouseStatus, Quote, QuoteStatus, RoofType, User, UserRole

HOUSE = {
    "street_address": "482 Juniper Lane",
    "zip_code": "92101",
    "state": "ca",
    "avg_monthly_bill": "214.50",
    "roof_type": "asphalt_shingle",
    "note": "South-facing roof",
}

QUOTE = {
    "system_size_kw": "7.5",
    "total_price": "21000",
    "panel_manufacturer": "SunPower",
    "panel_count": 18,
    "warranty_years": 25,
    "annual_production_kwh": 10500,
    "message": "Can start next month",
}


def make_user(db: Session, email: str, role: UserRole) -> User:
    user = User(email=email, password_hash="x", name=email, role=role)
    db.add(user)
    db.flush()
    return user


def as_user(user: User) -> dict[str, str]:
    return {"X-User-Id": str(user.id)}


@pytest.fixture
def homeowner(db):
    return make_user(db, "home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def other_homeowner(db):
    return make_user(db, "other-home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def installer(db):
    return make_user(db, "installer@example.com", UserRole.INSTALLER)


@pytest.fixture
def other_installer(db):
    return make_user(db, "other-installer@example.com", UserRole.INSTALLER)


def create_house(client, owner, **overrides) -> dict:
    res = client.post("/api/houses", json=HOUSE | overrides, headers=as_user(owner))
    assert res.status_code == 201, res.json()
    return res.json()


# ---------- authentication and roles ----------


def test_requires_user(client):
    assert client.post("/api/houses", json=HOUSE).status_code == 401


def test_installer_cannot_create_house(client, installer):
    res = client.post("/api/houses", json=HOUSE, headers=as_user(installer))
    assert res.status_code == 403


def test_homeowner_cannot_browse_or_quote(client, homeowner):
    house = create_house(client, homeowner)
    assert client.get("/api/houses/open", headers=as_user(homeowner)).status_code == 403
    res = client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(homeowner))
    assert res.status_code == 403


# ---------- creating a house ----------


def test_create_house(client, homeowner):
    house = create_house(client, homeowner)
    assert house["state"] == "CA"  # normalized to uppercase
    assert house["avg_monthly_bill"] == "214.50"  # money as an exact string
    assert house["status"] == "open"
    assert house["street_address"] == "482 Juniper Lane"


@pytest.mark.parametrize(
    "field, value, message",
    [
        ("zip_code", "1234", "ZIP code must be exactly 5 digits"),
        ("state", "XX", "State must be a valid two-letter US state code, e.g. CA"),
        ("avg_monthly_bill", "-10", "Input should be greater than 0"),
        ("avg_monthly_bill", "10.123", "Decimal input should have no more than 2 decimal places"),
        ("roof_type", "thatch", None),
        ("street_address", "   ", None),
    ],
)
def test_create_house_rejects_invalid(client, homeowner, field, value, message):
    res = client.post("/api/houses", json=HOUSE | {field: value}, headers=as_user(homeowner))
    assert res.status_code == 422
    body = res.json()
    assert body["detail"] == "Some values are invalid"
    assert body["errors"][0]["field"] == field
    if message:
        assert body["errors"][0]["message"] == message


def test_empty_note_becomes_null(client, homeowner):
    assert create_house(client, homeowner, note="  ")["note"] is None


def test_homeowner_sees_only_own_houses(client, homeowner, other_homeowner):
    mine = create_house(client, homeowner)
    create_house(client, other_homeowner)
    res = client.get("/api/houses/mine", headers=as_user(homeowner))
    assert [h["id"] for h in res.json()] == [mine["id"]]


def test_my_houses_counts_quotes(client, homeowner, installer):
    house = create_house(client, homeowner)
    for _ in range(2):
        client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installer))
    res = client.get("/api/houses/mine", headers=as_user(homeowner))
    assert res.json()[0]["quote_count"] == 2


# ---------- browsing open houses (installer) ----------


def test_browse_hides_street_address(client, homeowner, installer):
    create_house(client, homeowner)
    houses = client.get("/api/houses/open", headers=as_user(installer)).json()
    assert len(houses) == 1
    assert houses[0]["street_address"] is None
    assert houses[0]["zip_code"] == "92101"
    assert "482 Juniper" not in str(houses)


def test_browse_filters_by_state(client, homeowner, installer):
    ca = create_house(client, homeowner, state="CA")
    create_house(client, homeowner, state="TX", zip_code="78701")
    res = client.get("/api/houses/open", params={"state": "ca"}, headers=as_user(installer))
    assert [h["id"] for h in res.json()] == [ca["id"]]


def test_browse_rejects_unknown_state(client, installer):
    res = client.get("/api/houses/open", params={"state": "ZZ"}, headers=as_user(installer))
    assert res.status_code == 422


def test_browse_excludes_closed_houses(client, db, homeowner, installer):
    house = create_house(client, homeowner)
    db.get(House, house["id"]).status = HouseStatus.CLOSED
    db.flush()
    assert client.get("/api/houses/open", headers=as_user(installer)).json() == []


def test_house_detail_hides_address(client, homeowner, installer):
    house = create_house(client, homeowner)
    res = client.get(f"/api/houses/{house['id']}", headers=as_user(installer))
    assert res.status_code == 200
    assert res.json()["street_address"] is None


def test_address_revealed_only_to_accepted_installer(
    client, db, homeowner, installer, other_installer
):
    house = create_house(client, homeowner)
    q1 = client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installer))
    client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(other_installer))
    # Simulate an accepted quote directly in the DB.
    db.get(Quote, q1.json()["id"]).status = QuoteStatus.ACCEPTED
    db.get(House, house["id"]).status = HouseStatus.CLOSED
    db.flush()

    winner = client.get(f"/api/houses/{house['id']}", headers=as_user(installer)).json()
    loser = client.get(f"/api/houses/{house['id']}", headers=as_user(other_installer)).json()
    assert winner["street_address"] == "482 Juniper Lane"
    assert loser["street_address"] is None


def test_closed_house_invisible_to_installer_without_quote(client, db, homeowner, installer):
    house = create_house(client, homeowner)
    db.get(House, house["id"]).status = HouseStatus.CLOSED
    db.flush()
    res = client.get(f"/api/houses/{house['id']}", headers=as_user(installer))
    assert res.status_code == 404


# ---------- submitting quotes ----------


def test_submit_quote(client, homeowner, installer):
    house = create_house(client, homeowner)
    res = client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installer))
    assert res.status_code == 201
    quote = res.json()
    assert quote["status"] == "pending"
    assert quote["total_price"] == "21000.00"
    assert quote["price_per_watt"] == "2.80"  # $21,000 / 7.5 kW


def test_installer_can_submit_multiple_quotes(client, homeowner, installer):
    house = create_house(client, homeowner)
    url = f"/api/houses/{house['id']}/quotes"
    client.post(url, json=QUOTE, headers=as_user(installer))
    client.post(url, json=QUOTE | {"system_size_kw": "9", "total_price": "24300"},
                headers=as_user(installer))
    mine = client.get("/api/quotes/mine", headers=as_user(installer)).json()
    assert len(mine) == 2
    assert {q["price_per_watt"] for q in mine} == {"2.80", "2.70"}
    assert "street_address" not in mine[0]["house"]


@pytest.mark.parametrize(
    "field, value",
    [
        ("system_size_kw", "0"),
        ("total_price", "-100"),
        ("total_price", "0"),
        ("panel_count", 0),
        ("warranty_years", -1),
        ("annual_production_kwh", 0),
        ("panel_manufacturer", "  "),
        ("total_price", "100.999"),
    ],
)
def test_submit_quote_rejects_nonsense(client, homeowner, installer, field, value):
    house = create_house(client, homeowner)
    res = client.post(
        f"/api/houses/{house['id']}/quotes", json=QUOTE | {field: value}, headers=as_user(installer)
    )
    assert res.status_code == 422
    assert res.json()["errors"][0]["field"] == field


def test_closed_house_takes_no_quotes(client, db, homeowner, installer):
    house = create_house(client, homeowner)
    db.get(House, house["id"]).status = HouseStatus.CLOSED
    db.flush()
    res = client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installer))
    assert res.status_code == 409
    assert res.json()["detail"] == "This project is closed and no longer accepts quotes"


def test_quote_on_missing_house(client, installer):
    res = client.post("/api/houses/999999/quotes", json=QUOTE, headers=as_user(installer))
    assert res.status_code == 404


def test_installer_sees_only_own_quotes(client, homeowner, installer, other_installer):
    house = create_house(client, homeowner)
    url = f"/api/houses/{house['id']}/quotes"
    client.post(url, json=QUOTE, headers=as_user(installer))
    client.post(url, json=QUOTE, headers=as_user(other_installer))
    mine = client.get("/api/quotes/mine", headers=as_user(installer)).json()
    assert len(mine) == 1


def test_money_is_exact(db, homeowner, installer):
    house = House(owner_id=homeowner.id, street_address="x", zip_code="12345", state="NY",
                  avg_monthly_bill=Decimal("0.10") + Decimal("0.20"), roof_type=RoofType.FLAT)
    db.add(house)
    db.flush()
    db.refresh(house)
    assert house.avg_monthly_bill == Decimal("0.30")


@pytest.mark.parametrize(
    "field, value, message",
    [
        ("street_address", "", "This field is required"),
        ("avg_monthly_bill", "", "This field is required"),
        ("avg_monthly_bill", "abc", "Must be a number"),
    ],
)
def test_friendly_validation_messages(client, homeowner, field, value, message):
    res = client.post("/api/houses", json=HOUSE | {field: value}, headers=as_user(homeowner))
    assert res.json()["errors"][0] == {"field": field, "message": message}


def test_missing_field_message(client, homeowner, installer):
    house = create_house(client, homeowner)
    body = {k: v for k, v in QUOTE.items() if k != "panel_count"}
    res = client.post(f"/api/houses/{house['id']}/quotes", json=body | {"warranty_years": 2.5},
                      headers=as_user(installer))
    errors = {e["field"]: e["message"] for e in res.json()["errors"]}
    assert errors == {"panel_count": "This field is required",
                      "warranty_years": "Must be a whole number"}
