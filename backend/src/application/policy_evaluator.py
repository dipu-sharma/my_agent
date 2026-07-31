import logging
from datetime import datetime, timezone
from typing import Optional
from src.domain.enums import ChannelType
from src.domain.models import MessageDocument, SchedulePolicyDocument
from src.domain.services import calculate_scheduled_dispatch_time

logger = logging.getLogger("agent.application.policy_evaluator")

class PolicyEvaluatorService:

    @staticmethod
    async def get_policy_for_channel(user_id: str, channel: ChannelType) -> SchedulePolicyDocument:
        """Fetches existing schedule policy or returns default policy."""
        policy = await SchedulePolicyDocument.find_one(
            SchedulePolicyDocument.user_id == user_id,
            SchedulePolicyDocument.channel == channel
        )

        if not policy:
            logger.info(f"No custom policy found for user {user_id} on {channel}. Creating default policy.")
            policy = SchedulePolicyDocument(
                user_id=user_id,
                channel=channel,
                enabled=True,
                auto_reply_mode="SCHEDULED"
            )
            await policy.insert()

        return policy

    @classmethod
    async def evaluate_message_for_reply(cls, message: MessageDocument, user_id: str = "default_user") -> Optional[datetime]:
        """Evaluates policy and returns scheduled dispatch datetime if reply should be sent, else None."""
        policy = await cls.get_policy_for_channel(user_id, message.channel)

        if not policy.enabled or policy.auto_reply_mode == "OFF":
            logger.info(f"Auto-reply disabled for channel {message.channel} under policy.")
            return None

        # Check blacklist
        if message.sender.identifier in policy.blacklisted_senders or message.sender.id in policy.blacklisted_senders:
            logger.info(f"Sender {message.sender.identifier} is blacklisted. Skipping reply.")
            return None

        if policy.auto_reply_mode == "INSTANT":
            return datetime.now(timezone.utc)

        # Default mode: SCHEDULED
        scheduled_dt = calculate_scheduled_dispatch_time(
            received_at=message.received_at,
            delay_rule=policy.delay_rule,
            allowed_time_windows=policy.allowed_time_windows
        )

        logger.info(f"Message {message.external_id} scheduled for reply dispatch at {scheduled_dt.isoformat()}")
        return scheduled_dt
