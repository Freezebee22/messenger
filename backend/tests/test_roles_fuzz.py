import pytest
from fastapi.testclient import TestClient
from hypothesis import given, strategies as st, settings, HealthCheck
from app.main import app

client = TestClient(app)

settings.register_profile("default", suppress_health_check=[HealthCheck.too_slow])
settings.load_profile("default")


@given(name=st.text(min_size=0, max_size=300), description=st.text(max_size=500))
def test_create_role_fuzz(name, description):
    """Fuzz test for role creation with various inputs"""
    payload = {"name": name, "description": description}
    response = client.post("/api/roles/", json=payload)

    if not name or len(name) > 50:
        assert response.status_code in [400, 403]  # 403 for auth required
    else:
        assert response.status_code in [201, 409, 403]  # 403 for auth required


@given(role_id=st.integers(min_value=-1000, max_value=10000))
def test_get_role_by_id_fuzz(role_id):
    """Fuzz test for getting role by random ID"""
    response = client.get(f"/api/roles/{role_id}")
    
    assert response.status_code in [200, 404, 403]


@given(role_id=st.integers(min_value=-1000, max_value=10000), 
       name=st.text(min_size=0, max_size=300),
       description=st.text(max_size=500))
def test_update_role_fuzz(role_id, name, description):
    """Fuzz test for role update with various inputs"""
    payload = {"name": name, "description": description}
    response = client.put(f"/api/roles/{role_id}", json=payload)
    
    assert response.status_code in [200, 404, 400, 403]


@given(
    email=st.emails(),
    username=st.text(min_size=0, max_size=150),
    password=st.text(min_size=0, max_size=300)
)
def test_register_user_fuzz(email, username, password):
    """Fuzz test for user registration with various inputs"""
    payload = {"email": email, "username": username, "password": password}
    response = client.post("/api/auth/register", json=payload)
    
    assert response.status_code in [200, 201, 400, 422]


@given(
    email=st.emails(),
    password=st.text(min_size=0, max_size=300)
)
def test_login_user_fuzz(email, password):
    """Fuzz test for user login with various email/password combinations"""
    payload = {"email": email, "password": password}
    response = client.post("/api/auth/login", json=payload)
    
    assert response.status_code in [200, 401, 422]


@given(user_id=st.integers(min_value=-1000, max_value=10000))
def test_get_user_by_id_fuzz(user_id):
    """Fuzz test for getting user by random ID"""
    response = client.get(f"/api/users/{user_id}")
    
    assert response.status_code in [200, 404, 403]



@given(
    conversation_id=st.integers(min_value=-1000, max_value=10000),
    sender_id=st.integers(min_value=-1000, max_value=10000),
    content=st.text(min_size=0, max_size=10000)
)
def test_create_message_fuzz(conversation_id, sender_id, content):
    """Fuzz test for message creation with various inputs"""
    payload = {
        "conversation_id": conversation_id,
        "sender_id": sender_id,
        "content": content
    }
    response = client.post("/api/messages/", json=payload)
    
    assert response.status_code in [201, 404, 403]


@given(
    conversation_id=st.integers(min_value=-1000, max_value=10000)
)
def test_get_messages_fuzz(conversation_id):
    """Fuzz test for getting messages by random conversation_id"""
    response = client.get(f"/api/messages/?conversation_id={conversation_id}")
    
    assert response.status_code in [200, 403]


@given(
    message_id=st.integers(min_value=-1000, max_value=10000),
    content=st.text(min_size=0, max_size=10000)
)
def test_update_message_fuzz(message_id, content):
    """Fuzz test for message update with various content"""
    payload = {"content": content, "conversation_id": 1, "sender_id": 1}
    response = client.put(f"/api/messages/{message_id}", json=payload)
    
    assert response.status_code in [200, 404, 403]


@given(message_id=st.integers(min_value=-1000, max_value=10000))
def test_delete_message_fuzz(message_id):
    """Fuzz test for message deletion with random message_id"""
    response = client.delete(f"/api/messages/{message_id}")
    
    assert response.status_code in [204, 404, 403]


@given(
    name=st.text(min_size=0, max_size=300),
    is_group=st.booleans(),
    participant_ids=st.lists(st.integers(min_value=1, max_value=1000), min_size=1, max_size=50)
)
def test_create_conversation_fuzz(name, is_group, participant_ids):
    """Fuzz test for conversation creation with various inputs"""
    payload = {
        "name": name,
        "is_group": is_group,
        "participant_ids": participant_ids
    }
    response = client.post("/api/conversations/", json=payload)
    
    assert response.status_code in [201, 404, 403]


@given(
    user_id=st.integers(min_value=-1000, max_value=10000)
)
def test_list_conversations_fuzz(user_id):
    """Fuzz test for listing conversations by random user_id"""
    response = client.get(f"/api/conversations/?user_id={user_id}")
    
    assert response.status_code in [200, 403]


@given(
    conversation_id=st.integers(min_value=-1000, max_value=10000)
)
def test_get_conversation_by_id_fuzz(conversation_id):
    """Fuzz test for getting conversation by random ID"""
    response = client.get(f"/api/conversations/{conversation_id}")
    
    assert response.status_code in [200, 404, 403]


@given(
    url=st.text(min_size=0, max_size=500),
    event_type=st.sampled_from([
        "message.created", "message.updated", "message.deleted",
        "conversation.created", "conversation.updated", "user.joined", "user.left"
    ]),
    secret=st.text(min_size=0, max_size=300)
)
def test_create_webhook_fuzz(url, event_type, secret):
    """Fuzz test for webhook creation with various inputs"""
    payload = {
        "url": url,
        "event_type": event_type,
        "secret": secret
    }
    response = client.post("/api/webhooks/", json=payload)

    assert response.status_code in [201, 400, 403]


@given(webhook_id=st.integers(min_value=-1000, max_value=10000))
def test_get_webhook_by_id_fuzz(webhook_id):
    """Fuzz test for getting webhook by random ID"""
    response = client.get(f"/api/webhooks/{webhook_id}")
    
    assert response.status_code in [200, 404, 403]


@given(webhook_id=st.integers(min_value=-1000, max_value=10000))
def test_delete_webhook_fuzz(webhook_id):
    """Fuzz test for webhook deletion with random webhook_id"""
    response = client.delete(f"/api/webhooks/{webhook_id}")
    
    assert response.status_code in [204, 404, 403]


@given(st.text())
def test_invalid_json_endpoints(payload_text):
    """Fuzz test for invalid endpoint paths"""
    response = client.post(f"/api/{payload_text}", json={"test": "data"})
    
    assert response.status_code in [404, 405, 403]

