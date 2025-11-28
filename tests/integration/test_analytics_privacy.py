import pytest
from src.models.student import Student
from src.models.user import User
from src.services.analytics_service import AnalyticsService
from src.services.anonymization_service import AnonymizationService
from src.repositories.student_repository import StudentRepository

def test_director_privacy(db_session):
    # Setup
    # Create User with PII
    user = User(user_id="s1", username="student1", password_hash="dummy", roles=["STUDENT"])
    # Note: User model might not have email field in this simplified version, 
    # checking src/models/user.py would confirm. 
    # Assuming username is PII enough for this test.
    db_session.add(user)
    
    # Create Student
    student = Student(student_id="s1", current_risk_score=85.0)
    db_session.add(student)
    db_session.commit()
    
    repo = StudentRepository(db_session)
    anon_service = AnonymizationService()
    service = AnalyticsService(repo, anon_service)
    
    # Action
    data = service.get_correlations("DIRECTOR")
    
    # Assert
    assert len(data) > 0
    entry = data[0]
    
    # 1. ID should be hashed
    assert entry["student_id"] != "s1" 
    assert len(entry["student_id"]) > 10 # Likely a hash
    
    # 2. PII should be absent
    assert "username" not in entry
    
    # 3. Risk score should be present
    assert entry["risk_score"] == 85.0

def test_officer_access(db_session):
    # Setup
    user = User(user_id="s2", username="student2", password_hash="dummy", roles=["STUDENT"])
    db_session.add(user)
    student = Student(student_id="s2", current_risk_score=90.0)
    db_session.add(student)
    db_session.commit()
    
    repo = StudentRepository(db_session)
    anon_service = AnonymizationService()
    service = AnalyticsService(repo, anon_service)
    
    # Action
    data = service.get_risk_list("OFFICER")
    
    # Assert
    assert len(data) > 0
    # Find our student
    entry = next((d for d in data if d["student_id"] == "s2"), None)
    assert entry is not None
    
    # 1. ID should be raw
    assert entry["student_id"] == "s2"
    
    # 2. PII should be present
    assert entry["username"] == "student2"
    
    # 3. Risk score should be present
    assert entry["risk_score"] == 90.0
