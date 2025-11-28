import pytest
from src.app import create_app
from src.models.user import User
from src.core.security import PasswordService

@pytest.fixture
def client(db_session):
    app = create_app("sqlite:///:memory:")
    app.config["TESTING"] = True
    app.db_session_factory = lambda: db_session # Override session factory
    
    with app.test_client() as client:
        yield client

def test_sql_injection_login(client, db_session):
    # Setup
    ps = PasswordService()
    user = User(user_id="admin", username="admin", password_hash=ps.hash_password("admin123"), roles=["ADMIN"])
    db_session.add(user)
    db_session.commit()
    
    # Action: Attempt SQL Injection in username
    payload = {
        "username": "admin' OR '1'='1",
        "password": "wrongpassword"
    }
    response = client.post("/auth/login", json=payload)
    
    # Assert
    # Should fail auth (401) or be treated as literal string (401), NOT bypass (200) or error (500)
    assert response.status_code == 401
    assert "access_token" not in response.json

def test_sql_injection_password(client, db_session):
    # Setup
    ps = PasswordService()
    user = User(user_id="admin2", username="admin2", password_hash=ps.hash_password("admin123"), roles=["ADMIN"])
    db_session.add(user)
    db_session.commit()
    
    # Action: Attempt SQL Injection in password
    payload = {
        "username": "admin2",
        "password": "admin123' OR '1'='1"
    }
    response = client.post("/auth/login", json=payload)
    
    # Assert
    assert response.status_code == 401
