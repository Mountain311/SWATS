from functools import wraps
from flask import request, abort
from src.services.token_service import TokenService

def requires_role(*roles: str):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith("Bearer "):
                abort(401, description="Missing or invalid Authorization header")
            
            token = auth_header.split(" ")[1]
            try:
                payload = TokenService.decode_token(token)
            except ValueError:
                abort(401, description="Invalid or expired token")
            
            user_role = payload.get("role")
            if user_role not in roles:
                abort(403, description=f"Insufficient permissions. Required one of: {', '.join(roles)}")
            
            # Optionally attach user info to request
            # request.user_id = payload.get("sub")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
