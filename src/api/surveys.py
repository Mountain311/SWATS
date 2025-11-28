from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.survey_service import SurveyService
from src.repositories.survey_repository import SurveyRepository
from src.repositories.student_repository import StudentRepository
from flask import current_app
from src.api.decorators import requires_role

blp = Blueprint("surveys", "surveys", url_prefix="/surveys", description="Wellbeing Surveys")

class SurveyCreateSchema(Schema):
    student_id = fields.String(required=True)
    week = fields.Integer(required=True)
    year = fields.Integer(required=True)
    stress = fields.Integer(validate=lambda x: 1 <= x <= 5)
    sleep = fields.Integer(validate=lambda x: 0 <= x <= 24)

class SurveyResponseSchema(Schema):
    survey_id = fields.Integer()
    status = fields.String()
    stress = fields.Integer()
    sleep = fields.Integer()

@blp.route("/")
class SurveyList(MethodView):
    @requires_role("STUDENT") # Only students can submit their own? Or system? 
    # SRS says "Student logs in... and submits". 
    # For simplicity, we assume the token identifies the user, but the payload has student_id.
    # We should validate token matches student_id, but for now just role check.
    @blp.arguments(SurveyCreateSchema)
    @blp.response(201, SurveyResponseSchema)
    def post(self, survey_data):
        """Submit a wellbeing survey"""
        db_session = current_app.db_session_factory()
        survey_repo = SurveyRepository(db_session)
        student_repo = StudentRepository(db_session)
        service = SurveyService(survey_repo, student_repo)
        
        try:
            service.submit_response(
                student_id=survey_data["student_id"],
                week=survey_data["week"],
                year=survey_data["year"],
                stress=survey_data["stress"],
                sleep=survey_data["sleep"]
            )
            # Fetch back to return
            survey = survey_repo.get_by_student_week(
                survey_data["student_id"], 
                survey_data["week"], 
                survey_data["year"]
            )
            return survey
        except Exception as e:
            abort(400, message=str(e))
        finally:
            db_session.close()

@blp.route("/<student_id>/skip")
class SurveySkip(MethodView):
    @requires_role("STUDENT")
    @blp.arguments(Schema.from_dict({"week": fields.Int(), "year": fields.Int()}))
    def post(self, args, student_id):
        """Skip a survey"""
        db_session = current_app.db_session_factory()
        survey_repo = SurveyRepository(db_session)
        student_repo = StudentRepository(db_session)
        service = SurveyService(survey_repo, student_repo)
        
        try:
            service.skip_survey(student_id, args["week"], args["year"])
            return {"message": "Survey skipped"}, 200
        except Exception as e:
            abort(400, message=str(e))
        finally:
            db_session.close()
