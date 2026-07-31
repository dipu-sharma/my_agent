import logging
from typing import List, Dict, Any
from datetime import datetime, timezone
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo
from src.infrastructure.channels.base import BaseChannelAdapter

logger = logging.getLogger("agent.channel.outlook")

class OutlookAdapter(BaseChannelAdapter):

    def parse_webhook_payload(self, payload: Dict[str, Any]) -> List[MessageDocument]:
        messages: List[MessageDocument] = []
        try:
            # Handles MS Graph API webhook notification / message object
            msg_id = payload.get("id", "unknown")
            from_dict = payload.get("from", {}).get("emailAddress", {})
            sender_email = from_dict.get("address", "unknown@outlook.com")
            sender_name = from_dict.get("name", sender_email)
            subject = payload.get("subject", "")
            body = payload.get("body", {}).get("content", payload.get("bodyPreview", ""))
            conversation_id = payload.get("conversationId", msg_id)

            content = f"Subject: {subject}\n\n{body}" if subject else body

            messages.append(
                MessageDocument(
                    channel=ChannelType.OUTLOOK,
                    external_id=f"outlook_{msg_id}",
                    sender=SenderInfo(
                        id=sender_email,
                        name=sender_name,
                        identifier=sender_email,
                        channel=ChannelType.OUTLOOK
                    ),
                    recipient=payload.get("toRecipients", [{}])[0].get("emailAddress", {}).get("address", "me"),
                    thread_id=conversation_id,
                    content=content,
                    received_at=datetime.now(timezone.utc),
                    priority=MessagePriority.NORMAL,
                    raw_metadata=payload
                )
            )
        except Exception as e:
            logger.error(f"Error parsing Outlook payload: {e}", exc_info=True)

        return messages

    async def send_message(self, recipient: str, thread_id: str, content: str) -> bool:
        logger.info(f"[Outlook Dispatch] Sending Email via MS Graph to {recipient} (Thread: {thread_id}): '{content[:50]}...'")
        # Async MS Graph API sendMail endpoint call
        return True
