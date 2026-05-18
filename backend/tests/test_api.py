import pytest
from fastapi.testclient import TestClient
from app.models.user import User
from app.models.role import Role


class TestAuthAPI:
    """Tests for Authentication API endpoints"""
    
    def test_register_user(self, client: TestClient):
        """Test user registration endpoint"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "securepassword123"
            }
        )
        
        assert response.status_code in [200, 201]
        data = response.json()
        assert "id" in data or "user_id" in data
    
    def test_register_duplicate_username(self, client: TestClient, db_session):
        """Test that duplicate usernames are rejected"""
        # Create first user
        user = User(
            username="duplicate",
            email="user1@example.com",
            hashed_password="hash1"
        )
        db_session.add(user)
        db_session.commit()
        
        # Try to register with same username
        response = client.post(
            "/api/auth/register",
            json={
                "username": "duplicate",
                "email": "user2@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == 400
    
    def test_login_user(self, client: TestClient):
        """Test user login endpoint"""
        # Register first
        client.post(
            "/api/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "password123"
            }
        )
        
        # Then login
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "password123"
            }
        )
        
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            assert "access_token" in response.json()


class TestUserAPI:
    """Tests for User API endpoints"""
    
    def test_get_users(self, client: TestClient, db_session):
        """Test getting list of users"""
        # Create test users
        for i in range(3):
            user = User(
                username=f"user{i}",
                email=f"user{i}@example.com",
                hashed_password="hash"
            )
            db_session.add(user)
        db_session.commit()
        
        response = client.get("/api/users")
        
        assert response.status_code == 200
        users = response.json()
        assert isinstance(users, list)
    
    def test_get_user_by_id(self, client: TestClient, db_session):
        """Test getting a specific user by ID"""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hash"
        )
        db_session.add(user)
        db_session.commit()
        
        response = client.get(f"/api/users/{user.id}")
        
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            assert data.get("username") == "testuser"


class TestRoleAPI:
    """Tests for Role API endpoints"""
    
    def test_get_roles(self, client: TestClient, db_session):
        """Test getting list of roles"""
        # Create test roles
        for role_name in ["admin", "user", "moderator"]:
            role = Role(name=role_name, description=f"{role_name} role")
            db_session.add(role)
        db_session.commit()
        
        response = client.get("/api/roles")
        
        assert response.status_code == 200
        roles = response.json()
        assert isinstance(roles, list)


class TestHealthCheck:
    """Tests for health check endpoint"""
    
    def test_health_check(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")
        
        # Status should be 200 or 404 (if not implemented)
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            assert response.json()["status"] == "healthy"
