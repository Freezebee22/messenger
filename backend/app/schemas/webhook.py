from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime
from enum import Enum


class WebhookEventType(str, Enum):
    MESSAGE_CREATED = "message.created"
    MESSAGE_UPDATED = "message.updated"
    MESSAGE_DELETED = "message.deleted"
    CONVERSATION_CREATED = "conversation.created"
    CONVERSATION_UPDATED = "conversation.updated"
    USER_JOINED = "user.joined"
    USER_LEFT = "user.left"


class WebhookCreate(BaseModel):
    url: str
    event_type: WebhookEventType
    secret: Optional[str] = None


class WebhookUpdate(BaseModel):
    url: Optional[str] = None
    event_type: Optional[WebhookEventType] = None
    secret: Optional[str] = None
    is_active: Optional[bool] = None


class WebhookResponse(BaseModel):
    id: int
    user_id: int
    url: str
    event_type: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WebhookDeliveryResponse(BaseModel):
    id: int
    webhook_id: int
    status_code: Optional[int]
    response: Optional[str]
    attempt: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class WebhookTestPayload(BaseModel):
    event_type: str
    data: dict
    timestamp: datetime
    webhook_id: int
