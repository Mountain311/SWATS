import pytest
from unittest.mock import MagicMock, patch
from src.services.auth_service import AuthService
from src.models.user import User

@pytest.fixture
def mock_user_repo():
    return MagicMock()

@pytest.fixture
def mock_token_service():
    return MagicMock()

@pytest.fixture
def auth_service(mock_user_repo, mock_token_service):
    return AuthService(mock_user_repo, mock_token_service)

def test_login_multi_role(auth_service, mock_user_repo):
    # Setup user with 2 roles
    user = User(user_id="u1", username="prof", password_hash="hash", roles=["DIRECTOR", "LEADER"])
    mock_user_repo.get_by_username.return_value = user
    # Mock password verification
    with patch('src.services.auth_service.PasswordService') as MockPasswordService:
        MockPasswordService.verify_password.return_value = True
        
        response = auth_service.login("prof", "password")
        
        assert response["status"] == "SELECT_CONTEXT"
        assert "DIRECTOR" in response["roles"]
        assert "LEADER" in response["roles"]

def test_login_single_role(auth_service, mock_user_repo, mock_token_service):
    # Setup user with 1 role
    user = User(user_id="u2", username="student", password_hash="hash", roles=["STUDENT"])
    mock_user_repo.get_by_username.return_value = user
    
    with patch('src.services.auth_service.PasswordService') as MockPasswordService:
        MockPasswordService.verify_password.return_value = True
        mock_token_service.create_token.return_value = "jwt_token"
        
        response = auth_service.login("student", "password")
        
        assert response["status"] == "SUCCESS"
        assert response["token"] == "jwt_token"
