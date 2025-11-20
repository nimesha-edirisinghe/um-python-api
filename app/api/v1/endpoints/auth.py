"""
Authentication endpoints for user login.
"""
import logging
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.deps import get_db
from app.core.security import verify_password, create_access_token
from app.core.config import settings
from app.models.user import User
from app.schemas.token import Token

# Get logger for this module
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


@router.post("/access-token", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    OAuth2 password flow login endpoint.

    Accepts OAuth2PasswordRequestForm with:
    - username: User's email address
    - password: User's password

    Returns:
    - 200: JWT access token (valid for 1 hour)
    - 400: Invalid credentials or inactive account

    Security Events Logged:
    - INFO: Successful login with user_id
    - WARNING: Failed login with attempted email and reason
    """
    # Normalize email to lowercase for case-insensitive authentication
    normalized_email = form_data.username.lower().strip()

    # Query user by email
    result = await db.execute(
        select(User).where(User.email == normalized_email)
    )
    user = result.scalar_one_or_none()

    # Check if user exists
    if not user:
        logger.warning(
            f"Failed login attempt: user not found for email={normalized_email}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )

    # Verify password
    if not verify_password(form_data.password, user.password_hash):
        logger.warning(
            f"Failed login attempt: incorrect password for email={normalized_email}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )

    # Check if user account is active
    if not user.is_active:
        logger.warning(
            f"Failed login attempt: inactive account for email={normalized_email}, user_id={user.id}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account"
        )

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )

    # Log successful login
    logger.info(
        f"User logged in successfully: user_id={user.id}, email={user.email}"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
