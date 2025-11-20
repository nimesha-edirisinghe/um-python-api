"""
Security functions for password hashing and JWT token management.
"""
from datetime import datetime, timedelta
from typing import Any
from passlib.context import CryptContext
from jose import jwt

from app.core.config import settings


# Password hashing context with bcrypt (12 rounds)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


# List of common weak passwords (top 100 most common)
# In production, consider loading from a file or database
WEAK_PASSWORDS = {
    "password", "123456", "12345678", "qwerty", "abc123", "monkey", "1234567",
    "letmein", "trustno1", "dragon", "baseball", "111111", "iloveyou", "master",
    "sunshine", "ashley", "bailey", "passw0rd", "shadow", "123123", "654321",
    "superman", "qazwsx", "michael", "football", "password1", "12345", "welcome",
    "jesus", "ninja", "mustang", "password123", "123456789", "adobe123", "admin",
    "1234567890", "photoshop", "1234", "12345678910", "password12", "pass",
    "passwd", "root", "toor", "changeme", "test", "guest", "user", "temp",
    "default", "secret", "qwerty123", "password!", "password1234", "passw0rd!",
    "abcd1234", "123qwe", "qwe123", "abc123456", "welcome123", "login",
    "admin123", "administrator", "test123", "demo", "12341234", "password@123",
    "P@ssw0rd", "P@ssword", "Password1", "Password123", "Pa$$w0rd", "Pa$$word",
    "Pa55w0rd", "Password!", "qwertyuiop", "asdfghjkl", "zxcvbnm", "123123123",
    "password@", "pass@123", "pass123", "demo123", "test@123", "admin@123",
    "root123", "toor123", "user123", "temp123", "default123", "guest123",
    "welcome@123", "login123", "hello123", "world123", "master123", "sunshine123"
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Bcrypt hashed password from database

    Returns:
        bool: True if password matches, False otherwise

    Example:
        >>> hashed = get_password_hash("mypassword")
        >>> verify_password("mypassword", hashed)
        True
        >>> verify_password("wrongpassword", hashed)
        False
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt with 12 rounds.

    Args:
        password: Plain text password to hash

    Returns:
        str: Bcrypt hashed password

    Example:
        >>> hashed = get_password_hash("mypassword")
        >>> hashed.startswith("$2b$")
        True
    """
    return pwd_context.hash(password)


def is_weak_password(password: str) -> bool:
    """
    Check if a password is in the list of common weak passwords.

    Args:
        password: Password to check

    Returns:
        bool: True if password is weak, False otherwise

    Example:
        >>> is_weak_password("password123")
        True
        >>> is_weak_password("MyStr0ngP@ssw0rd!")
        False
    """
    # Check against weak password list (case-insensitive)
    return password.lower() in WEAK_PASSWORDS


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Payload data to encode in token (typically {"sub": user_id})
        expires_delta: Optional custom expiration time. Defaults to ACCESS_TOKEN_EXPIRE_MINUTES

    Returns:
        str: Encoded JWT token

    Example:
        >>> token = create_access_token({"sub": "user-123"})
        >>> # Token valid for 1 hour (default)
    """
    to_encode = data.copy()

    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    # Encode JWT token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt
