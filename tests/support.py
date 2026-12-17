"""Helpers and sample data shared by the tests. Fixtures live in conftest.py."""

from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import User, UserRole
from app.services import sessions

TEST_REDIS = Redis.from_url(settings.test_redis_url, decode_responses=True)

# ---------- sample request bodies ----------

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

# ---------- users and sessions ----------


def make_user(db: Session, email: str, role: UserRole) -> User:
    """A user straight in the database. It can't log in with a password; use as_user."""
    user = User(email=email, password_hash="x", name=email, role=role)
    db.add(user)
    db.flush()
    return user


def as_user(user: User) -> dict[str, str]:
    """Headers for a request made by this user, with a real session in the test Redis.

    Uses the Bearer header instead of cookies, so one client can act as several users.
    _issue (not create) leaves the user's other sessions alone, so a test can hold
    tokens for the same user from several calls.
    """
    pair = sessions._issue(TEST_REDIS, user.id)
    return {"Authorization": f"Bearer {pair.access}"}


def register(client, **overrides):
    return client.post("/api/auth/register", json=SIGNUP | overrides)


def login(client, email=SIGNUP["email"], password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


# ---------- houses and quotes through the API ----------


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
