from src.repositories.user_repository import UserRepository

from src.core.security import PasswordService
from src.models.user import User

class AdminService:
    def __init__(self, user_repo: UserRepository, password_service: PasswordService):
        self.user_repo = user_repo
        self.password_service = password_service

    def create_user(self, username: str, password: str, roles: list, first_name: str = None, last_name: str = None) -> User:
        if self.user_repo.get_by_username(username):
            raise ValueError("Username already exists")
            
        password_hash = self.password_service.hash_password(password)
        user = User(
            user_id=username, # Simple ID generation for now
            username=username,
            password_hash=password_hash,
            roles=roles,
            first_name=first_name,
            last_name=last_name
        )
        self.user_repo.create(user)
        return user

    def soft_delete_user(self, user_id: str) -> None:
        user = self.user_repo.get_by_id(user_id)
        if user:
            user.soft_delete()
            self.user_repo.save(user)

    def hard_delete_user(self, user_id: str) -> None:
        user = self.user_repo.get_by_id(user_id)
        if user:
            self.user_repo.delete(user)
