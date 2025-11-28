from sqlalchemy import Column, Integer, String, Date, Enum, ForeignKey
from sqlalchemy.orm import relationship, backref
from src.models.base import Base
import enum

class AttendanceStatus(enum.Enum):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"

class AttendanceSource(enum.Enum):
    MANUAL = "MANUAL"
    IMPORT = "IMPORT"

class AttendanceRegister(Base):
    __tablename__ = 'attendance_registers'

    register_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, ForeignKey('students.student_id'), nullable=False)
    module_code = Column(String, ForeignKey('modules.module_code'), nullable=False)
    session_date = Column(Date, nullable=False)
    status = Column(Enum(AttendanceStatus), nullable=False)
    source = Column(Enum(AttendanceSource), default=AttendanceSource.MANUAL)

    student = relationship("Student", backref=backref("attendance_records", cascade="all, delete-orphan"))
    module = relationship("Module", backref="attendance_registers")
