import pytest
from fastapi.testclient import TestClient
from hypothesis import given, strategies as st
from app.main import app

client = TestClient(app)

@given(name=st.text(min_size=0, max_size=300), description=st.text(max_size=500))
def test_create_role_fuzz(name, description):
    # We expect roles with empty name or overly long names to be rejected
    payload = {"name": name, "description": description}
    response = client.post("/api/roles/", json=payload)

    if not name or len(name) > 50:
        assert response.status_code == 400
    else:
        # valid-ish name should either create or conflict if already exists
        assert response.status_code in (201, 409)


@given(role_id=st.integers(min_value=-1000, max_value=1000))
def test_create_user_with_random_role(role_id):
    # Attempt to register a user with random role_id values
    payload = {
        "email": f"user{abs(role_id)}@example.com",
        "username": f"user_{abs(role_id)}",
        "password": "StrongPass1",
        "role_id": role_id
    }
    response = client.post("/api/auth/register", json=payload)

    # If role_id corresponds to an existing role, registration should succeed
    # Otherwise we expect a 400 error for invalid role_id
    if response.status_code == 201:
        assert response.json()["id"] is not None
    else:
        assert response.status_code == 400
