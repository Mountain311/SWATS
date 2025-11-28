from typing import List, Dict, Any
from src.repositories.attendance_repository import AttendanceRepository
from src.models.attendance import AttendanceRegister, AttendanceStatus, AttendanceSource

from datetime import date
from src.repositories.module_repository import ModuleRepository

class AttendanceService:
    def __init__(self, attendance_repo: AttendanceRepository, module_repo: ModuleRepository = None):
        self.attendance_repo = attendance_repo
        self.module_repo = module_repo

    def submit_register(self, leader_id: str, module_code: str, session_date: date, attendance_list: List[Dict[str, str]]):
        # Verify leader
        if self.module_repo:
            module = self.module_repo.get_by_id(module_code)
            if not module:
                raise ValueError(f"Module {module_code} not found")
            if module.leader_user_id != leader_id:
                raise PermissionError("User is not the leader of this module")
        
        count = 0
        for item in attendance_list:
            student_id = item["student_id"]
            status = item["status"]
            
            # Upsert logic
            existing = self.attendance_repo.get_collision(student_id, module_code, session_date)
            if existing:
                existing.status = AttendanceStatus(status)
                existing.source = AttendanceSource.MANUAL
                self.attendance_repo.save(existing)
            else:
                new_record = AttendanceRegister(
                    student_id=student_id,
                    module_code=module_code,
                    session_date=session_date,
                    status=AttendanceStatus(status),
                    source=AttendanceSource.MANUAL
                )
                self.attendance_repo.create(new_record)
            count += 1
        return {"processed": count}

    def update_attendance_record(self, user_id: str, role: str, module_code: str, student_id: str, session_date: date, status: str) -> None:
        # 1. Verify Permissions
        if role == 'STAFF':
            if self.module_repo:
                module = self.module_repo.get_by_id(module_code)
                if not module:
                    raise ValueError(f"Module {module_code} not found")
                if module.leader_user_id != user_id:
                    raise PermissionError("User is not the leader of this module")
            else:
                raise ValueError("ModuleRepository not injected")
        elif role not in ['OFFICER', 'DIRECTOR']:
             raise PermissionError("Insufficient permissions")

        # 2. Upsert Record
        existing = self.attendance_repo.get_collision(student_id, module_code, session_date)
        if existing:
            existing.status = AttendanceStatus(status)
            existing.source = AttendanceSource.MANUAL
            self.attendance_repo.save(existing)
        else:
            new_record = AttendanceRegister(
                student_id=student_id,
                module_code=module_code,
                session_date=session_date,
                status=AttendanceStatus(status),
                source=AttendanceSource.MANUAL
            )
            self.attendance_repo.create(new_record)

    def import_attendance(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        results = {"imported": 0, "skipped": 0, "errors": []}
        
        for row in data:
            student_id = row["student_id"]
            module_code = row["module_code"]
            session_date = row["session_date"]
            status_str = row["status"]
            
            # Check for collision
            existing = self.attendance_repo.get_collision(student_id, module_code, session_date)
            
            if existing:
                if existing.source == AttendanceSource.MANUAL:
                    results["skipped"] += 1
                    results["errors"].append(f"Skipped manual record for {student_id} on {session_date}")
                    continue
                else:
                    # Update existing IMPORT record
                    existing.status = AttendanceStatus(status_str)
                    existing.source = AttendanceSource.IMPORT
                    self.attendance_repo.save(existing)
                    results["imported"] += 1
            else:
                # Create new record
                new_record = AttendanceRegister(
                    student_id=student_id,
                    module_code=module_code,
                    session_date=session_date,
                    status=AttendanceStatus(status_str),
                    source=AttendanceSource.IMPORT
                )
                self.attendance_repo.create(new_record)
                results["imported"] += 1
                
        return results
