import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from src.models.base import Base
# Import all models to ensure they are registered with Base.metadata
from src.models.config import SystemConfig
from src.models.user import User
from src.models.student import Student
from src.models.course import Course
from src.models.module import Module
from src.models.survey import WellbeingSurvey
from src.models.attendance import AttendanceRegister
from src.models.grade import ModuleGrade

@pytest.fixture(scope="function")
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    Session = scoped_session(session_factory)
    session = Session()
    yield session
    session.close()
    Base.metadata.drop_all(engine)
