
import json
import secrets
from dataclasses import dataclass

from redis import Redis

from app.core.config import settings

ACCESS = "sm:access:"
REFRESH = "sm:refresh:"
USER = "sm:user:"


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str


def _new_token() -> str:
    return secrets.token_urlsafe(32)


def _issue(r: Redis, user_id: int) -> TokenPair:
    pair = TokenPair(access=_new_token(), refresh=_new_token())
    value = json.dumps({"user_id": user_id})
    with r.pipeline(transaction=True) as p:
        p.set(ACCESS + pair.access, value, ex=settings.access_token_ttl_seconds)
        p.set(REFRESH + pair.refresh, value, ex=settings.refresh_token_ttl_seconds)
        p.hset(USER + str(user_id), mapping={"access": pair.access, "refresh": pair.refresh})
        p.expire(USER + str(user_id), settings.refresh_token_ttl_seconds)
        p.execute()
    return pair


def create(r: Redis, user_id: int) -> TokenPair:
    revoke_user(r, user_id)
    return _issue(r, user_id)


def read(r: Redis, access_token: str) -> int | None:
    value = r.get(ACCESS + access_token)
    return json.loads(value)["user_id"] if value else None


def rotate(r: Redis, refresh_token: str) -> tuple[int, TokenPair] | None:
    value = r.getdel(REFRESH + refresh_token)
    if not value:
        return None
    user_id = json.loads(value)["user_id"]
    old_access = r.hget(USER + str(user_id), "access")
    if old_access:
        r.delete(ACCESS + old_access)
    return user_id, _issue(r, user_id)


def revoke_user(r: Redis, user_id: int) -> None:
    tokens = r.hgetall(USER + str(user_id))
    keys = [USER + str(user_id)]
    if tokens.get("access"):
        keys.append(ACCESS + tokens["access"])
    if tokens.get("refresh"):
        keys.append(REFRESH + tokens["refresh"])
    r.delete(*keys)


def revoke_tokens(r: Redis, access_token: str | None, refresh_token: str | None) -> None:
    for prefix, token in ((ACCESS, access_token), (REFRESH, refresh_token)):
        if not token:
            continue
        value = r.get(prefix + token)
        if value:
            revoke_user(r, json.loads(value)["user_id"])
            return
