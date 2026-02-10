import json
import logging
from typing import Any

import redis.asyncio as redis

from app.core.config import settings

logger = logging.getLogger(__name__)

_pool: redis.Redis | None = None


async def init_cache() -> None:
    """Initialise Redis connection pool. Call once at startup."""
    global _pool
    if not settings.REDIS_ENABLED:
        logger.info("Redis disabled by config — cache is a no-op")
        return
    try:
        _pool = redis.from_url(settings.REDIS_URL, decode_responses=True)
        await _pool.ping()
        logger.info("Redis connected: %s", settings.REDIS_URL)
    except Exception:
        logger.warning("Redis unavailable — cache is a no-op")
        _pool = None


async def close_cache() -> None:
    global _pool
    if _pool:
        await _pool.aclose()
        _pool = None


# ── Public API ───────────────────────────────────────────────────


async def cache_get(key: str) -> Any | None:
    if _pool is None:
        return None
    try:
        raw = await _pool.get(key)
        return json.loads(raw) if raw else None
    except Exception:
        logger.debug("cache_get failed for key=%s", key)
        return None


async def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    if _pool is None:
        return
    try:
        await _pool.set(key, json.dumps(value, default=str), ex=ttl)
    except Exception:
        logger.debug("cache_set failed for key=%s", key)


async def cache_delete(key: str) -> None:
    if _pool is None:
        return
    try:
        await _pool.delete(key)
    except Exception:
        logger.debug("cache_delete failed for key=%s", key)


async def cache_delete_pattern(pattern: str) -> None:
    """Delete all keys matching a glob pattern (e.g. 'activities:*')."""
    if _pool is None:
        return
    try:
        keys: list[str] = []
        async for key in _pool.scan_iter(match=pattern, count=100):
            keys.append(key)
        if keys:
            await _pool.delete(*keys)
    except Exception:
        logger.debug("cache_delete_pattern failed for pattern=%s", pattern)


def get_redis() -> redis.Redis | None:
    """Return the underlying pool for advanced usage (pub/sub, streams, etc.)."""
    return _pool
