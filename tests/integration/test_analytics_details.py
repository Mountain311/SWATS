import pytest
from src.services.analytics_service import AnalyticsService
from src.repositories.student_repository import StudentRepository
from src.services.anonymization_service import AnonymizationService
from src.models.student import Student
from src.models.user import User
from src.models.survey import WellbeingSurvey, SurveyStatus

def test_get_student_details_includes_surveys(db_session):
    """
    Test that get_student_details includes survey history.
    """
    # Setup
    user = User(user_id="testuser", username="testuser", password_hash="hash", roles=["STUDENT"])
    student = Student(student_id="testuser", current_risk_score=50.0)
    student.user = user
    
    survey1 = WellbeingSurvey(student_id="testuser", week=1, year=2023, stress=3, sleep=7, status=SurveyStatus.COMPLETED)
    survey2 = WellbeingSurvey(student_id="testuser", week=2, year=2023, stress=5, sleep=4, status=SurveyStatus.COMPLETED)
    
    db_session.add(user)
    db_session.add(student)
    db_session.add(survey1)
    db_session.add(survey2)
    db_session.commit()
    
    repo = StudentRepository(db_session)
    anon_service = AnonymizationService()
    service = AnalyticsService(repo, anon_service)
    
    # Execution
    details = service.get_student_details("testuser")
    
    # Verification
    assert details is not None
    assert "surveys" in details
    assert len(details["surveys"]) == 2
    
    s1 = next(s for s in details["surveys"] if s["week"] == 1)
    assert s1["stress"] == 3
    assert s1["sleep"] == 7
    
    s2 = next(s for s in details["surveys"] if s["week"] == 2)
    assert s2["stress"] == 5
    assert s2["sleep"] == 4
