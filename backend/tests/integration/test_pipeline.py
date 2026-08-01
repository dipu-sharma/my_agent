import unittest
from datetime import datetime, timezone, timedelta
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.db import init_db, close_db
from src.domain.enums import ChannelType, ReplyStatus
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.application.dispatcher import OutboundDispatcherService

class TestE2EPipeline(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])
        # Clear test database collections & Redis keys
        await MessageDocument.delete_all()
        await SchedulePolicyDocument.delete_all()
        await OutboundReplyDocument.delete_all()
        from src.db import db
        if db.redis:
            await db.redis.flushdb()

    async def asyncTearDown(self):
        await close_db()

    async def test_e2e_multi_channel_pipeline(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:

            # 1. Test WhatsApp Webhook Ingestion
            wa_payload = {
                "entry": [{
                    "changes": [{
                        "value": {
                            "contacts": [{"wa_id": "999888777", "profile": {"name": "Test WA User"}}],
                            "messages": [{
                                "from": "999888777",
                                "id": "e2e_wa_01",
                                "timestamp": str(int(datetime.now(timezone.utc).timestamp())),
                                "text": {"body": "Need assistance with order"},
                                "type": "text"
                            }]
                        }
                    }]
                }]
            }
            res = await client.post("/webhooks/whatsapp", json=wa_payload)
            self.assertEqual(res.status_code, 200)

            # 2. Test Telegram Webhook Ingestion
            tg_payload = {
                "message": {
                    "message_id": 500,
                    "from": {"id": 112233, "first_name": "TG User", "username": "tguser"},
                    "chat": {"id": 112233},
                    "text": "Hello Telegram Bot",
                    "date": int(datetime.now(timezone.utc).timestamp())
                }
            }
            res = await client.post("/webhooks/telegram", json=tg_payload)
            self.assertEqual(res.status_code, 200)

            # 3. Test Gmail Webhook Ingestion
            gmail_payload = {
                "id": "e2e_gmail_01",
                "from_email": "sender@gmail.com",
                "from_name": "Gmail Sender",
                "subject": "Project Proposal",
                "body": "Please find attached proposal."
            }
            res = await client.post("/webhooks/gmail", json=gmail_payload)
            self.assertEqual(res.status_code, 200)

            # 4. Test Outlook Webhook Ingestion
            outlook_payload = {
                "id": "e2e_outlook_01",
                "from": {"emailAddress": {"address": "sender@outlook.com", "name": "Outlook Sender"}},
                "subject": "Invoice Inquiry",
                "bodyPreview": "Is the invoice paid?"
            }
            res = await client.post("/webhooks/outlook", json=outlook_payload)
            self.assertEqual(res.status_code, 200)

        # Allow async background tasks in FastAPI to finish
        import asyncio
        await asyncio.sleep(0.5)

        # Verify MongoDB Persistence
        messages = await MessageDocument.find_all().to_list()
        self.assertEqual(len(messages), 4)

        pending_replies = await OutboundReplyDocument.find(OutboundReplyDocument.status == ReplyStatus.PENDING).to_list()
        self.assertEqual(len(pending_replies), 4)

        # Force scheduled_at to past for dispatch testing
        for reply in pending_replies:
            reply.scheduled_at = datetime.now(timezone.utc) - timedelta(seconds=10)
            await reply.save()

        # Run Dispatcher
        dispatched_count = await OutboundDispatcherService.dispatch_due_replies()
        self.assertEqual(dispatched_count, 4)

        dispatched_replies = await OutboundReplyDocument.find(OutboundReplyDocument.status == ReplyStatus.DISPATCHED).to_list()
        self.assertEqual(len(dispatched_replies), 4)

if __name__ == "__main__":
    unittest.main()
