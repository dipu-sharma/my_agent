import logging
from datetime import datetime, timezone
from src.domain.enums import ChannelType, ReplyStatus
from src.domain.models import OutboundReplyDocument
from src.infrastructure.channels.whatsapp import WhatsAppAdapter
from src.infrastructure.channels.telegram import TelegramAdapter
from src.infrastructure.channels.gmail import GmailAdapter
from src.infrastructure.channels.outlook import OutlookAdapter
from src.infrastructure.redis_lock import RedisLockService

logger = logging.getLogger("agent.application.dispatcher")

class OutboundDispatcherService:
    adapters = {
        ChannelType.WHATSAPP: WhatsAppAdapter(),
        ChannelType.TELEGRAM: TelegramAdapter(),
        ChannelType.GMAIL: GmailAdapter(),
        ChannelType.OUTLOOK: OutlookAdapter(),
    }

    @classmethod
    async def dispatch_due_replies(cls) -> int:
        """Finds all PENDING outbound replies scheduled for now or earlier, and dispatches them via channel adapters."""
        now = datetime.now(timezone.utc)
        due_replies = await OutboundReplyDocument.find(
            OutboundReplyDocument.status == ReplyStatus.PENDING,
            OutboundReplyDocument.scheduled_at <= now
        ).to_list()

        dispatched_count = 0

        for reply in due_replies:
            reply_id_str = str(reply.id)
            lock_acquired = await RedisLockService.acquire_lock(f"dispatch_{reply_id_str}", expire_seconds=60)
            if not lock_acquired:
                logger.info(f"Dispatch lock active for reply {reply_id_str}. Skipping to avoid duplicate dispatch.")
                continue

            try:
                adapter = cls.adapters.get(reply.channel)
                if not adapter:
                    logger.error(f"No adapter registered for channel {reply.channel}")
                    reply.status = ReplyStatus.FAILED
                    reply.failure_reason = f"No adapter registered for channel {reply.channel}"
                    await reply.save()
                    continue

                logger.info(f"Dispatching reply {reply_id_str} via {reply.channel} to {reply.recipient}...")
                success = await adapter.send_message(
                    recipient=reply.recipient,
                    thread_id=reply.thread_id,
                    content=reply.reply_text
                )

                if success:
                    reply.status = ReplyStatus.DISPATCHED
                    reply.dispatched_at = datetime.now(timezone.utc)
                    await reply.save()
                    dispatched_count += 1
                    logger.info(f"Successfully dispatched reply {reply_id_str}.")
                else:
                    reply.status = ReplyStatus.FAILED
                    reply.failure_reason = "Adapter send_message returned False"
                    await reply.save()

            except Exception as e:
                logger.error(f"Failed to dispatch reply {reply_id_str}: {e}", exc_info=True)
                reply.status = ReplyStatus.FAILED
                reply.failure_reason = str(e)
                await reply.save()
            finally:
                await RedisLockService.release_lock(f"dispatch_{reply_id_str}")

        return dispatched_count
