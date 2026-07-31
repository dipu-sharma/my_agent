import logging
from datetime import datetime, timezone
from typing import List, Optional
import httpx
from src.config import settings
from src.domain.enums import ReplyStatus
from src.domain.models import MessageDocument, OutboundReplyDocument
from src.application.context_retriever import ContextRetrieverService

logger = logging.getLogger("agent.application.llm_agent")

class LLMAgentService:

    @classmethod
    async def generate_reply_text(cls, message: MessageDocument, context: List[MessageDocument]) -> str:
        """Generates a contextual response using LLM or smart fallback agent."""
        context_str = ContextRetrieverService.format_messages_for_prompt(context)
        
        system_prompt = (
            "You are a helpful personal assistant. Synthesize a polite, concise, and helpful "
            "auto-reply to the user's message based on the recent conversation context."
        )

        if settings.OPENAI_API_KEY:
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    response = await client.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": "gpt-4o-mini",
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": f"Context:\n{context_str}\n\nLatest Message: {message.content}"}
                            ],
                            "max_tokens": 150
                        }
                    )
                    if response.status_code == 200:
                        data = response.json()
                        reply = data["choices"][0]["message"]["content"].strip()
                        return reply
            except Exception as e:
                logger.error(f"OpenAI API call failed: {e}. Falling back to default assistant reply.", exc_info=True)

        # Fallback intelligent agent template response
        return f"Hello {message.sender.name or 'there'}, thank you for your message: '{message.content}'. I have received it and will follow up with you shortly!"

    @classmethod
    async def synthesize_and_create_reply(
        cls,
        message: MessageDocument,
        scheduled_at: datetime
    ) -> OutboundReplyDocument:
        """Retrieves history, generates LLM reply, and saves OutboundReplyDocument in MongoDB."""
        context = await ContextRetrieverService.get_thread_context(message.thread_id, message.channel)
        reply_text = await cls.generate_reply_text(message, context)

        outbound_reply = OutboundReplyDocument(
            message_id=str(message.id or message.external_id),
            channel=message.channel,
            recipient=message.sender.identifier,
            thread_id=message.thread_id,
            reply_text=reply_text,
            scheduled_at=scheduled_at,
            status=ReplyStatus.PENDING
        )

        await outbound_reply.insert()
        logger.info(f"Created PENDING outbound reply {outbound_reply.id} scheduled for {scheduled_at.isoformat()}")

        # Mark incoming message as processed
        message.processed = True
        await message.save()

        return outbound_reply
