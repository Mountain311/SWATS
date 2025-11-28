import pytest
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base
from src.models.mixins import SoftDeleteMixin

Base = declarative_base()

class TestModel(SoftDeleteMixin, Base):
    __tablename__ = 'test_model'
    id = Column(Integer, primary_key=True)
    name = Column(String)

def test_soft_delete_defaults(db_session):
    # Create the table
    Base.metadata.create_all(db_session.bind)
    
    # Create an instance
    item = TestModel(name="test_item")
    db_session.add(item)
    db_session.commit()
    
    # Verify default is_active=True
    assert item.is_active is True
    
    # Verify soft delete
    item.soft_delete()
    assert item.is_active is False
