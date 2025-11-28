from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask import current_app, request
from src.api.decorators import requires_role
from src.repositories.module_repository import ModuleRepository
from src.repositories.grade_repository import GradeRepository
from src.repositories.attendance_repository import AttendanceRepository
from src.services.module_service import ModuleService
from src.services.token_service import TokenService

blp = Blueprint("modules", "modules", url_prefix="/modules", description="Module operations")

@blp.route("/my-modules")
class MyModules(MethodView):
    @requires_role("STAFF") # Using STAFF as per seed/implementation
    def get(self):
        """Get modules led by the current user"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        user_id = payload.get("sub")
        
        db_session = current_app.db_session_factory()
        module_repo = ModuleRepository(db_session)
        grade_repo = GradeRepository(db_session)
        attendance_repo = AttendanceRepository(db_session)
        service = ModuleService(module_repo, grade_repo, attendance_repo)
        
        try:
            data = service.get_leader_dashboard_data(user_id)
            return data, 200
        except Exception as e:
            abort(500, message=str(e))
        finally:
            db_session.close()
