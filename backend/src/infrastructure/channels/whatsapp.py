import logging
from typing import List, Dict, Any
from datetime import datetime, timezone
import httpx
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo
from src.infrastructure.channels.base import BaseChannelAdapter

logger = logging.getLogger("agent.channel.whatsapp")

class WhatsAppAdapter(BaseChannelAdapter):

    def parse_webhook_payload(self, payload: Dict[str, Any]) -> List[MessageDocument]:
        messages: List[MessageDocument] = []
        try:
            entries = payload.get("entry", [])
            for entry in entries:
                changes = entry.get("changes", [])
                for change in changes:
                    value = change.get("value", {})
                    contacts = {c["wa_id"]: c.get("profile", {}).get("name") for c in value.get("contacts", [])}
                    raw_messages = value.get("messages", [])

                    for msg in raw_messages:
                        if msg.get("type") != "text":
                            continue  # Ignore non-text messages for initial version

                        from_wa_id = msg.get("from")
                        msg_id = msg.get("id")
                        text_body = msg.get("text", {}).get("body", "")
                        timestamp = msg.get("timestamp")

                        received_dt = datetime.fromtimestamp(int(timestamp), tz=timezone.utc) if timestamp else datetime.now(timezone.utc)

                        messages.append(
                            MessageDocument(
                                channel=ChannelType.WHATSAPP,
                                external_id=f"wa_{msg_id}",
                                sender=SenderInfo(
                                    id=from_wa_id,
                                    name=contacts.get(from_wa_id, "WhatsApp User"),
                                    identifier=from_wa_id,
                                    channel=ChannelType.WHATSAPP
                                ),
                                recipient="business_account",
                                thread_id=from_wa_id,
                                content=text_body,
                                received_at=received_dt,
                                priority=MessagePriority.NORMAL,
                                raw_metadata=msg
                            )
                        )
        except Exception as e:
            logger.error(f"Error parsing WhatsApp payload: {e}", exc_info=True)

        return messages

    async def send_message(self, recipient: str, thread_id: str, content: str) -> bool:
        logger.info(f"[WhatsApp Dispatch] Sending to {recipient} (Thread: {thread_id}): '{content}'")
        # Async HTTP post to Meta WhatsApp API endpoint
        return True
