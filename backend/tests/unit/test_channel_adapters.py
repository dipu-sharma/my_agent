import unittest
from src.db import init_db, close_db
from src.domain.enums import ChannelType
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.infrastructure.channels.whatsapp import WhatsAppAdapter
from src.infrastructure.channels.telegram import TelegramAdapter
from src.infrastructure.channels.gmail import GmailAdapter
from src.infrastructure.channels.outlook import OutlookAdapter

class TestChannelAdapters(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])

    async def asyncTearDown(self):
        await close_db()

    def test_whatsapp_adapter_parsing(self):
        adapter = WhatsAppAdapter()
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "contacts": [{"wa_id": "123456789", "profile": {"name": "Alice"}}],
                        "messages": [{
                            "from": "123456789",
                            "id": "wamid.HBgL",
                            "timestamp": "1700000000",
                            "text": {"body": "Hello Agent!"},
                            "type": "text"
                        }]
                    }
                }]
            }]
        }
        messages = adapter.parse_webhook_payload(payload)
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertEqual(msg.channel, ChannelType.WHATSAPP)
        self.assertEqual(msg.sender.name, "Alice")
        self.assertEqual(msg.content, "Hello Agent!")

    def test_telegram_adapter_parsing(self):
        adapter = TelegramAdapter()
        payload = {
            "message": {
                "message_id": 99,
                "from": {"id": 888, "first_name": "Bob", "username": "bob888"},
                "chat": {"id": 777},
                "text": "Hi from Telegram",
                "date": 1700000000
            }
        }
        messages = adapter.parse_webhook_payload(payload)
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertEqual(msg.channel, ChannelType.TELEGRAM)
        self.assertEqual(msg.sender.name, "Bob")
        self.assertEqual(msg.content, "Hi from Telegram")

    def test_gmail_adapter_parsing(self):
        adapter = GmailAdapter()
        payload = {
            "id": "msg_001",
            "from_email": "user@gmail.com",
            "from_name": "Charlie",
            "subject": "Meeting",
            "body": "Can we meet tomorrow?"
        }
        messages = adapter.parse_webhook_payload(payload)
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertEqual(msg.channel, ChannelType.GMAIL)
        self.assertIn("Subject: Meeting", msg.content)

    def test_outlook_adapter_parsing(self):
        adapter = OutlookAdapter()
        payload = {
            "id": "out_001",
            "from": {"emailAddress": {"address": "david@outlook.com", "name": "David"}},
            "subject": "Invoice",
            "bodyPreview": "Please review invoice."
        }
        messages = adapter.parse_webhook_payload(payload)
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertEqual(msg.channel, ChannelType.OUTLOOK)
        self.assertIn("Please review invoice.", msg.content)

if __name__ == "__main__":
    unittest.main()
