import pytest
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserCreate, UserResponse


class TestUserModel:
    """Tests for User model"""
    
    def test_user_creation(self, db_session: Session):
        """Test creating a new user"""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hashed_password_123"
        )
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
    
    def test_user_unique_username(self, db_session: Session):
        """Test that usernames must be unique"""
        user1 = User(
            username="duplicate",
            email="user1@example.com",
            hashed_password="hash1"
        )
        db_session.add(user1)
        db_session.commit()
        
        user2 = User(
            username="duplicate",
            email="user2@example.com",
            hashed_password="hash2"
        )
        db_session.add(user2)
        
        with pytest.raises(Exception):
            db_session.commit()


class TestRoleModel:
    """Tests for Role model"""
    
    def test_role_creation(self, db_session: Session):
        """Test creating a new role"""
        role = Role(name="admin", description="Administrator role")
        db_session.add(role)
        db_session.commit()
        
        assert role.id is not None
        assert role.name == "admin"
        assert role.description == "Administrator role"
    
    def test_default_roles_exist(self, db_session: Session):
        """Test that default roles can be queried"""
        admin_role = Role(name="admin", description="Administrator")
        user_role = Role(name="user", description="Regular user")
        
        db_session.add(admin_role)
        db_session.add(user_role)
        db_session.commit()
        
        roles = db_session.query(Role).all()
        assert len(roles) >= 2


class TestConversation:
    """Tests for Conversation functionality"""
    
    def test_conversation_creation(self, db_session: Session):
        """Test creating a new conversation"""
        # Create users first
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
        
        from app.models.conversation import Conversation
        
        conversation = Conversation(name="Test Conversation")
        db_session.add(user1)
        db_session.add(user2)
        db_session.add(conversation)
        db_session.commit()
        
        assert conversation.id is not None
        assert conversation.name == "Test Conversation"


class TestSchemas:
    """Tests for Pydantic schemas"""
    
    def test_user_create_schema(self):
        """Test UserCreate schema validation"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "securepassword123"
        }
        
        user = UserCreate(**user_data)
        assert user.username == "testuser"
        assert user.email == "test@example.com"
    
    def test_user_response_schema(self):
        """Test UserResponse schema"""
        user_data = {
            "id": 1,
            "username": "testuser",
            "email": "test@example.com"
        }
        
        user = UserResponse(**user_data)
        assert user.id == 1
        assert user.username == "testuser"
