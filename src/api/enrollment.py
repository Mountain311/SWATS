from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.enrollment_service import EnrollmentService
from src.models.student import Student
from src.models.course import Course
from src.models.module import Module
from flask import current_app
from src.api.decorators import requires_role

blp = Blueprint("enrollment", "enrollment", url_prefix="/enrollment", description="Academic Enrollment")

class EnrollmentSchema(Schema):
    student_id = fields.String(required=True)
    code = fields.String(required=True) # Course or Module code

@blp.route("/course")
class CourseEnrollment(MethodView):
    @requires_role("DIRECTOR")
    @blp.arguments(EnrollmentSchema)
    def post(self, data):
        """Enroll student in a course"""
        db_session = current_app.db_session_factory()
        service = EnrollmentService(db_session)
        try:
            service.enroll_student_course(data["student_id"], data["code"])
            return {"message": "Enrolled in course successfully"}, 200
        except ValueError as e:
            abort(400, message=str(e))
        finally:
            db_session.close()

@blp.route("/module")
class ModuleEnrollment(MethodView):
    @requires_role("DIRECTOR")
    @blp.arguments(EnrollmentSchema)
    def post(self, data):
        """Enroll student in a module"""
        db_session = current_app.db_session_factory()
        service = EnrollmentService(db_session)
        try:
            service.enroll_student_module(data["student_id"], data["code"])
            return {"message": "Enrolled in module successfully"}, 200
        except Exception as e:
            abort(400, message=str(e))
        finally:
            db_session.close()

@blp.route("/options")
class EnrollmentOptions(MethodView):
    @requires_role("DIRECTOR")
    def get(self):
        """Get lists of students, courses, modules"""
        db_session = current_app.db_session_factory()
        try:
            students = db_session.query(Student).all()
            courses = db_session.query(Course).all()
            modules = db_session.query(Module).all()
            
            return {
                "students": [{"id": s.student_id} for s in students],
                "courses": [{"code": c.course_code, "name": c.name} for c in courses],
                "modules": [{"code": m.module_code, "course": m.course_code} for m in modules]
            }
        finally:
            db_session.close()
