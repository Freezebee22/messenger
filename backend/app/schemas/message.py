from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class MessageBase(BaseModel):
    content: str
    conversation_id: int
    sender_id: int

class MessageCreate(MessageBase):
    pass

class MessageResponse(MessageBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_read: bool = False

    class Config:
        from_attributes = True