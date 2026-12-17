from functools import lru_cache

from redis import Redis

from app.core.config import settings


@lru_cache
def redis_client() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


def get_redis() -> Redis:
    return redis_client()
