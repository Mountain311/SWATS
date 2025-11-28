from src.repositories.student_repository import StudentRepository
from src.models.enrollment import StudentModule
from src.models.student import Student
from sqlalchemy.orm import Session

class EnrollmentService:
    def __init__(self, session: Session):
        self.session = session

    def enroll_student_course(self, student_id: str, course_code: str):
        student = self.session.query(Student).filter_by(student_id=student_id).first()
        if not student:
            raise ValueError("Student not found")
        
        student.course_code = course_code
        self.session.commit()

    def enroll_student_module(self, student_id: str, module_code: str):
        # Check if already enrolled
        existing = self.session.query(StudentModule).filter_by(
            student_id=student_id, module_code=module_code
        ).first()
        
        if existing:
            return # Already enrolled
            
        enrollment = StudentModule(student_id=student_id, module_code=module_code)
        self.session.add(enrollment)
        self.session.commit()
