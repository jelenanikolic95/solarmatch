
import math
from dataclasses import dataclass

from redis import Redis

from app.services.errors import ServiceError

PREFIX = "sm:limit:"


@dataclass(frozen=True)
class Limit:
    name: str
    max_attempts: int
    window_seconds: int


LOGIN_PER_EMAIL_AND_IP = Limit("login:email-ip", 5, 15 * 60)
LOGIN_PER_EMAIL = Limit("login:email", 20, 15 * 60)
LOGIN_PER_IP = Limit("login:ip", 20, 15 * 60)
REGISTER_PER_IP = Limit("register:ip", 10, 60 * 60)


class TooManyAttempts(ServiceError):
    status_code = 429

    def __init__(self, action: str, retry_after: int):
        minutes = max(1, math.ceil(retry_after / 60))
        unit = "minute" if minutes == 1 else "minutes"
        super().__init__(f"Too many {action}. Try again in {minutes} {unit}.")
        self.headers = {"Retry-After": str(retry_after)}


def login_counters(email: str, ip: str) -> list[tuple[str, Limit]]:
    email = email.strip().lower()
    return [
        (f"{PREFIX}{LOGIN_PER_EMAIL_AND_IP.name}:{email}:{ip}", LOGIN_PER_EMAIL_AND_IP),
        (f"{PREFIX}{LOGIN_PER_EMAIL.name}:{email}", LOGIN_PER_EMAIL),
        (f"{PREFIX}{LOGIN_PER_IP.name}:{ip}", LOGIN_PER_IP),
    ]


def register_counters(ip: str) -> list[tuple[str, Limit]]:
    return [(f"{PREFIX}{REGISTER_PER_IP.name}:{ip}", REGISTER_PER_IP)]


def ensure_allowed(r: Redis, counters: list[tuple[str, Limit]], action: str) -> None:
    with r.pipeline(transaction=False) as p:
        for key, _ in counters:
            p.get(key)
            p.ttl(key)
        results = p.execute()
    for i, (_, limit) in enumerate(counters):
        count, ttl = results[2 * i], results[2 * i + 1]
        if count is not None and int(count) >= limit.max_attempts:
            raise TooManyAttempts(action, ttl if ttl > 0 else limit.window_seconds)


def record(r: Redis, counters: list[tuple[str, Limit]]) -> None:
    with r.pipeline(transaction=True) as p:
        for key, limit in counters:
            p.incr(key)
            p.expire(key, limit.window_seconds, nx=True)
        p.execute()


def clear(r: Redis, key: str) -> None:
    r.delete(key)
