import logging
from typing import List
from src.domain.enums import ChannelType
from src.domain.models import MessageDocument

logger = logging.getLogger("agent.application.context_retriever")

class ContextRetrieverService:

    @staticmethod
    async def get_thread_context(thread_id: str, channel: ChannelType, limit: int = 10) -> List[MessageDocument]:
        """Fetches recent thread message history from MongoDB sorted chronologically."""
        try:
            messages = await MessageDocument.find(
                MessageDocument.thread_id == thread_id,
                MessageDocument.channel == channel
            ).sort("+received_at").limit(limit).to_list()
            return messages
        except Exception as e:
            logger.error(f"Error fetching thread context for {thread_id}: {e}", exc_info=True)
            return []

    @staticmethod
    def format_messages_for_prompt(messages: List[MessageDocument]) -> str:
        """Formats message documents into a clean string representation for LLM prompt context."""
        formatted = []
        for msg in messages:
            sender_label = msg.sender.name or msg.sender.identifier
            formatted.append(f"[{msg.received_at.strftime('%Y-%m-%d %H:%M')}] {sender_label}: {msg.content}")
        return "\n".join(formatted)
