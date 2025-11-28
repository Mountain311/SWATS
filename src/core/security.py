import re
import bcrypt
from typing import Optional

class PasswordService:
    # Regex: At least 8 chars, 1 letter, 1 number, 1 special char
    # Note: The SRS regex was ^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$
    # I will implement exactly that.
    PASSWORD_REGEX = re.compile(r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$')

    @classmethod
    def validate_password(cls, password: str) -> None:
        if not cls.PASSWORD_REGEX.match(password):
            raise ValueError(
                "Password does not meet complexity requirements: "
                "Must be 8+ chars, include a letter, a number, and a special character."
            )

    @classmethod
    def hash_password(cls, password: str) -> str:
        # Generate salt and hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @classmethod
    def verify_password(cls, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )
