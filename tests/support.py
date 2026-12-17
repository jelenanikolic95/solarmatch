"""Helpers shared by the API tests."""

from redis import Redis

from app.core.config import settings
from app.models import User
from app.services import sessions

TEST_REDIS = Redis.from_url(settings.test_redis_url, decode_responses=True)


def as_user(user: User) -> dict[str, str]:
    """Headers for a request made by this user, with a real session in the test Redis.

    Uses the Bearer header instead of cookies, so one client can act as several users.
    _issue (not create) leaves the user's other sessions alone, so a test can hold
    tokens for the same user from several calls.
    """
    pair = sessions._issue(TEST_REDIS, user.id)
    return {"Authorization": f"Bearer {pair.access}"}
