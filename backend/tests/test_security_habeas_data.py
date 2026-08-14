from datetime import timedelta
import pytest
from app.services.security_service import (
    hash_password, verify_password, create_access_token, decode_access_token
)

def test_password_hashing_and_verification():
    raw_password = "SecurePassword2026!"
    hashed = hash_password(raw_password)
    
    assert hashed != raw_password
    assert hashed.startswith("$2b$") or hashed.startswith("$2a$")
    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword123", hashed) is False

def test_jwt_token_generation_and_decoding():
    user_claims = {
        "sub": "user-uuid-12345",
        "email": "cliente@c2m.co",
        "role": "CUSTOMER"
    }
    
    token = create_access_token(user_claims, expires_delta=timedelta(minutes=15))
    assert isinstance(token, str)
    assert len(token) > 20
    
    decoded = decode_access_token(token)
    assert decoded["sub"] == "user-uuid-12345"
    assert decoded["email"] == "cliente@c2m.co"
    assert decoded["role"] == "CUSTOMER"
    assert "exp" in decoded

def test_jwt_token_expired_error():
    user_claims = {"sub": "expired-user"}
    expired_token = create_access_token(user_claims, expires_delta=timedelta(seconds=-10))
    
    with pytest.raises(ValueError, match="El token de acceso ha expirado"):
        decode_access_token(expired_token)

def test_jwt_token_invalid_error():
    fake_token = "invalid.token.structure"
    with pytest.raises(ValueError, match="Token de acceso inválido"):
        decode_access_token(fake_token)
