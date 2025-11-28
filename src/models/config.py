from sqlalchemy import Column, String, JSON
from src.models.base import Base

class SystemConfig(Base):
    __tablename__ = 'system_config'

    config_key = Column(String, primary_key=True)
    config_value = Column(JSON, nullable=False)
