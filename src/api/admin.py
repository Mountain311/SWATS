from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.admin_service import AdminService
from src.repositories.user_repository import UserRepository
from src.core.security import PasswordService
from flask import current_app
from src.api.decorators import requires_role

blp = Blueprint("admin", "admin", url_prefix="/admin", description="Admin operations")

class UserCreateSchema(Schema):
    username = fields.String(required=True)
    password = fields.String(required=True)
    roles = fields.List(fields.String(), required=True)

@blp.route("/users")
class UserCreate(MethodView):
    @requires_role("OFFICER")
    @blp.arguments(UserCreateSchema)
    def post(self, user_data):
        """Create a new user"""
        db_session = current_app.db_session_factory()
        user_repo = UserRepository(db_session)
        password_service = PasswordService()
        service = AdminService(user_repo, password_service)
        
        try:
            service.create_user(
                username=user_data["username"],
                password=user_data["password"],
                roles=user_data["roles"]
            )
            return {"message": "User created successfully"}, 201
        except ValueError as e:
            abort(400, message=str(e))
        finally:
            db_session.close()

@blp.route("/users/import")
class UserImport(MethodView):
    @requires_role("OFFICER")
    def post(self):
        """Import users from CSV"""
        import csv
        import io
        from flask import request
        from src.models.student import Student

        if 'file' not in request.files:
            abort(400, message="No file part")
            
        file = request.files['file']
        if file.filename == '':
            abort(400, message="No selected file")

        try:
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.DictReader(stream)
            
            db_session = current_app.db_session_factory()
            user_repo = UserRepository(db_session)
            password_service = PasswordService()
            service = AdminService(user_repo, password_service)
            
            count = 0
            for row in csv_input:
                username = row["username"]
                user_type = row["type"].upper() # STUDENT, STAFF, etc.
                first_name = row.get("first_name")
                last_name = row.get("last_name")
                password = username[::-1] # Reverse username
                
                try:
                    # Create User
                    service.create_user(username, password, [user_type], first_name, last_name)
                    
                    # If Student, create Student record
                    if user_type == "STUDENT":
                        student = Student(student_id=username)
                        db_session.add(student)
                        
                    count += 1
                except ValueError:
                    continue # Skip duplicates
            
            db_session.commit()
            return {"message": f"Imported {count} users"}, 200
            
        except Exception as e:
            abort(400, message=str(e))
        finally:
            if 'db_session' in locals():
                db_session.close()
