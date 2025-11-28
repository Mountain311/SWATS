import pytest
from io import StringIO
import csv
from src.services.admin_service import AdminService
from src.repositories.user_repository import UserRepository
from src.core.security import PasswordService
from src.models.user import User
from src.models.student import Student

def test_user_import_flow(db_session):
    """
    T-INT-07: User Import Flow.
    Upload CSV with "testuser,STUDENT".
    User "testuser" is created with password "resutset".
    Student record is created.
    """
    # Setup
    user_repo = UserRepository(db_session)
    password_service = PasswordService()
    service = AdminService(user_repo, password_service)
    
    csv_content = "username,type\ntestuser,STUDENT\nstaff1,OFFICER"
    csv_file = StringIO(csv_content)
    csv_input = csv.DictReader(csv_file)
    
    # Execution (Simulating the API logic)
    count = 0
    for row in csv_input:
        username = row["username"]
        user_type = row["type"].upper()
        password = username[::-1]
        
        service.create_user(username, password, [user_type])
        
        if user_type == "STUDENT":
            student = Student(student_id=username)
            db_session.add(student)
        count += 1
            
    db_session.commit()
    
    # Verification
    assert count == 2
    
    # Check User
    user = db_session.query(User).filter_by(username="testuser").first()
    assert user is not None
    assert "STUDENT" in user.roles
    assert password_service.verify_password("resutset", user.password_hash)
    
    # Check Student
    student = db_session.query(Student).filter_by(student_id="testuser").first()
    assert student is not None
    
    # Check Officer
    officer = db_session.query(User).filter_by(username="staff1").first()
    assert officer is not None
    assert "OFFICER" in officer.roles
