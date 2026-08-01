import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from src.db import init_db, close_db
from src.domain.enums import ChannelType
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.infrastructure.channels.outlook_poller import OutlookPollerService

class TestOutlookPoller(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])

    async def asyncTearDown(self):
        await close_db()

    @patch("src.infrastructure.channels.outlook_poller.httpx.AsyncClient")
    async def test_poll_unread_emails(self, mock_client_cls):
        mock_res = MagicMock()
        mock_res.status_code = 200
        mock_res.json.return_value = {
            "value": [{
                "id": "ms_msg_99",
                "from": {"emailAddress": {"address": "test@outlook.com", "name": "Test Outlook User"}},
                "subject": "Polling Test",
                "bodyPreview": "Testing direct MS Graph polling",
                "conversationId": "conv_99"
            }]
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_res
        mock_client.patch.return_value = AsyncMock(status_code=200)
        mock_client_cls.return_value.__aenter__.return_value = mock_client

        messages = await OutlookPollerService.poll_unread_emails("fake_access_token")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].channel, ChannelType.OUTLOOK)
        self.assertEqual(messages[0].sender.identifier, "test@outlook.com")

if __name__ == "__main__":
    unittest.main()
