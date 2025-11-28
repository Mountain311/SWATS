from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.grade_service import GradeService
from src.repositories.grade_repository import GradeRepository
from src.repositories.module_repository import ModuleRepository
from flask import current_app, request
from src.api.decorators import requires_role
from src.services.token_service import TokenService

blp = Blueprint("grades", "grades", url_prefix="/grades", description="Grade operations")

class UpdateGradeSchema(Schema):
    module_code = fields.Str(required=True)
    student_id = fields.Str(required=True)
    grade = fields.Float(required=True)

@blp.route("/update")
class UpdateGrade(MethodView):
    @requires_role("STAFF", "DIRECTOR")
    @blp.arguments(UpdateGradeSchema)
    def post(self, data):
        """Update or create a grade for a student in a module"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        leader_id = payload.get("sub")
        role = payload.get("role")
        
        db_session = current_app.db_session_factory()
        grade_repo = GradeRepository(db_session)
        module_repo = ModuleRepository(db_session)
        service = GradeService(grade_repo, module_repo)
        
        try:
            service.update_grade(
                user_id=leader_id,
                role=role,
                module_code=data["module_code"],
                student_id=data["student_id"],
                grade=data["grade"]
            )
            db_session.commit()
            return {"message": "Grade updated successfully"}, 200
        except PermissionError as e:
            abort(403, message=str(e))
        except ValueError as e:
            abort(400, message=str(e))
        except Exception as e:
            abort(500, message=str(e))
        finally:
            db_session.close()
