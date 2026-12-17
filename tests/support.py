
from redis import Redis

from app.core.config import settings
from app.models import User
from app.services import sessions

TEST_REDIS = Redis.from_url(settings.test_redis_url, decode_responses=True)


def as_user(user: User) -> dict[str, str]:
    pair = sessions._issue(TEST_REDIS, user.id)
    return {"Authorization": f"Bearer {pair.access}"}
