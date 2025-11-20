"""
API v1 router aggregation.

Combines all v1 endpoint routers into a single router.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import users, auth

# Create API v1 router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    auth.router,
    prefix="/login",
    tags=["Authentication"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)
