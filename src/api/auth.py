from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import Schema, fields
from src.services.auth_service import AuthService
from src.repositories.user_repository import UserRepository
from src.core.security import PasswordService
from src.services.token_service import TokenService
from flask import current_app

blp = Blueprint("auth", "auth", url_prefix="/auth", description="Authentication operations")

class LoginSchema(Schema):
    username = fields.String(required=True)
    password = fields.String(required=True)
    role = fields.String(required=False) # Optional for initial login, required for context switch if multiple

class TokenSchema(Schema):
    access_token = fields.String()
    token_type = fields.String()
    status = fields.String()
    roles = fields.List(fields.String())

@blp.route("/login")
class Login(MethodView):
    @blp.arguments(LoginSchema)
    @blp.response(200, TokenSchema)
    def post(self, login_data):
        """Login user and return JWT token or Context Selection"""
        # Dependency injection (Manual for now, could use Flask-Injector or similar)
        # In a real app, we'd set this up in app factory
        db_session = current_app.db_session_factory()
        user_repo = UserRepository(db_session)
        password_service = PasswordService()
        token_service = TokenService()
        auth_service = AuthService(user_repo, token_service)
        
        try:
            result = auth_service.login(
                username=login_data["username"],
                password=login_data["password"],
                role=login_data.get("role")
            )
            
            if result["status"] == "SUCCESS":
                return {
                    "access_token": result["token"],
                    "token_type": "Bearer",
                    "status": "SUCCESS"
                }
            else:
                return {
                    "status": "SELECT_CONTEXT",
                    "roles": result["roles"]
                }
        except ValueError as e:
            abort(401, message=str(e))
        finally:
            db_session.close()
