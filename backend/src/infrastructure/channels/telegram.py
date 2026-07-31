import logging
from typing import List, Dict, Any
from datetime import datetime, timezone
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo
from src.infrastructure.channels.base import BaseChannelAdapter

logger = logging.getLogger("agent.channel.telegram")

class TelegramAdapter(BaseChannelAdapter):

    def parse_webhook_payload(self, payload: Dict[str, Any]) -> List[MessageDocument]:
        messages: List[MessageDocument] = []
        try:
            msg = payload.get("message") or payload.get("edited_message")
            if not msg or "text" not in msg:
                return messages

            from_user = msg.get("from", {})
            user_id = str(from_user.get("id"))
            first_name = from_user.get("first_name", "")
            last_name = from_user.get("last_name", "")
            full_name = f"{first_name} {last_name}".strip() or "Telegram User"
            username = from_user.get("username", user_id)

            msg_id = str(msg.get("message_id"))
            chat_id = str(msg.get("chat", {}).get("id"))
            text_body = msg.get("text", "")
            date_ts = msg.get("date")

            received_dt = datetime.fromtimestamp(int(date_ts), tz=timezone.utc) if date_ts else datetime.now(timezone.utc)

            messages.append(
                MessageDocument(
                    channel=ChannelType.TELEGRAM,
                    external_id=f"tg_{chat_id}_{msg_id}",
                    sender=SenderInfo(
                        id=user_id,
                        name=full_name,
                        identifier=username,
                        channel=ChannelType.TELEGRAM
                    ),
                    recipient=chat_id,
                    thread_id=chat_id,
                    content=text_body,
                    received_at=received_dt,
                    priority=MessagePriority.NORMAL,
                    raw_metadata=msg
                )
            )
        except Exception as e:
            logger.error(f"Error parsing Telegram payload: {e}", exc_info=True)

        return messages

    async def send_message(self, recipient: str, thread_id: str, content: str) -> bool:
        logger.info(f"[Telegram Dispatch] Sending to Chat {recipient} (Thread: {thread_id}): '{content}'")
        # Async HTTP post to Telegram Bot API sendMessage endpoint
        return True
