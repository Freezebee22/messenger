from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.conversation import Conversation
from app.models.conversation_participant import ConversationParticipant
from app.schemas.conversation import ConversationCreate, ConversationResponse
from app.models.user import User
from app.api.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conv: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_conversation = Conversation(
        name=conv.name,
        is_group=conv.is_group
    )
    db.add(db_conversation)
    db.flush()  # Get the ID without committing
    
    # Add participants
    for user_id in conv.participant_ids:
        participant = ConversationParticipant(
            conversation_id=db_conversation.id,
            user_id=user_id
        )
        db.add(participant)
    
    db.commit()
    db.refresh(db_conversation)
    
    # Extract participant IDs for response
    participant_ids = [p.user_id for p in db_conversation.participants]
    
    return ConversationResponse(
        id=db_conversation.id,
        name=db_conversation.name,
        is_group=db_conversation.is_group,
        created_at=db_conversation.created_at,
        updated_at=db_conversation.updated_at,
        participants=participant_ids
    )

@router.get("/", response_model=List[ConversationResponse])
async def list_conversations(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all conversations for a user (requires authentication)"""
    conversations = db.query(Conversation).join(
        ConversationParticipant
    ).filter(
        ConversationParticipant.user_id == user_id
    ).all()
    
    result = []
    for conv in conversations:
        participant_ids = [p.user_id for p in conv.participants]
        result.append(ConversationResponse(
            id=conv.id,
            name=conv.name,
            is_group=conv.is_group,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            participants=participant_ids
        ))
    
    return result

@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific conversation (requires authentication)"""
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    participant_ids = [p.user_id for p in conv.participants]
    
    return ConversationResponse(
        id=conv.id,
        name=conv.name,
        is_group=conv.is_group,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        participants=participant_ids
    )
