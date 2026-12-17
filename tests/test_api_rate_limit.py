import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import rate_limit
from tests.test_api_auth import PASSWORD, SIGNUP, login, register


def from_ip(ip: str) -> TestClient:
    """A client whose requests come from this IP address."""
    return TestClient(app, client=(ip, 50000))


@pytest.fixture
def account(client):
    register(client)
    client.cookies.clear()


def fail(client, times, email=SIGNUP["email"]):
    for _ in range(times):
        assert login(client, email, "Wrong#Pass1").status_code == 401


# ---------- login ----------


def test_login_locks_after_five_failures(client, account):
    fail(client, 5)
    res = login(client, password="Wrong#Pass1")
    assert res.status_code == 429
    assert res.json() == {"detail": "Too many failed login attempts. Try again in 15 minutes."}
    assert 890 <= int(res.headers["Retry-After"]) <= 900

    # Even the right password is refused while locked: no more guesses.
    assert login(client).status_code == 429


def test_success_resets_the_counter(client, account):
    fail(client, 4)
    assert login(client).status_code == 200
    fail(client, 4)  # would be 429 if the earlier failures still counted


def test_unknown_emails_count_too(client):
    fail(client, 5, email="nobody@example.com")
    assert login(client, "nobody@example.com", PASSWORD).status_code == 429


def test_email_lock_is_per_ip(client, account):
    fail(client, 5)
    with from_ip("203.0.113.7") as other:
        assert login(other).status_code == 200


def test_one_account_from_many_ips(client, account):
    for i in range(4):
        with from_ip(f"198.51.100.{i}") as c:
            fail(c, 5)
    # 20 failures for this email in total: locked from everywhere, even a new IP.
    with from_ip("192.0.2.99") as c:
        assert login(c).status_code == 429


def test_many_accounts_from_one_ip(client):
    for i in range(4):
        fail(client, 5, email=f"guess{i}@example.com")
    assert login(client, "fresh@example.com", PASSWORD).status_code == 429


def test_counters_expire(client, account, redis):
    fail(client, 1)
    keys = redis.keys(f"{rate_limit.PREFIX}login:*")
    assert len(keys) == 3
    for key in keys:
        assert 0 < redis.ttl(key) <= 15 * 60


def test_case_and_spaces_do_not_bypass(client, account):
    fail(client, 5)
    assert login(client, " HANNAH@example.com ", "Wrong#Pass1").status_code == 429


# ---------- register ----------


def test_register_limit_per_ip(client):
    for i in range(10):
        res = register(client, email=f"user{i}@example.com")
        assert res.status_code in (201, 409), res.json()
        client.cookies.clear()
    res = register(client, email="user10@example.com")
    assert res.status_code == 429
    assert res.json()["detail"] == "Too many sign-up attempts. Try again in 60 minutes."
    with from_ip("203.0.113.8") as other:
        assert register(other, email="user11@example.com").status_code == 201


def test_register_conflicts_count(client):
    register(client)
    for _ in range(9):
        assert register(client).status_code == 409  # probing whether an email exists
    assert register(client).status_code == 429


def test_invalid_register_payload_is_not_counted(client):
    for _ in range(12):
        assert register(client, password="weak").status_code == 422
    assert register(client).status_code == 201
