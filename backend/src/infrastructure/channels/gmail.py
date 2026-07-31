import logging
from typing import List, Dict, Any
from datetime import datetime, timezone
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo
from src.infrastructure.channels.base import BaseChannelAdapter

logger = logging.getLogger("agent.channel.gmail")

class GmailAdapter(BaseChannelAdapter):

    def parse_webhook_payload(self, payload: Dict[str, Any]) -> List[MessageDocument]:
        messages: List[MessageDocument] = []
        try:
            # Handles normalized PubSub notification or parsed Gmail REST API message object
            msg_id = payload.get("id") or payload.get("historyId", "unknown")
            sender_email = payload.get("from_email") or payload.get("sender", "unknown@gmail.com")
            sender_name = payload.get("from_name", sender_email)
            subject = payload.get("subject", "")
            body = payload.get("body", "")
            thread_id = payload.get("threadId", msg_id)

            content = f"Subject: {subject}\n\n{body}" if subject else body

            messages.append(
                MessageDocument(
                    channel=ChannelType.GMAIL,
                    external_id=f"gmail_{msg_id}",
                    sender=SenderInfo(
                        id=sender_email,
                        name=sender_name,
                        identifier=sender_email,
                        channel=ChannelType.GMAIL
                    ),
                    recipient=payload.get("to", "me"),
                    thread_id=thread_id,
                    content=content,
                    received_at=datetime.now(timezone.utc),
                    priority=MessagePriority.NORMAL,
                    raw_metadata=payload
                )
            )
        except Exception as e:
            logger.error(f"Error parsing Gmail payload: {e}", exc_info=True)

        return messages

    async def send_message(self, recipient: str, thread_id: str, content: str) -> bool:
        logger.info(f"[Gmail Dispatch] Sending Email to {recipient} (Thread: {thread_id}): '{content[:50]}...'")
        # Async Google API OAuth message.send call
        return True
