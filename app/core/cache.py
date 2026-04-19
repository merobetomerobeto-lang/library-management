import json
import redis
from typing import Any, Optional
from app.core.config import settings
from app.core.logger import logger

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_cached(key: str) -> Optional[Any]:
    """Retrieve a value from Redis cache. Returns None on miss or error."""
    try:
        data = redis_client.get(key)
        if data:
            logger.debug(f"Cache HIT: {key}")
            return json.loads(data)
        logger.debug(f"Cache MISS: {key}")
        return None
    except Exception as e:
        logger.warning(f"Redis GET error for key '{key}': {e}")
        return None


def set_cached(key: str, value: Any, ttl: int = settings.CACHE_TTL) -> None:
    """Store a value in Redis with a TTL (seconds)."""
    try:
        redis_client.setex(key, ttl, json.dumps(value))
        logger.debug(f"Cache SET: {key} (TTL={ttl}s)")
    except Exception as e:
        logger.warning(f"Redis SET error for key '{key}': {e}")


def invalidate_cache(*keys: str) -> None:
    """Delete one or more cache keys (used on create/update/delete)."""
    try:
        if keys:
            redis_client.delete(*keys)
            logger.debug(f"Cache INVALIDATED: {keys}")
    except Exception as e:
        logger.warning(f"Redis DELETE error for keys '{keys}': {e}")


def invalidate_pattern(pattern: str) -> None:
    """Delete all keys matching a pattern (e.g., 'books:*')."""
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
            logger.debug(f"Cache INVALIDATED pattern '{pattern}': {len(keys)} keys deleted")
    except Exception as e:
        logger.warning(f"Redis pattern delete error for '{pattern}': {e}")
