from sqlalchemy import Column, String, Boolean, JSON
from src.models.base import Base
from src.models.mixins import SoftDeleteMixin

class User(SoftDeleteMixin, Base):
    __tablename__ = 'users'

    user_id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    roles = Column(JSON, nullable=False)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    # is_active is inherited from SoftDeleteMixin
