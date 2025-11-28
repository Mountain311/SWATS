from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from src.models.base import Base

class Module(Base):
    __tablename__ = 'modules'

    module_code = Column(String, primary_key=True)
    course_code = Column(String, ForeignKey('courses.course_code'), nullable=False)
    leader_user_id = Column(String, ForeignKey('users.user_id'), nullable=True)

    course = relationship("Course", backref="modules")
    leader = relationship("User", backref="led_modules")
