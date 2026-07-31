import unittest
from unittest.mock import AsyncMock, patch
from src.infrastructure.redis_lock import RedisLockService

class TestRedisLockService(unittest.IsolatedAsyncioTestCase):

    @patch("src.infrastructure.redis_lock.db")
    async def test_acquire_lock_success(self, mock_db):
        mock_redis = AsyncMock()
        mock_redis.set.return_value = True
        mock_db.redis = mock_redis

        acquired = await RedisLockService.acquire_lock("test_key", 30)
        self.assertTrue(acquired)
        mock_redis.set.assert_called_once_with("lock:test_key", "locked", nx=True, ex=30)

    @patch("src.infrastructure.redis_lock.db")
    async def test_is_duplicate_message(self, mock_db):
        mock_redis = AsyncMock()
        # Returns False (not new) -> duplicate is True
        mock_redis.set.return_value = False
        mock_db.redis = mock_redis

        is_dup = await RedisLockService.is_duplicate_message("WHATSAPP", "msg_123")
        self.assertTrue(is_dup)

if __name__ == "__main__":
    unittest.main()
