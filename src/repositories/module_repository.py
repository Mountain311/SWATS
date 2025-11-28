from src.repositories.base import BaseRepository
from src.models.module import Module
from sqlalchemy.orm import Session

class ModuleRepository(BaseRepository[Module]):
    def __init__(self, session: Session):
        super().__init__(session, Module)
    def get_by_leader(self, leader_id: str):
        return self.session.query(Module).filter(Module.leader_user_id == leader_id).all()
