import pytest
from src.services.token_service import TokenService

def test_create_token_payload():
    token = TokenService.create_token("u1", "STUDENT")
    decoded = TokenService.decode_token(token)
    
    assert decoded["sub"] == "u1"
    assert decoded["role"] == "STUDENT"
    assert "exp" in decoded

def test_decode_invalid_token():
    with pytest.raises(ValueError, match="Invalid token"):
        TokenService.decode_token("invalid.token.here")
