from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import User, UserRole
from app.services import sessions

TEST_REDIS = Redis.from_url(settings.test_redis_url, decode_responses=True)


PASSWORD = "Sunny#Roof1"
SIGNUP = {
    "name": "Hannah Rivera",
    "email": "hannah@example.com",
    "password": PASSWORD,
    "role": "homeowner",
}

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
    pair = sessions._issue(TEST_REDIS, user.id)
    return {"Authorization": f"Bearer {pair.access}"}


def register(client, **overrides):
    return client.post("/api/auth/register", json=SIGNUP | overrides)


def login(client, email=SIGNUP["email"], password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def create_house(client, owner: User, **overrides) -> dict:
    res = client.post("/api/houses", json=HOUSE | overrides, headers=as_user(owner))
    assert res.status_code == 201, res.json()
    return res.json()


def send_quote(client, house_id: int, installer: User, **overrides) -> dict:
    res = client.post(
        f"/api/houses/{house_id}/quotes", json=QUOTE | overrides, headers=as_user(installer)
    )
    assert res.status_code == 201, res.json()
    return res.json()


def accept_quote(client, quote: dict, owner: User):
    return client.post(
        f"/api/quotes/{quote['id']}/accept",
        json={"expected_updated_at": quote["updated_at"]},
        headers=as_user(owner),
    )
