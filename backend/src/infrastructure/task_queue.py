import logging
from datetime import datetime, timezone
from typing import Optional
from arq import create_pool
from arq.connections import RedisSettings, ArqRedis
from src.config import settings

logger = logging.getLogger("agent.task_queue")

class TaskQueueService:
    def __init__(self):
        self.redis_pool: Optional[ArqRedis] = None

    async def connect(self):
        """Creates ARQ Redis connection pool."""
        if not self.redis_pool:
            # Parse host and port from REDIS_URL
            host_port = settings.REDIS_URL.replace("redis://", "").split("/")[0]
            host = host_port.split(":")[0]
            port = int(host_port.split(":")[1]) if ":" in host_port else 6379

            redis_settings = RedisSettings(host=host, port=port)
            self.redis_pool = await create_pool(redis_settings)
            logger.info("ARQ Redis Task Queue connected.")

    async def enqueue_dispatch_reply(self, reply_id: str, scheduled_at: datetime):
        """Enqueues a task to dispatch an outbound reply at scheduled_at."""
        await self.connect()
        delay_seconds = (scheduled_at - datetime.now(timezone.utc)).total_seconds()
        delay_seconds = max(0, int(delay_seconds))

        job = await self.redis_pool.enqueue_job(
            "dispatch_reply_task",
            reply_id,
            _defer_by=delay_seconds
        )
        logger.info(f"Enqueued dispatch task {job.job_id} for reply {reply_id} in {delay_seconds}s.")
        return job.job_id

    async def close(self):
        if self.redis_pool:
            await self.redis_pool.close()

task_queue = TaskQueueService()
