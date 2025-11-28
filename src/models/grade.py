from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship, backref
from src.models.base import Base

class ModuleGrade(Base):
    __tablename__ = 'module_grades'

    grade_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, ForeignKey('students.student_id'), nullable=False)
    module_code = Column(String, ForeignKey('modules.module_code'), nullable=False)
    final_grade = Column(Float, nullable=False)

    student = relationship("Student", backref=backref("grades", cascade="all, delete-orphan"))
    module = relationship("Module", backref="grades")
