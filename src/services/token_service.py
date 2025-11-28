import jwt
import datetime
from typing import Dict, Any

class TokenService:
    SECRET_KEY = "dev_secret"  # Should be loaded from config
    ALGORITHM = "HS256"
    EXPIRATION_MINUTES = 60

    @classmethod
    def create_token(cls, user_id: str, role: str) -> str:
        payload = {
            "sub": user_id,
            "role": role,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=cls.EXPIRATION_MINUTES)
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def decode_token(cls, token: str) -> Dict[str, Any]:
        try:
            return jwt.decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise ValueError("Token expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
