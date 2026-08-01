import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch
from src.domain.enums import ChannelType, MessagePriority, ReplyStatus
from src.domain.models import MessageDocument, SenderInfo, OutboundReplyDocument
from src.application.context_retriever import ContextRetrieverService
from src.application.llm_agent import LLMAgentService

class TestLLMAgent(unittest.IsolatedAsyncioTestCase):

    def test_format_messages_for_prompt(self):
        msg1 = MessageDocument(
            channel=ChannelType.WHATSAPP,
            external_id="wa_1",
            sender=SenderInfo(id="user1", name="Alice", identifier="123", channel=ChannelType.WHATSAPP),
            recipient="me",
            thread_id="123",
            content="Hello!",
            received_at=datetime(2026, 7, 29, 10, 0, 0, tzinfo=timezone.utc)
        )
        formatted = ContextRetrieverService.format_messages_for_prompt([msg1])
        self.assertIn("Alice: Hello!", formatted)

    @patch.object(ContextRetrieverService, "get_thread_context")
    async def test_generate_reply_text_fallback(self, mock_get_context):
        mock_get_context.return_value = []
        msg = MessageDocument(
            channel=ChannelType.TELEGRAM,
            external_id="tg_1",
            sender=SenderInfo(id="user2", name="Bob", identifier="bob888", channel=ChannelType.TELEGRAM),
            recipient="bot",
            thread_id="bob888",
            content="Are you available for a meeting?",
            received_at=datetime.now(timezone.utc)
        )

        reply_text = await LLMAgentService.generate_reply_text(msg, [])
        self.assertIn("Bob", reply_text)
        self.assertIn("calendar", reply_text.lower())

if __name__ == "__main__":
    unittest.main()
