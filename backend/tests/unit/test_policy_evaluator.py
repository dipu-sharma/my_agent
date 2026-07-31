import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch
from src.domain.enums import ChannelType, MessagePriority
from src.domain.models import MessageDocument, SenderInfo, SchedulePolicyDocument
from src.application.policy_evaluator import PolicyEvaluatorService

class TestPolicyEvaluatorService(unittest.IsolatedAsyncioTestCase):

    @patch.object(PolicyEvaluatorService, "get_policy_for_channel")
    async def test_evaluate_message_disabled_policy(self, mock_get_policy):
        mock_policy = SchedulePolicyDocument(
            user_id="test_user",
            channel=ChannelType.WHATSAPP,
            enabled=False
        )
        mock_get_policy.return_value = mock_policy

        msg = MessageDocument(
            channel=ChannelType.WHATSAPP,
            external_id="wa_001",
            sender=SenderInfo(id="123", identifier="123", channel=ChannelType.WHATSAPP),
            recipient="me",
            thread_id="123",
            content="Hello",
            received_at=datetime.now(timezone.utc)
        )

        result = await PolicyEvaluatorService.evaluate_message_for_reply(msg)
        self.assertIsNone(result)

    @patch.object(PolicyEvaluatorService, "get_policy_for_channel")
    async def test_evaluate_message_blacklisted(self, mock_get_policy):
        mock_policy = SchedulePolicyDocument(
            user_id="test_user",
            channel=ChannelType.WHATSAPP,
            enabled=True,
            blacklisted_senders=["spam_user"]
        )
        mock_get_policy.return_value = mock_policy

        msg = MessageDocument(
            channel=ChannelType.WHATSAPP,
            external_id="wa_002",
            sender=SenderInfo(id="spam_user", identifier="spam_user", channel=ChannelType.WHATSAPP),
            recipient="me",
            thread_id="spam_user",
            content="Spam message",
            received_at=datetime.now(timezone.utc)
        )

        result = await PolicyEvaluatorService.evaluate_message_for_reply(msg)
        self.assertIsNone(result)

    @patch.object(PolicyEvaluatorService, "get_policy_for_channel")
    async def test_evaluate_message_scheduled(self, mock_get_policy):
        mock_policy = SchedulePolicyDocument(
            user_id="test_user",
            channel=ChannelType.TELEGRAM,
            enabled=True,
            auto_reply_mode="SCHEDULED"
        )
        mock_get_policy.return_value = mock_policy

        now = datetime.now(timezone.utc)
        msg = MessageDocument(
            channel=ChannelType.TELEGRAM,
            external_id="tg_001",
            sender=SenderInfo(id="user1", identifier="user1", channel=ChannelType.TELEGRAM),
            recipient="bot",
            thread_id="user1",
            content="Can we chat?",
            received_at=now
        )

        result = await PolicyEvaluatorService.evaluate_message_for_reply(msg)
        self.assertIsNotNone(result)
        self.assertGreaterEqual(result, now)

if __name__ == "__main__":
    unittest.main()
