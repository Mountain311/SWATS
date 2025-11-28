from sqlalchemy import Column, String
from src.models.base import Base

class Course(Base):
    __tablename__ = 'courses'

    course_code = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    director_user_id = Column(String, nullable=True) # FK to users.user_id
