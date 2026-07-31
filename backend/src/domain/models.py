from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from beanie import Document, Indexed
from src.domain.enums import ChannelType, MessagePriority, ReplyStatus

class SenderInfo(BaseModel):
    id: str
    name: Optional[str] = None
    identifier: str  # Phone number or Email address
    channel: ChannelType

class TimeWindow(BaseModel):
    start_time: str = "09:00"  # HH:MM format
    end_time: str = "17:00"    # HH:MM format
    days_of_week: List[int] = Field(default_factory=lambda: [0, 1, 2, 3, 4])  # 0=Monday, 6=Sunday
    timezone: str = "UTC"

class DelayRule(BaseModel):
    min_delay_seconds: int = 60
    max_delay_seconds: int = 300
    apply_random_jitter: bool = True

class MessageDocument(Document):
    channel: ChannelType
    external_id: Indexed(str, unique=True)
    sender: SenderInfo
    recipient: str
    thread_id: str
    content: str
    received_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    priority: MessagePriority = MessagePriority.NORMAL
    processed: bool = False
    raw_metadata: Dict[str, Any] = Field(default_factory=dict)

    class Settings:
        name = "messages"
        indexes = [
            "channel",
            "thread_id",
            "received_at",
            "processed"
        ]

class SchedulePolicyDocument(Document):
    user_id: str = "default_user"
    channel: ChannelType
    enabled: bool = True
    allowed_time_windows: List[TimeWindow] = Field(default_factory=list)
    delay_rule: DelayRule = Field(default_factory=DelayRule)
    auto_reply_mode: str = "SCHEDULED"  # INSTANT, SCHEDULED, OFF
    blacklisted_senders: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "schedule_policies"
        indexes = [
            "user_id",
            "channel"
        ]

class OutboundReplyDocument(Document):
    message_id: Indexed(str)
    channel: ChannelType
    recipient: str
    thread_id: str
    reply_text: str
    scheduled_at: datetime
    dispatched_at: Optional[datetime] = None
    status: ReplyStatus = ReplyStatus.PENDING
    failure_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "outbound_replies"
        indexes = [
            "message_id",
            "channel",
            "status",
            "scheduled_at"
        ]
