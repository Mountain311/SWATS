import pytest
from unittest.mock import MagicMock
from src.services.grade_service import GradeService
from src.models.module import Module

def test_update_grade_unauthorized():
    grade_repo = MagicMock()
    module_repo = MagicMock()
    service = GradeService(grade_repo, module_repo)
    
    # Setup: Module led by "prof1"
    module = Module(module_code="CS101", leader_user_id="prof1")
    module_repo.get_by_id.return_value = module
    
    # Action: "prof2" tries to update grade
    with pytest.raises(PermissionError, match="User is not the leader of this module"):
        service.update_grade(
            user_id="prof2",
            module_code="CS101",
            student_id="s1",
            grade=85.0
        )

def test_update_grade_authorized():
    grade_repo = MagicMock()
    module_repo = MagicMock()
    service = GradeService(grade_repo, module_repo)
    
    # Setup: Module led by "prof1"
    module = Module(module_code="CS101", leader_user_id="prof1")
    module_repo.get_by_id.return_value = module
    
    # Action: "prof1" updates grade
    service.update_grade(
        user_id="prof1",
        module_code="CS101",
        student_id="s1",
        grade=85.0
    )
    
    # Assert: Repo save called
    grade_repo.save_grade.assert_called()
