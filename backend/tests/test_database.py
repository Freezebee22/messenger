import pytest
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from app.models.conversation import Conversation
from app.models.message import Message


class TestDatabaseConnection:
    """Tests for database connectivity"""
    
    def test_db_session_creation(self, db_session: Session):
        """Test that database session is properly created"""
        assert db_session is not None
        assert isinstance(db_session, Session)
    
    def test_db_session_cleanup(self, db_session: Session):
        """Test that database session can be closed"""
        assert db_session is not None
        db_session.close()


class TestModelRelationships:
    """Tests for model relationships and constraints"""
    
    def test_user_role_relationship(self, db_session: Session):
        """Test relationship between User and Role"""
        role = Role(name="user", description="Regular user")
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hash",
            role_id=None
        )
        
        db_session.add(role)
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert role.id is not None
    
    def test_conversation_participant(self, db_session: Session):
        """Test conversation with multiple participants"""
        user1 = User(
            username="user1",
            email="user1@example.com",
            hashed_password="hash1"
        )
        user2 = User(
            username="user2",
            email="user2@example.com",
            hashed_password="hash2"
        )
        
        conversation = Conversation(name="Group Chat")
        
        db_session.add(user1)
        db_session.add(user2)
        db_session.add(conversation)
        db_session.commit()
        
        assert user1.id is not None
        assert user2.id is not None
        assert conversation.id is not None
    
    def test_message_in_conversation(self, db_session: Session):
        """Test message relationship with conversation"""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hash"
        )
        conversation = Conversation(name="Test Chat")
        
        db_session.add(user)
        db_session.add(conversation)
        db_session.commit()
        
        message = Message(
            content="Hello!",
            user_id=user.id,
            conversation_id=conversation.id
        )
        db_session.add(message)
        db_session.commit()
        
        assert message.id is not None
        assert message.user_id == user.id
        assert message.conversation_id == conversation.id


class TestDataIntegrity:
    """Tests for data integrity and constraints"""
    
    def test_user_email_uniqueness(self, db_session: Session):
        """Test that user emails must be unique"""
        user1 = User(
            username="user1",
            email="same@example.com",
            hashed_password="hash1"
        )
        db_session.add(user1)
        db_session.commit()
        
        user2 = User(
            username="user2",
            email="same@example.com",
            hashed_password="hash2"
        )
        db_session.add(user2)
        
        # This should raise an integrity error
        with pytest.raises(Exception):
            db_session.commit()
    
    def test_required_fields(self, db_session: Session):
        """Test that required fields cannot be null"""
        # Try to create user without required fields
        with pytest.raises((TypeError, Exception)):
            user = User(
                username=None,
                email=None,
                hashed_password=None
            )
            db_session.add(user)
            db_session.commit()
