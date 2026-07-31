import asyncio
import logging
from src.config import settings
from src.db import init_db, close_db
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.application.dispatcher import OutboundDispatcherService

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("agent.worker")

async def run_worker():
    logger.info("Initializing Worker Process...")
    await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])
    logger.info("Worker Process running. Polling for scheduled replies...")
    try:
        while True:
            try:
                count = await OutboundDispatcherService.dispatch_due_replies()
                if count > 0:
                    logger.info(f"Worker dispatched {count} scheduled replies.")
            except Exception as e:
                logger.error(f"Error in worker dispatch loop: {e}", exc_info=True)

            await asyncio.sleep(5)
    except (KeyboardInterrupt, asyncio.CancelledError):
        logger.info("Worker loop interrupted.")
    finally:
        await close_db()

if __name__ == "__main__":
    asyncio.run(run_worker())
