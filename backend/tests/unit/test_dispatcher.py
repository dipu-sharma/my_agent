import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, patch
from src.db import init_db, close_db
from src.domain.enums import ChannelType, ReplyStatus
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.application.dispatcher import OutboundDispatcherService

class TestOutboundDispatcherService(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])

    async def asyncTearDown(self):
        await close_db()

    async def test_dispatch_due_replies(self):
        past_dt = datetime.now(timezone.utc) - timedelta(minutes=5)
        reply = OutboundReplyDocument(
            message_id="msg_test_01",
            channel=ChannelType.WHATSAPP,
            recipient="123456789",
            thread_id="123456789",
            reply_text="Automated reply text",
            scheduled_at=past_dt,
            status=ReplyStatus.PENDING
        )
        await reply.insert()

        dispatched_count = await OutboundDispatcherService.dispatch_due_replies()
        self.assertEqual(dispatched_count, 1)

        updated_reply = await OutboundReplyDocument.get(reply.id)
        self.assertEqual(updated_reply.status, ReplyStatus.DISPATCHED)
        self.assertIsNotNone(updated_reply.dispatched_at)

if __name__ == "__main__":
    unittest.main()
