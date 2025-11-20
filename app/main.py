"""
FastAPI application entry point.
"""
import logging
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Get logger for this module
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="User Management API",
    description="User Management API with OAuth2 authentication, user registration, and profile management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.

    Logs application startup and configuration.
    """
    logger.info("Starting User Management API")
    logger.info(f"Log level: {settings.LOG_LEVEL}")
    logger.info(f"Database pool size: {settings.DATABASE_POOL_SIZE}")
    logger.info(f"JWT token expiration: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} minutes")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown event handler.

    Logs application shutdown.
    """
    logger.info("Shutting down User Management API")


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint.

    Returns:
        dict: Welcome message
    """
    return {
        "message": "User Management API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# Include API v1 router
from app.api.v1.router import api_router
app.include_router(api_router)
