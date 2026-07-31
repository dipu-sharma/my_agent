import logging
from typing import Optional
from src.db import db

logger = logging.getLogger("agent.redis_lock")

class RedisLockService:
    @staticmethod
    async def acquire_lock(lock_key: str, expire_seconds: int = 30) -> bool:
        """Attempts to acquire a Redis key lock with expiration to prevent race conditions."""
        if not db.redis:
            logger.warning("Redis client not initialized; skipping lock check.")
            return True

        acquired = await db.redis.set(f"lock:{lock_key}", "locked", nx=True, ex=expire_seconds)
        return bool(acquired)

    @staticmethod
    async def release_lock(lock_key: str) -> None:
        """Releases the Redis key lock."""
        if db.redis:
            await db.redis.delete(f"lock:{lock_key}")

    @staticmethod
    async def is_duplicate_message(channel: str, external_id: str, ttl_seconds: int = 86400) -> bool:
        """Checks whether a message has already been ingested within the TTL window."""
        if not db.redis:
            return False

        key = f"msg_dedup:{channel}:{external_id}"
        is_new = await db.redis.set(key, "processed", nx=True, ex=ttl_seconds)
        return not bool(is_new)
