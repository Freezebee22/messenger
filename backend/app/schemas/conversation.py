from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class ConversationBase(BaseModel):
    name: Optional[str] = None
    is_group: bool = False

class ConversationCreate(ConversationBase):
    participant_ids: List[int]

class ConversationResponse(ConversationBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    participants: List[int]

    class Config:
        from_attributes = True