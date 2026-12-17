from functools import lru_cache

from redis import Redis

from app.core.config import settings


@lru_cache
def redis_client() -> Redis:
    # One client per process; it keeps its own connection pool.
    return Redis.from_url(settings.redis_url, decode_responses=True)


def get_redis() -> Redis:
    """FastAPI dependency. Tests override it to point at the test Redis database."""
    return redis_client()
