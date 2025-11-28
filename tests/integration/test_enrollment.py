import pytest
from src.services.enrollment_service import EnrollmentService
from src.models.student import Student
from src.models.course import Course
from src.models.module import Module
from src.models.enrollment import StudentModule

def test_enrollment_flow(db_session):
    """
    T-INT-08: Enrollment Flow.
    Enroll "testuser" in "CS101".
    Querying student_modules returns a row for "testuser" and "CS101".
    """
    # Setup Data
    student = Student(student_id="teststudent")
    course = Course(course_code="CS", name="Computer Science")
    module = Module(module_code="CS101", course_code="CS")
    
    db_session.add(student)
    db_session.add(course)
    db_session.add(module)
    db_session.commit()
    
    service = EnrollmentService(db_session)
    
    # Test Course Enrollment
    service.enroll_student_course("teststudent", "CS")
    
    updated_student = db_session.query(Student).filter_by(student_id="teststudent").first()
    assert updated_student.course_code == "CS"
    
    # Test Module Enrollment
    service.enroll_student_module("teststudent", "CS101")
    
    enrollment = db_session.query(StudentModule).filter_by(student_id="teststudent", module_code="CS101").first()
    assert enrollment is not None
    assert enrollment.student_id == "teststudent"
    assert enrollment.module_code == "CS101"

def test_enrollment_idempotency(db_session):
    # Setup
    student = Student(student_id="teststudent2")
    course = Course(course_code="CS", name="Computer Science")
    module = Module(module_code="CS102", course_code="CS")
    db_session.add(student)
    db_session.add(course)
    db_session.add(module)
    db_session.commit()
    
    service = EnrollmentService(db_session)
    
    # Enroll twice
    service.enroll_student_module("teststudent2", "CS102")
    service.enroll_student_module("teststudent2", "CS102")
    
    # Should be only 1 record
    count = db_session.query(StudentModule).filter_by(student_id="teststudent2", module_code="CS102").count()
    assert count == 1
