from typing import List, Dict, Any
from src.repositories.module_repository import ModuleRepository
from src.repositories.grade_repository import GradeRepository
from src.repositories.attendance_repository import AttendanceRepository
from src.models.attendance import AttendanceStatus

class ModuleService:
    def __init__(self, module_repo: ModuleRepository, grade_repo: GradeRepository, attendance_repo: AttendanceRepository):
        self.module_repo = module_repo
        self.grade_repo = grade_repo
        self.attendance_repo = attendance_repo

    def get_leader_dashboard_data(self, leader_id: str) -> List[Dict[str, Any]]:
        modules = self.module_repo.get_by_leader(leader_id)
        data = []
        
        for mod in modules:
            mod_data = {
                "module_code": mod.module_code,
                "students": []
            }
            
            # Use enrollments relationship
            for enrollment in mod.student_enrollments:
                student_id = enrollment.student_id
                
                # Get Grade
                grade = self.grade_repo.get_by_student_module(student_id, mod.module_code)
                
                # Get Attendance
                attendance = self.attendance_repo.get_by_student_module(student_id, mod.module_code)
                
                # Calculate Attendance %
                total = len(attendance)
                present = len([a for a in attendance if a.status == AttendanceStatus.PRESENT])
                att_pct = (present / total * 100) if total > 0 else 0.0
                
                mod_data["students"].append({
                    "student_id": student_id,
                    "grade": grade.final_grade if grade else None,
                    "attendance_pct": round(att_pct, 1)
                })
            
            data.append(mod_data)
            
        return data
