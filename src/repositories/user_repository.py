from src.repositories.base import BaseRepository
from src.models.user import User
from sqlalchemy.orm import Session

class UserRepository(BaseRepository[User]):
    def __init__(self, session: Session):
        super().__init__(session, User)

    def get_by_username(self, username: str) -> User | None:
        return self.session.query(User).filter_by(username=username).first()
