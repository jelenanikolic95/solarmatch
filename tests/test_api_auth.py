import pytest
from fastapi.testclient import TestClient
from redis import Redis

from app.core.config import settings
from app.core.redis import get_redis
from app.main import app
from app.models import User, UserRole
from app.services import sessions

PASSWORD = "Sunny#Roof1"
SIGNUP = {"name": "Hannah Rivera", "email": "hannah@example.com", "password": PASSWORD,
          "role": "homeowner"}


def register(client, **overrides):
    return client.post("/api/auth/register", json=SIGNUP | overrides)


def login(client, email=SIGNUP["email"], password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def set_cookies(res) -> dict[str, str]:
    """name → the raw Set-Cookie header for it."""
    return {h.split("=", 1)[0]: h for h in res.headers.get_list("set-cookie")}


def post_with_cookies(path, **cookies):
    """A request from a browser holding exactly these cookies."""
    with TestClient(app, cookies=cookies) as browser:
        return browser.post(path)


def field_errors(res) -> dict[str, str]:
    return {e["field"]: e["message"] for e in res.json()["errors"]}


# ---------- register ----------


def test_register_logs_in(client, db):
    res = register(client, email="  Hannah@Example.COM ")
    assert res.status_code == 201, res.json()
    body = res.json()
    assert body["email"] == "hannah@example.com"
    assert body["role"] == "homeowner"
    assert "password" not in str(body) and "token" not in str(body)

    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json()["id"] == body["id"]

    user = db.get(User, body["id"])
    assert user.password_hash.startswith("$2b$") and PASSWORD not in user.password_hash


def test_session_cookies_are_protected(client):
    cookies = set_cookies(register(client))
    access, refresh = cookies["sm_access"].lower(), cookies["sm_refresh"].lower()
    for c in (access, refresh):
        assert "httponly" in c and "samesite=lax" in c
    assert "path=/api;" in access and f"max-age={settings.access_token_ttl_seconds}" in access
    assert "path=/api/auth" in refresh and f"max-age={settings.refresh_token_ttl_seconds}" in refresh


def test_cookies_are_secure_when_configured(client, monkeypatch):
    monkeypatch.setattr(settings, "cookie_secure", True)
    for c in set_cookies(register(client)).values():
        assert "secure" in c.lower()


def test_register_duplicate_email(client):
    register(client)
    res = register(client, email="HANNAH@example.com", name="Someone else")
    assert res.status_code == 409
    assert res.json() == {"detail": "An account with this email already exists",
                          "code": "email_taken"}


@pytest.mark.parametrize(
    "password, message",
    [
        ("", "This field is required"),
        ("Ab1!", "Password needs at least 7 characters"),
        ("lowercase1!", "Password needs an uppercase letter"),
        ("NoSymbol123", "Password needs a symbol, e.g. ! ? # @"),
        ("Spaces 1 2", "Password needs a symbol, e.g. ! ? # @"),
        ("short", "Password needs at least 7 characters, an uppercase letter, a symbol, e.g. ! ? # @"),
        ("A!" + "x" * 71, "Password must be at most 72 characters"),
    ],
)
def test_register_password_rules(client, password, message):
    res = register(client, password=password)
    assert res.status_code == 422
    assert field_errors(res) == {"password": message}


@pytest.mark.parametrize("password", ["Seven!7", "ABCDEFG#", "Ünicode-ok", "Pass word!"])
def test_register_accepts_good_passwords(client, password):
    assert register(client, password=password).status_code == 201


def test_register_validates_fields(client):
    res = client.post("/api/auth/register",
                      json={"name": " ", "email": "not-an-email", "password": PASSWORD,
                            "role": "admin"})
    assert res.status_code == 422
    errors = field_errors(res)
    assert errors["name"] == "This field is required"
    assert errors["email"] == "Enter a valid email address"
    assert "role" in errors


# ---------- login ----------


@pytest.fixture
def account(client):
    user = register(client).json()
    client.cookies.clear()
    return user


def test_login(client, account):
    res = login(client, email="HANNAH@example.com ")
    assert res.status_code == 200
    assert res.json()["id"] == account["id"]
    assert client.get("/api/me").status_code == 200


@pytest.mark.parametrize("email, password", [("hannah@example.com", "Wrong#Pass1"),
                                             ("nobody@example.com", PASSWORD)])
def test_login_failure_does_not_say_which_part_was_wrong(client, account, email, password):
    res = login(client, email, password)
    assert res.status_code == 401
    assert res.json() == {"detail": "Wrong email or password"}
    assert "set-cookie" not in res.headers


def test_account_without_password_cannot_log_in(client, db):
    db.add(User(email="old@example.com", name="Old", role=UserRole.HOMEOWNER,
                password_hash="!dev-no-login"))
    db.flush()
    assert login(client, "old@example.com", "!dev-no-login").status_code == 401


def test_new_login_ends_previous_session(client, account):
    login(client)
    with TestClient(app) as phone:
        assert login(phone).status_code == 200
        assert phone.get("/api/me").status_code == 200
    # The first device was logged out by the second login.
    assert client.get("/api/me").status_code == 401
    assert client.post("/api/auth/refresh").status_code == 401


def test_bearer_header_works(client, account, redis):
    pair = sessions.create(redis, account["id"])
    client.cookies.clear()
    res = client.get("/api/me", headers={"Authorization": f"Bearer {pair.access}"})
    assert res.status_code == 200
    assert client.get("/api/me", headers={"Authorization": "Bearer nonsense"}).status_code == 401


def test_requests_without_session(client):
    res = client.get("/api/me")
    assert res.status_code == 401
    assert res.json() == {"detail": "Not authenticated"}


# ---------- tokens in Redis ----------


def test_redis_layout_and_expiry(client, account, redis: Redis):
    login(client)
    access, refresh = client.cookies["sm_access"], client.cookies["sm_refresh"]
    assert len(access) == 43 and access != refresh  # 32 random bytes, base64url

    assert 0 < redis.ttl(f"sm:access:{access}") <= settings.access_token_ttl_seconds
    assert redis.ttl(f"sm:refresh:{refresh}") > settings.refresh_token_ttl_seconds - 10
    assert redis.hgetall(f"sm:user:{account['id']}") == {"access": access, "refresh": refresh}


def test_expired_access_token_is_refused(client, account, redis):
    login(client)
    redis.delete(f"sm:access:{client.cookies['sm_access']}")  # what expiry does
    assert client.get("/api/me").status_code == 401


# ---------- refresh ----------


def test_refresh_rotates_both_tokens(client, account, redis):
    login(client)
    old_access, old_refresh = client.cookies["sm_access"], client.cookies["sm_refresh"]

    res = client.post("/api/auth/refresh")
    assert res.status_code == 200
    assert res.json()["id"] == account["id"]
    new_access, new_refresh = client.cookies["sm_access"], client.cookies["sm_refresh"]
    assert new_access != old_access and new_refresh != old_refresh
    assert client.get("/api/me").status_code == 200

    # The old tokens are dead.
    assert redis.exists(f"sm:access:{old_access}", f"sm:refresh:{old_refresh}") == 0
    stale = post_with_cookies("/api/auth/refresh", sm_refresh=old_refresh)
    assert stale.status_code == 401


def test_refresh_after_access_expired(client, account, redis):
    login(client)
    redis.delete(f"sm:access:{client.cookies['sm_access']}")
    assert client.get("/api/me").status_code == 401
    assert client.post("/api/auth/refresh").status_code == 200
    assert client.get("/api/me").status_code == 200


def test_refresh_without_session_clears_cookies(client):
    res = post_with_cookies("/api/auth/refresh", sm_refresh="made-up")
    assert res.status_code == 401
    assert res.json() == {"detail": "Session expired, please log in again"}
    cookies = set_cookies(res)
    assert {"sm_access", "sm_refresh"} <= cookies.keys()
    assert all("max-age=0" in c.lower() for c in cookies.values())


def test_refresh_token_works_only_once_even_at_the_same_time(account, redis):
    """Two requests with the same refresh token: GETDEL lets exactly one through."""
    pair = sessions.create(redis, account["id"])
    first = sessions.rotate(redis, pair.refresh)
    second = sessions.rotate(redis, pair.refresh)
    assert first is not None and second is None


# ---------- logout ----------


def test_logout(client, account, redis):
    login(client)
    access, refresh = client.cookies["sm_access"], client.cookies["sm_refresh"]

    res = client.post("/api/auth/logout")
    assert res.status_code == 204
    assert all("max-age=0" in c.lower() for c in set_cookies(res).values())
    assert redis.exists(f"sm:access:{access}", f"sm:refresh:{refresh}",
                        f"sm:user:{account['id']}") == 0
    assert client.get("/api/me", headers={"Authorization": f"Bearer {access}"}).status_code == 401


def test_logout_works_with_expired_session(client):
    res = post_with_cookies("/api/auth/logout", sm_access="expired", sm_refresh="gone")
    assert res.status_code == 204


# ---------- Redis unavailable ----------


def test_redis_down_gives_clear_error(client, account):
    app.dependency_overrides[get_redis] = lambda: Redis(port=1, socket_connect_timeout=0.2)
    res = client.get("/api/me", headers={"Authorization": "Bearer something"})
    assert res.status_code == 503
    assert res.json() == {"detail": "Login service is unavailable, try again shortly"}
