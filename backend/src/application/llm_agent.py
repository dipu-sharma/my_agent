import logging
from datetime import datetime, timezone
from typing import List, Optional
import httpx
from src.config import settings
from src.domain.enums import ChannelType, ReplyStatus
from src.domain.models import MessageDocument, OutboundReplyDocument
from src.application.context_retriever import ContextRetrieverService

logger = logging.getLogger("agent.application.llm_agent")

class LLMAgentService:

    @classmethod
    def get_system_prompt_for_channel(cls, channel: ChannelType) -> str:
        """Returns a channel-tailored human persona prompt."""
        if channel in (ChannelType.WHATSAPP, ChannelType.TELEGRAM):
            return (
                "You are responding on a personal messaging app (WhatsApp/Telegram). "
                "Write like a warm, helpful human friend or colleague. "
                "Keep responses concise (1 to 3 sentences), friendly, and conversational. "
                "NEVER use robotic phrases like 'As an AI' or 'I am an automated assistant'. "
                "Sound completely natural and authentic."
            )
        else:  # GMAIL / OUTLOOK
            return (
                "You are writing a professional yet warm email response. "
                "Address the sender by name if available, address their points directly, "
                "and maintain a helpful, clear human tone. "
                "Do not use generic bot disclaimers or rigid robotic boilerplate text. "
                "Include a friendly human sign-off."
            )

    @classmethod
    async def generate_reply_text(cls, message: MessageDocument, context: List[MessageDocument]) -> str:
        """Generates a highly natural human response using LLM API or smart contextual generator."""
        context_str = ContextRetrieverService.format_messages_for_prompt(context)
        system_prompt = cls.get_system_prompt_for_channel(message.channel)
        sender_name = message.sender.name or "there"

        if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key_here":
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
                                {
                                    "role": "user",
                                    "content": (
                                        f"Recent Chat History:\n{context_str}\n\n"
                                        f"Latest Message from {sender_name}: \"{message.content}\"\n\n"
                                        "Draft a natural, human auto-reply to this message:"
                                    )
                                }
                            ],
                            "temperature": 0.7,
                            "max_tokens": 200
                        }
                    )
                    if response.status_code == 200:
                        data = response.json()
                        reply = data["choices"][0]["message"]["content"].strip()
                        return reply
            except Exception as e:
                logger.error(f"OpenAI API call failed: {e}. Falling back to human response generator.", exc_info=True)

        # Smart Natural Human Fallback Generator
        content_lower = message.content.lower()
        
        if any(word in content_lower for word in ["hi", "hello", "hey", "greetings"]):
            if message.channel in (ChannelType.WHATSAPP, ChannelType.TELEGRAM):
                return f"Hey {sender_name}! Thanks for reaching out. I got your message and I'll get back to you shortly."
            else:
                return f"Hi {sender_name},\n\nThanks for reaching out! I've received your email regarding '{message.content[:40]}...' and will follow up with you as soon as possible.\n\nBest regards,"

        elif any(word in content_lower for word in ["price", "pricing", "cost", "quote", "rate"]):
            if message.channel in (ChannelType.WHATSAPP, ChannelType.TELEGRAM):
                return f"Hey {sender_name}, thanks for asking! I'd be happy to share full details with you in just a bit."
            else:
                return f"Hi {sender_name},\n\nThank you for inquiring. I have received your request and will provide you with full details shortly.\n\nWarm regards,"

        elif any(word in content_lower for word in ["meeting", "call", "schedule", "time", "talk"]):
            if message.channel in (ChannelType.WHATSAPP, ChannelType.TELEGRAM):
                return f"Hi {sender_name}! I saw your note about connecting. Let me check my calendar and get back to you with a good time slot."
            else:
                return f"Hi {sender_name},\n\nThank you for reaching out to schedule. I am reviewing my availability and will send over suggested times shortly.\n\nBest,"

        else:
            if message.channel in (ChannelType.WHATSAPP, ChannelType.TELEGRAM):
                return f"Hey {sender_name}, thanks for your message! I'm reviewing this now and will reply to you shortly."
            else:
                return f"Hi {sender_name},\n\nThank you for your email. I have received your message and will reply to you promptly.\n\nBest regards,"

    @classmethod
    async def synthesize_and_create_reply(
        cls,
        message: MessageDocument,
        scheduled_at: datetime
    ) -> OutboundReplyDocument:
        """Retrieves history, generates human LLM reply, and saves OutboundReplyDocument in MongoDB."""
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
        logger.info(f"Created human outbound reply {outbound_reply.id} scheduled for {scheduled_at.isoformat()}")

        # Mark incoming message as processed
        message.processed = True
        await message.save()

        return outbound_reply
