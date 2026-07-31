import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from src.domain.enums import ChannelType, ReplyStatus
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument, TimeWindow, DelayRule
from src.interfaces.webhooks.routers import process_incoming_payload

logger = logging.getLogger("agent.interfaces.api")
router = APIRouter(prefix="/api", tags=["Management API"])

class PolicyUpdateRequest(BaseModel):
    user_id: str = "default_user"
    channel: ChannelType
    enabled: bool = True
    auto_reply_mode: str = "SCHEDULED"  # SCHEDULED, INSTANT, OFF
    allowed_time_windows: List[TimeWindow] = []
    delay_rule: DelayRule = DelayRule()
    blacklisted_senders: List[str] = []

class SimulateMessageRequest(BaseModel):
    channel: ChannelType
    sender_name: str
    sender_identifier: str
    content: str

@router.get("/stats")
async def get_system_stats():
    total_messages = await MessageDocument.count()
    pending_replies = await OutboundReplyDocument.find(OutboundReplyDocument.status == ReplyStatus.PENDING).count()
    dispatched_replies = await OutboundReplyDocument.find(OutboundReplyDocument.status == ReplyStatus.DISPATCHED).count()
    policies_count = await SchedulePolicyDocument.count()

    return {
        "total_messages": total_messages,
        "pending_replies": pending_replies,
        "dispatched_replies": dispatched_replies,
        "active_policies": policies_count
    }

@router.get("/policies")
async def list_policies(user_id: str = "default_user"):
    policies = await SchedulePolicyDocument.find(SchedulePolicyDocument.user_id == user_id).to_list()
    return policies

@router.post("/policies")
async def update_policy(request: PolicyUpdateRequest):
    policy = await SchedulePolicyDocument.find_one(
        SchedulePolicyDocument.user_id == request.user_id,
        SchedulePolicyDocument.channel == request.channel
    )
    if not policy:
        policy = SchedulePolicyDocument(
            user_id=request.user_id,
            channel=request.channel
        )

    policy.enabled = request.enabled
    policy.auto_reply_mode = request.auto_reply_mode
    policy.allowed_time_windows = request.allowed_time_windows
    policy.delay_rule = request.delay_rule
    policy.blacklisted_senders = request.blacklisted_senders

    await policy.save()
    return policy

@router.get("/messages")
async def list_messages(channel: Optional[ChannelType] = None, limit: int = 50):
    query = MessageDocument.find()
    if channel:
        query = query.find(MessageDocument.channel == channel)
    messages = await query.sort("-received_at").limit(limit).to_list()
    return messages

@router.get("/outbound")
async def list_outbound_replies(status: Optional[ReplyStatus] = None, limit: int = 50):
    query = OutboundReplyDocument.find()
    if status:
        query = query.find(OutboundReplyDocument.status == status)
    replies = await query.sort("-created_at").limit(limit).to_list()
    return replies

@router.post("/simulate")
async def simulate_incoming_message(request: SimulateMessageRequest):
    """Simulates an incoming message payload across any channel for testing."""
    if request.channel == ChannelType.WHATSAPP:
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "contacts": [{"wa_id": request.sender_identifier, "profile": {"name": request.sender_name}}],
                        "messages": [{
                            "from": request.sender_identifier,
                            "id": f"sim_wa_{int(datetime.now(timezone.utc).timestamp())}",
                            "timestamp": str(int(datetime.now(timezone.utc).timestamp())),
                            "text": {"body": request.content},
                            "type": "text"
                        }]
                    }
                }]
            }]
        }
    elif request.channel == ChannelType.TELEGRAM:
        payload = {
            "message": {
                "message_id": int(datetime.now(timezone.utc).timestamp()),
                "from": {"id": 12345, "first_name": request.sender_name, "username": request.sender_identifier},
                "chat": {"id": 12345},
                "text": request.content,
                "date": int(datetime.now(timezone.utc).timestamp())
            }
        }
    elif request.channel == ChannelType.GMAIL:
        payload = {
            "id": f"sim_gmail_{int(datetime.now(timezone.utc).timestamp())}",
            "from_email": request.sender_identifier,
            "from_name": request.sender_name,
            "subject": "Simulated Email Request",
            "body": request.content
        }
    else:  # OUTLOOK
        payload = {
            "id": f"sim_outlook_{int(datetime.now(timezone.utc).timestamp())}",
            "from": {"emailAddress": {"address": request.sender_identifier, "name": request.sender_name}},
            "subject": "Simulated Outlook Inquiry",
            "bodyPreview": request.content
        }

    await process_incoming_payload(request.channel, payload)
    return {"status": "simulated", "channel": request.channel}
