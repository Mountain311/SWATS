import pytest
from src.core.security import PasswordService
from werkzeug.exceptions import BadRequest

def test_password_validation_weak():
    with pytest.raises(ValueError, match="Password does not meet complexity requirements"):
        PasswordService.validate_password("weakpass")

def test_password_validation_strong():
    # Should not raise
    PasswordService.validate_password("StrongP@ss1")

def test_password_hashing():
    pwd = "StrongP@ss1"
    hashed = PasswordService.hash_password(pwd)
    assert hashed != pwd
    assert PasswordService.verify_password(pwd, hashed) is True
    assert PasswordService.verify_password("wrong", hashed) is False
