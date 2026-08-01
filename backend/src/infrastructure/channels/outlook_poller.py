import logging
from typing import List, Dict, Any
from datetime import datetime, timezone
import httpx
from src.config import settings
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo
from src.infrastructure.redis_lock import RedisLockService

logger = logging.getLogger("agent.channel.outlook_poller")

class OutlookPollerService:
    """Async Polling Service for Outlook / MS Graph API (for personal/work inboxes)."""

    @classmethod
    async def poll_unread_emails(cls, access_token: str) -> List[MessageDocument]:
        """Polls unread emails from Microsoft Graph API Inbox."""
        if not access_token:
            return []

        url = "https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messages?$filter=isRead eq false&$top=10"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json"
        }

        messages: List[MessageDocument] = []

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.get(url, headers=headers)
                if res.status_code == 200:
                    data = res.json()
                    value_items = data.get("value", [])

                    for item in value_items:
                        msg_id = item.get("id")
                        from_info = item.get("from", {}).get("emailAddress", {})
                        sender_email = from_info.get("address", "unknown@outlook.com")
                        sender_name = from_info.get("name", sender_email)
                        subject = item.get("subject", "")
                        body = item.get("bodyPreview", item.get("body", {}).get("content", ""))
                        conversation_id = item.get("conversationId", msg_id)

                        external_id = f"outlook_{msg_id}"
                        
                        # Idempotency check
                        is_dup = await RedisLockService.is_duplicate_message(ChannelType.OUTLOOK.value, external_id)
                        if is_dup:
                            continue

                        content = f"Subject: {subject}\n\n{body}" if subject else body

                        messages.append(
                            MessageDocument(
                                channel=ChannelType.OUTLOOK,
                                external_id=external_id,
                                sender=SenderInfo(
                                    id=sender_email,
                                    name=sender_name,
                                    identifier=sender_email,
                                    channel=ChannelType.OUTLOOK
                                ),
                                recipient="me",
                                thread_id=conversation_id,
                                content=content,
                                received_at=datetime.now(timezone.utc),
                                priority=MessagePriority.NORMAL,
                                raw_metadata=item
                            )
                        )

                        # Optionally mark email as read in Microsoft Graph
                        await client.patch(
                            f"https://graph.microsoft.com/v1.0/me/messages/{msg_id}",
                            headers=headers,
                            json={"isRead": True}
                        )

        except Exception as e:
            logger.error(f"Error polling MS Graph Outlook API: {e}", exc_info=True)

        return messages
