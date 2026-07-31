import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from src.domain.enums import ChannelType
from src.infrastructure.channels.whatsapp import WhatsAppAdapter
from src.infrastructure.channels.telegram import TelegramAdapter
from src.infrastructure.channels.gmail import GmailAdapter
from src.infrastructure.channels.outlook import OutlookAdapter
from src.infrastructure.redis_lock import RedisLockService

logger = logging.getLogger("agent.interfaces.webhooks")
router = APIRouter(prefix="/webhooks", tags=["Channel Webhooks"])

adapters = {
    ChannelType.WHATSAPP: WhatsAppAdapter(),
    ChannelType.TELEGRAM: TelegramAdapter(),
    ChannelType.GMAIL: GmailAdapter(),
    ChannelType.OUTLOOK: OutlookAdapter(),
}

from src.application.policy_evaluator import PolicyEvaluatorService
from src.application.llm_agent import LLMAgentService

async def process_incoming_payload(channel: ChannelType, payload: Dict[str, Any]):
    """Background processor for incoming channel webhooks."""
    adapter = adapters[channel]
    messages = adapter.parse_webhook_payload(payload)

    for msg in messages:
        # Step 1: Idempotency check via Redis
        is_dup = await RedisLockService.is_duplicate_message(msg.channel.value, msg.external_id)
        if is_dup:
            logger.info(f"Skipping duplicate message {msg.external_id} on channel {msg.channel}")
            continue

        # Step 2: Persist message into MongoDB
        await msg.insert()
        logger.info(f"Persisted message {msg.external_id} from {msg.sender.identifier} in MongoDB.")

        # Step 3: Evaluate Schedule & Policy Engine
        scheduled_dt = await PolicyEvaluatorService.evaluate_message_for_reply(msg)
        if scheduled_dt:
            # Step 4: Synthesize LLM Reply & Save OutboundReplyDocument
            reply = await LLMAgentService.synthesize_and_create_reply(msg, scheduled_dt)
            logger.info(f"Generated Outbound Reply {reply.id} scheduled for {scheduled_dt.isoformat()}")

@router.post("/whatsapp")
async def whatsapp_webhook(payload: Dict[str, Any], background_tasks: BackgroundTasks):
    background_tasks.add_task(process_incoming_payload, ChannelType.WHATSAPP, payload)
    return {"status": "received"}

@router.get("/whatsapp")
async def whatsapp_webhook_verification(request: Request):
    """Handles WhatsApp Meta Webhook hub.challenge verification."""
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")
    if mode == "subscribe":
        return int(challenge) if challenge and challenge.isdigit() else challenge
    raise HTTPException(status_code=400, detail="Invalid verification request")

@router.post("/telegram")
async def telegram_webhook(payload: Dict[str, Any], background_tasks: BackgroundTasks):
    background_tasks.add_task(process_incoming_payload, ChannelType.TELEGRAM, payload)
    return {"status": "received"}

@router.post("/gmail")
async def gmail_webhook(payload: Dict[str, Any], background_tasks: BackgroundTasks):
    background_tasks.add_task(process_incoming_payload, ChannelType.GMAIL, payload)
    return {"status": "received"}

@router.post("/outlook")
async def outlook_webhook(payload: Dict[str, Any], background_tasks: BackgroundTasks):
    background_tasks.add_task(process_incoming_payload, ChannelType.OUTLOOK, payload)
    return {"status": "received"}
