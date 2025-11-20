"""
User SQLModel models following the dual-purpose pattern.

Models:
- UserBase: Shared fields between models
- UserCreate: Input model for user registration
- UserUpdate: Input model for profile updates
- User: Database table model
- UserResponse: Output model (excludes password_hash)
"""
from datetime import datetime
from uuid import UUID, uuid4
from sqlmodel import SQLModel, Field


class UserBase(SQLModel):
    """
    Base user model with shared fields.

    Used as foundation for other user models.
    """
    email: str = Field(
        max_length=255,
        index=True,
        description="User's email address (unique, case-insensitive)"
    )
    full_name: str = Field(
        max_length=100,
        description="User's full display name"
    )


class UserCreate(UserBase):
    """
    User creation model for registration.

    Includes password field (plaintext input, will be hashed before storage).
    """
    password: str = Field(
        min_length=8,
        description="User's password (min 8 characters, validated for strength)"
    )


class UserUpdate(SQLModel):
    """
    User update model for profile modifications.

    Only full_name is updatable by users in the MVP.
    """
    full_name: str | None = Field(
        default=None,
        max_length=100,
        min_length=1,
        description="Updated full name (optional)"
    )


class User(UserBase, table=True):
    """
    User database table model.

    Table name: users
    Primary key: id (UUID)
    Unique constraints: email
    """
    __tablename__ = "users"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        description="Unique user identifier"
    )
    password_hash: str = Field(
        description="Bcrypt hashed password (never exposed in API responses)"
    )
    is_active: bool = Field(
        default=True,
        description="Whether user account is active"
    )
    is_superuser: bool = Field(
        default=False,
        description="Whether user has superuser privileges"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when user was created (UTC)"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of last update (UTC)"
    )


class UserResponse(UserBase):
    """
    User response model for API outputs.

    Excludes password_hash and other sensitive fields.
    Used with response_model to ensure password_hash is never exposed.
    """
    id: UUID
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "email": "user@example.com",
                    "full_name": "John Doe",
                    "is_active": True,
                    "is_superuser": False,
                    "created_at": "2025-11-19T10:30:00Z",
                    "updated_at": "2025-11-19T10:30:00Z"
                }
            ]
        }
    }
