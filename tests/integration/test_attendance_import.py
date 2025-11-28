import pytest
from datetime import date
from src.models.attendance import AttendanceRegister, AttendanceStatus, AttendanceSource
from src.services.attendance_service import AttendanceService
from src.repositories.attendance_repository import AttendanceRepository
from src.models.student import Student
from src.models.module import Module
from src.models.course import Course
from src.models.user import User

def test_import_conflict_handling(db_session):
    # Setup dependencies (Student, Module, etc. needed for FKs)
    # Create User/Student
    user = User(user_id="s1", username="student1", password_hash="hash", roles=["STUDENT"])
    db_session.add(user)
    course = Course(course_code="CS", name="CompSci")
    db_session.add(course)
    student = Student(student_id="s1", course_code="CS")
    db_session.add(student)
    
    # Create Module
    module = Module(module_code="CS101", course_code="CS")
    db_session.add(module)
    db_session.commit()

    # Setup Service/Repo
    repo = AttendanceRepository(db_session)
    service = AttendanceService(repo)
    
    student_id = "s1"
    module_code = "CS101"
    collision_date = date(2023, 10, 1)
    
    # 1. Insert MANUAL record
    manual_record = AttendanceRegister(
        student_id=student_id,
        module_code=module_code,
        session_date=collision_date,
        status=AttendanceStatus.PRESENT,
        source=AttendanceSource.MANUAL
    )
    repo.create(manual_record)
    
    # 2. Prepare import data with conflict (e.g., trying to mark ABSENT via IMPORT)
    import_data = [
        {
            "student_id": student_id,
            "module_code": module_code,
            "session_date": collision_date,
            "status": "ABSENT"
        }
    ]
    
    # 3. Action
    results = service.import_attendance(import_data)
    
    # 4. Assert
    # Record should still be PRESENT (Manual override import)
    record = repo.get_collision(student_id, module_code, collision_date)
    assert record.status == AttendanceStatus.PRESENT
    assert record.source == AttendanceSource.MANUAL
    
    # Result should indicate skip
    assert results["skipped"] == 1
    assert results["imported"] == 0
    assert "Skipped manual record" in results["errors"][0]
