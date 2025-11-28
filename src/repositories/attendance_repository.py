from typing import Optional
from datetime import date
from src.repositories.base import BaseRepository
from src.models.attendance import AttendanceRegister
from sqlalchemy.orm import Session

class AttendanceRepository(BaseRepository[AttendanceRegister]):
    def __init__(self, session: Session):
        super().__init__(session, AttendanceRegister)

    def get_collision(self, student_id: str, module_code: str, session_date: date) -> Optional[AttendanceRegister]:
        return self.session.query(AttendanceRegister).filter_by(
            student_id=student_id,
            module_code=module_code,
            session_date=session_date
        ).first()

    def get_by_student_module(self, student_id: str, module_code: str):
        return self.session.query(AttendanceRegister).filter_by(
            student_id=student_id,
            module_code=module_code
        ).all()
