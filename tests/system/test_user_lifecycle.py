import pytest
from src.models.user import User
from src.models.student import Student
from src.models.survey import WellbeingSurvey
from src.services.admin_service import AdminService
from src.repositories.user_repository import UserRepository
from src.repositories.student_repository import StudentRepository
from src.repositories.survey_repository import SurveyRepository

def test_soft_delete_user(db_session):
    # Setup
    user = User(user_id="u1", username="user1", password_hash="hash", roles=["STUDENT"])
    db_session.add(user)
    db_session.commit()
    
    user_repo = UserRepository(db_session)
    admin_service = AdminService(user_repo)
    
    # Action
    admin_service.soft_delete_user("u1")
    
    # Assert
    u = user_repo.get_by_id("u1")
    assert u is not None
    assert u.is_active is False
    # In a real login test, we would verify login fails, but here we check the flag

def test_hard_delete_user(db_session):
    # Setup: User + Student + Survey (Cascade check)
    user = User(user_id="u2", username="user2", password_hash="hash", roles=["STUDENT"])
    db_session.add(user)
    
    student = Student(student_id="u2")
    db_session.add(student)
    
    survey = WellbeingSurvey(student_id="u2", week=1, year=2023)
    db_session.add(survey)
    
    db_session.commit()
    
    user_repo = UserRepository(db_session)
    admin_service = AdminService(user_repo)
    student_repo = StudentRepository(db_session)
    survey_repo = SurveyRepository(db_session)
    
    # Action
    admin_service.hard_delete_user("u2")
    
    # Assert
    # User should be gone
    assert user_repo.get_by_id("u2") is None
    
    # Student should be gone (Cascade)
    assert student_repo.get_by_id("u2") is None
    
    # Survey should be gone (Cascade)
    # We need a way to check if survey exists. 
    # SurveyRepository has get_by_student_week
    assert survey_repo.get_by_student_week("u2", 1, 2023) is None
