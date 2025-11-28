from sqlalchemy import Column, String, Float, Integer, ForeignKey
from sqlalchemy.orm import relationship, backref
from src.models.base import Base

class Student(Base):
    __tablename__ = 'students'

    student_id = Column(String, ForeignKey('users.user_id'), primary_key=True)
    course_code = Column(String, ForeignKey('courses.course_code'), nullable=True)
    current_risk_score = Column(Float, default=0.0)
    consecutive_misses = Column(Integer, default=0)

    user = relationship("User", backref=backref("student_profile", uselist=False, cascade="all, delete-orphan"))
    course = relationship("Course", backref="students")
