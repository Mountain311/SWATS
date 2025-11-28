from sqlalchemy import Column, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from src.models.base import Base

class StudentModule(Base):
    __tablename__ = 'student_modules'

    student_id = Column(String, ForeignKey('students.student_id'), primary_key=True)
    module_code = Column(String, ForeignKey('modules.module_code'), primary_key=True)

    student = relationship("Student", backref="module_enrollments")
    module = relationship("Module", backref="student_enrollments")
