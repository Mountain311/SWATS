from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.analytics_service import AnalyticsService
from src.services.anonymization_service import AnonymizationService
from src.repositories.student_repository import StudentRepository
from flask import current_app, request
from src.api.decorators import requires_role
from src.services.token_service import TokenService

blp = Blueprint("analytics", "analytics", url_prefix="/analytics", description="Analytics and Risk")

class RiskDataSchema(Schema):
    student_id = fields.String()
    risk_score = fields.Float()
    username = fields.String(dump_only=True) # Only present if not anonymized

@blp.route("/correlations")
class Correlations(MethodView):
    @requires_role("DIRECTOR")
    @blp.response(200, RiskDataSchema(many=True))
    def get(self):
        """Get anonymized correlation data for Directors"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        user_id = payload.get("sub")
        role = payload.get("role")

        db_session = current_app.db_session_factory()
        student_repo = StudentRepository(db_session)
        anon_service = AnonymizationService()
        service = AnalyticsService(student_repo, anon_service)
        
        try:
            return service.get_correlations(role, user_id)
        finally:
            db_session.close()

@blp.route("/risk-list")
class RiskList(MethodView):
    @requires_role("OFFICER", "DIRECTOR")
    @blp.response(200, RiskDataSchema(many=True))
    def get(self):
        """Get risk list (Full for Officer, Anonymized for Director)"""
        import traceback
        try:
            auth_header = request.headers.get('Authorization')
            token = auth_header.split(" ")[1]
            payload = TokenService.decode_token(token)
            user_id = payload.get("sub")
            role = payload.get("role")

            db_session = current_app.db_session_factory()
            student_repo = StudentRepository(db_session)
            anon_service = AnonymizationService()
            service = AnalyticsService(student_repo, anon_service)
            
            return service.get_risk_list(role, user_id)
        except Exception as e:
            traceback.print_exc()
            abort(500, message=str(e))
        finally:
            if 'db_session' in locals():
                db_session.close()

class AcademicDataSchema(Schema):
    student_id = fields.String()
    username = fields.String()
    average_grade = fields.Float()
    attendance_percentage = fields.Float()

class AcademicStatsSchema(Schema):
    courses = fields.List(fields.Dict())
    modules = fields.List(fields.Dict())

@blp.route("/academic-list")
class AcademicList(MethodView):
    @requires_role("DIRECTOR")
    @blp.response(200, AcademicDataSchema(many=True))
    def get(self):
        """Get academic list for Directors (No Risk Scores)"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        user_id = payload.get("sub")

        db_session = current_app.db_session_factory()
        student_repo = StudentRepository(db_session)
        anon_service = AnonymizationService()
        service = AnalyticsService(student_repo, anon_service)
        
        try:
            return service.get_academic_list(user_id)
        finally:
            db_session.close()

@blp.route("/academic-stats")
class AcademicStats(MethodView):
    @requires_role("DIRECTOR")
    @blp.response(200, AcademicStatsSchema)
    def get(self):
        """Get academic stats for Directors"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        user_id = payload.get("sub")

        db_session = current_app.db_session_factory()
        student_repo = StudentRepository(db_session)
        anon_service = AnonymizationService()
        service = AnalyticsService(student_repo, anon_service)
        
        try:
            return service.get_academic_stats(user_id)
        finally:
            db_session.close()

class StudentDetailSchema(Schema):
    student_id = fields.String()
    username = fields.String()
    risk_score = fields.Float(dump_default=None, allow_none=True)
    attendance = fields.List(fields.Dict())
    grades = fields.List(fields.Dict())
    surveys = fields.List(fields.Dict(), dump_default=[])

@blp.route("/student/<student_id>")
class StudentDetails(MethodView):
    @requires_role("OFFICER", "DIRECTOR")
    @blp.response(200, StudentDetailSchema)
    def get(self, student_id):
        """Get detailed student data for Officer/Director"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        role = payload.get("role")
        print(f"DEBUG: StudentDetails.get called for {student_id} by role {role}")

        db_session = current_app.db_session_factory()
        student_repo = StudentRepository(db_session)
        anon_service = AnonymizationService()
        service = AnalyticsService(student_repo, anon_service)
        
        try:
            data = service.get_student_details(student_id)
            if not data:
                abort(404, message="Student not found")
            
            # Filter data for Directors
            if role == 'DIRECTOR':
                if 'surveys' in data:
                    del data['surveys']
                if 'risk_score' in data:
                    del data['risk_score']
                
            return data
        except Exception as e:
            print(f"ERROR: StudentDetails.get failed: {str(e)}")
            abort(500, message=f"Internal Server Error: {str(e)}")
        finally:
            db_session.close()
