import pytest
from unittest.mock import MagicMock
from src.services.survey_service import SurveyService
from src.models.survey import WellbeingSurvey, SurveyStatus
from src.models.student import Student

@pytest.fixture
def mock_survey_repo():
    return MagicMock()

@pytest.fixture
def mock_student_repo():
    return MagicMock()

@pytest.fixture
def survey_service(mock_survey_repo, mock_student_repo):
    return SurveyService(mock_survey_repo, mock_student_repo)

def test_skip_survey(survey_service, mock_survey_repo, mock_student_repo):
    # Setup
    student_id = "s1"
    week = 5
    year = 2023
    
    # Mock existing student
    student = Student(student_id=student_id, consecutive_misses=0)
    mock_student_repo.get_by_id.return_value = student
    
    # Mock existing pending survey or create new one if not exists
    # For this test, let's assume we are skipping a specific survey instance
    # But usually skip_survey might take student_id, week, year
    
    # Let's assume the service creates/retrieves the survey and then updates it
    survey = WellbeingSurvey(survey_id=1, student_id=student_id, week=week, year=year, status=SurveyStatus.PENDING)
    mock_survey_repo.get_by_student_week.return_value = survey
    
    # Action
    survey_service.skip_survey(student_id, week, year)
    
    # Assert
    assert survey.status == SurveyStatus.SKIPPED
    assert student.consecutive_misses == 1
    mock_survey_repo.save.assert_called() # or commit
    mock_student_repo.save.assert_called() # or commit

def test_submit_response_idempotency(survey_service, mock_survey_repo, mock_student_repo):
    # Setup
    student_id = "s1"
    week = 5
    year = 2023
    stress_score = 3
    sleep_hours = 7
    
    # Mock existing pending survey
    survey = WellbeingSurvey(survey_id=1, student_id=student_id, week=week, year=year, status=SurveyStatus.PENDING)
    mock_survey_repo.get_by_student_week.return_value = survey
    
    # Action
    survey_service.submit_response(student_id, week, year, stress_score, sleep_hours)
    
    # Assert
    assert survey.status == SurveyStatus.COMPLETED
    assert survey.stress == stress_score
    assert survey.sleep == sleep_hours
    # Verify we didn't create a NEW survey (create shouldn't be called if we found one, or save is called on existing)
    # If implementation uses 'create' for new and 'save' for existing, we check that.
    # Or if it uses upsert, we check that.
    # Let's assume we update the existing object.
    mock_survey_repo.create.assert_not_called()
    mock_survey_repo.save.assert_called_with(survey)
