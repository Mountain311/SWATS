from src.repositories.grade_repository import GradeRepository
from src.repositories.module_repository import ModuleRepository
from src.models.grade import ModuleGrade

class GradeService:
    def __init__(self, grade_repo: GradeRepository, module_repo: ModuleRepository):
        self.grade_repo = grade_repo
        self.module_repo = module_repo

    def update_grade(self, user_id: str, role: str, module_code: str, student_id: str, grade: float) -> None:
        # 1. Verify Permissions
        if role != 'DIRECTOR':
            module = self.module_repo.get_by_id(module_code)
            if not module:
                raise ValueError(f"Module {module_code} not found")
            
            if module.leader_user_id != user_id:
                raise PermissionError("User is not the leader of this module")
            
        # 2. Get or Create Grade
        grade_record = self.grade_repo.get_by_student_module(student_id, module_code)
        if not grade_record:
            grade_record = ModuleGrade(student_id=student_id, module_code=module_code, final_grade=grade)
            self.grade_repo.create(grade_record)
        else:
            # 3. Update Grade
            grade_record.final_grade = grade
            self.grade_repo.save_grade(grade_record)
