"""
Token schemas for authentication responses.
"""
from pydantic import BaseModel, Field


class Token(BaseModel):
    """
    OAuth2 token response schema.

    Returned by login endpoint after successful authentication.
    """
    access_token: str = Field(
        ...,
        description="JWT access token (valid for 1 hour)"
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer' for OAuth2)"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer"
                }
            ]
        }
    }


class TokenData(BaseModel):
    """
    Token payload data (internal use).

    Represents the decoded JWT token payload.
    """
    user_id: str | None = None
