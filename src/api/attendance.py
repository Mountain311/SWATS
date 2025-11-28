from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.attendance_service import AttendanceService
from src.repositories.attendance_repository import AttendanceRepository
from src.repositories.module_repository import ModuleRepository
from flask import current_app, request
from src.api.decorators import requires_role
from src.services.token_service import TokenService
import csv
import io
from datetime import datetime

blp = Blueprint("attendance", "attendance", url_prefix="/attendance", description="Attendance operations")

class SubmitRegisterSchema(Schema):
    module_code = fields.Str(required=True)
    session_date = fields.Date(required=True)
    attendance = fields.List(fields.Dict(keys=fields.Str(), values=fields.Str()), required=True)

@blp.route("/submit-register")
class SubmitRegister(MethodView):
    @requires_role("STAFF")
    @blp.arguments(SubmitRegisterSchema)
    def post(self, data):
        """Submit attendance register for a lecture session"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        leader_id = payload.get("sub")
        
        db_session = current_app.db_session_factory()
        attendance_repo = AttendanceRepository(db_session)
        module_repo = ModuleRepository(db_session)
        service = AttendanceService(attendance_repo, module_repo)
        
        try:
            result = service.submit_register(
                leader_id=leader_id,
                module_code=data["module_code"],
                session_date=data["session_date"],
                attendance_list=data["attendance"]
            )
            db_session.commit()
            return result, 200
        except PermissionError as e:
            abort(403, message=str(e))
        except Exception as e:
            abort(400, message=str(e))
        finally:
            db_session.close()

class UpdateAttendanceSchema(Schema):
    module_code = fields.Str(required=True)
    student_id = fields.Str(required=True)
    session_date = fields.Date(required=True)
    status = fields.Str(required=True)

@blp.route("/update")
class UpdateAttendance(MethodView):
    @requires_role("STAFF", "DIRECTOR", "OFFICER")
    @blp.arguments(UpdateAttendanceSchema)
    def post(self, data):
        """Update a specific attendance record"""
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(" ")[1]
        payload = TokenService.decode_token(token)
        user_id = payload.get("sub")
        role = payload.get("role")
        
        db_session = current_app.db_session_factory()
        attendance_repo = AttendanceRepository(db_session)
        module_repo = ModuleRepository(db_session)
        service = AttendanceService(attendance_repo, module_repo)
        
        try:
            service.update_attendance_record(
                user_id=user_id,
                role=role,
                module_code=data["module_code"],
                student_id=data["student_id"],
                session_date=data["session_date"],
                status=data["status"]
            )
            db_session.commit()
            return {"message": "Attendance updated successfully"}, 200
        except PermissionError as e:
            abort(403, message=str(e))
        except ValueError as e:
            abort(400, message=str(e))
        except Exception as e:
            abort(500, message=str(e))
        finally:
            db_session.close()

@blp.route("/import")
class AttendanceImport(MethodView):
    @requires_role("OFFICER")
    def post(self):
        """Import attendance from CSV"""
        if 'file' not in request.files:
            abort(400, message="No file part")
            
        file = request.files['file']
        if file.filename == '':
            abort(400, message="No selected file")
            
        if not file.filename.endswith('.csv'):
            abort(400, message="File must be CSV")

        try:
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.DictReader(stream)
            
            data = []
            for row in csv_input:
                # Basic validation/conversion
                # Expected CSV headers: student_id, module_code, date, status
                data.append({
                    "student_id": row["student_id"],
                    "module_code": row["module_code"],
                    "session_date": datetime.strptime(row["date"], "%Y-%m-%d").date(),
                    "status": row["status"]
                })
                
            db_session = current_app.db_session_factory()
            repo = AttendanceRepository(db_session)
            service = AttendanceService(repo)
            
            results = service.import_attendance(data)
            return results, 200
            
        except Exception as e:
            abort(400, message=str(e))
        finally:
            if 'db_session' in locals():
                db_session.close()
