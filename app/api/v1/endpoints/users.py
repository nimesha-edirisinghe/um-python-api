"""
User endpoints for registration and profile management.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.core.deps import get_db, get_current_user
from app.core.security import get_password_hash, is_weak_password
from app.models.user import User, UserCreate, UserUpdate, UserResponse

# Get logger for this module
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Register a new user account.

    Validates:
    - Email format and uniqueness (case-insensitive)
    - Password strength (min 8 chars, not in weak password list)
    - Full name length (max 100 chars)

    Returns:
    - 201: User created successfully (UserResponse without password_hash)
    - 400: Validation error (weak password, duplicate email, invalid email)
    - 422: Field validation error

    Security Events Logged:
    - INFO: Successful registration with user_id
    - WARNING: Failed registration with reason
    """
    # Normalize email to lowercase for case-insensitive uniqueness
    normalized_email = user_in.email.lower().strip()

    # Validate password strength (check weak passwords)
    if is_weak_password(user_in.password):
        logger.warning(
            f"Failed registration attempt: weak password for email={normalized_email}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is too common, please choose a stronger password"
        )

    # Check if email already exists (case-insensitive)
    result = await db.execute(
        select(User).where(User.email == normalized_email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        logger.warning(
            f"Failed registration attempt: duplicate email={normalized_email}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password
    password_hash = get_password_hash(user_in.password)

    # Create user object
    user = User(
        email=normalized_email,
        full_name=user_in.full_name.strip(),
        password_hash=password_hash
    )

    # Save to database
    db.add(user)
    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError as e:
        await db.rollback()
        logger.error(
            f"Database integrity error during registration for email={normalized_email}: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Log successful registration
    logger.info(
        f"User registered successfully: user_id={user.id}, email={user.email}"
    )

    return user


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current authenticated user's profile.

    Requires:
    - Valid JWT token in Authorization header

    Returns:
    - 200: User profile (UserResponse without password_hash)
    - 401: Not authenticated or invalid/expired token

    Note: password_hash is never included in response due to response_model
    """
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_current_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Update current authenticated user's profile.

    Updatable fields:
    - full_name (max 100 chars, non-empty)

    Requires:
    - Valid JWT token in Authorization header

    Returns:
    - 200: Updated user profile (UserResponse without password_hash)
    - 400: Validation error (invalid full_name)
    - 401: Not authenticated or invalid/expired token
    - 422: Field validation error

    Security Events Logged:
    - INFO: Profile update with user_id and updated fields
    """
    # Validate that at least one field is being updated
    if user_update.full_name is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )

    # Validate full_name is not empty
    if user_update.full_name is not None and not user_update.full_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Full name cannot be empty"
        )

    # Update fields
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "full_name" and value:
            setattr(current_user, field, value.strip())

    # Update timestamp
    from datetime import datetime
    current_user.updated_at = datetime.utcnow()

    # Save to database
    db.add(current_user)
    await db.commit()
    await db.refresh(current_user)

    # Log profile update
    logger.info(
        f"Profile updated: user_id={current_user.id}, updated_fields={list(update_data.keys())}"
    )

    return current_user


@router.post("/open", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Unprotected health check endpoint for monitoring.

    No authentication required.

    Returns:
    - 200: API is available

    Performance target: <100ms response time
    """
    return {
        "status": "ok",
        "message": "API is available"
    }
