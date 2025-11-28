from typing import Optional
from src.repositories.base import BaseRepository
from src.models.grade import ModuleGrade
from sqlalchemy.orm import Session

class GradeRepository(BaseRepository[ModuleGrade]):
    def __init__(self, session: Session):
        super().__init__(session, ModuleGrade)

    def get_by_student_module(self, student_id: str, module_code: str) -> Optional[ModuleGrade]:
        return self.session.query(ModuleGrade).filter_by(
            student_id=student_id, module_code=module_code
        ).first()

    def save_grade(self, grade: ModuleGrade) -> ModuleGrade:
        return self.save(grade)
