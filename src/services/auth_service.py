from typing import Dict, Any, List
from src.repositories.user_repository import UserRepository
from src.services.token_service import TokenService
from src.core.security import PasswordService

class AuthService:
    def __init__(self, user_repo: UserRepository, token_service: TokenService):
        self.user_repo = user_repo
        self.token_service = token_service

    def login(self, username: str, password: str, role: str = None) -> Dict[str, Any]:
        # 1. Get user
        user = self.user_repo.get_by_username(username) # Need to implement this in UserRepository!
        if not user:
            raise ValueError("Invalid credentials")

        # 2. Verify password
        if not PasswordService.verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")
        
        # 3. Check roles
        roles = user.roles if isinstance(user.roles, list) else []
        
        if not roles:
             raise ValueError("User has no assigned roles")

        # If role is specified, verify it and issue token
        if role:
            if role not in roles:
                raise ValueError("Invalid role for user")
            token = self.token_service.create_token(user.user_id, role)
            return {
                "status": "SUCCESS",
                "token": token
            }

        # If multiple roles and no selection, ask to select
        if len(roles) > 1:
            return {
                "status": "SELECT_CONTEXT",
                "roles": roles
            }
        # If single role, auto-select
        elif len(roles) == 1:
            token = self.token_service.create_token(user.user_id, roles[0])
            return {
                "status": "SUCCESS",
                "token": token
            }
