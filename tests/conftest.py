"""
Test configuration and fixtures.

Provides test database, HTTP client, and user fixtures for testing.
"""
from typing import AsyncGenerator
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.main import app
from app.core.deps import get_db
from app.core.security import get_password_hash
from app.models.user import User


# Test database URL (SQLite in-memory for isolation)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


# Create async engine for testing
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True,
)

# Create async session factory for testing
TestSessionLocal = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Create a fresh database for each test.

    Tables are created before the test and dropped after.
    Provides complete isolation between tests.
    """
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Create session
    async with TestSessionLocal() as session:
        yield session

    # Drop tables
    async with test_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async HTTP client for testing endpoints.

    Overrides the get_db dependency to use the test database.
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def test_user(db_session: AsyncSession) -> User:
    """
    Create a test user in the database.

    Returns:
        User: Test user with email "test@example.com" and password "TestPassword123"
    """
    user = User(
        email="test@example.com",
        full_name="Test User",
        password_hash=get_password_hash("TestPassword123"),
        is_active=True,
        is_superuser=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def inactive_user(db_session: AsyncSession) -> User:
    """
    Create an inactive test user in the database.

    Returns:
        User: Inactive test user for testing inactive account scenarios
    """
    user = User(
        email="inactive@example.com",
        full_name="Inactive User",
        password_hash=get_password_hash("TestPassword123"),
        is_active=False,
        is_superuser=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def auth_token(client: AsyncClient, test_user: User) -> str:
    """
    Get an authentication token for the test user.

    Returns:
        str: JWT access token for test_user
    """
    response = await client.post(
        "/login/access-token",
        data={
            "username": test_user.email,
            "password": "TestPassword123"
        }
    )
    assert response.status_code == 200
    token_data = response.json()
    return token_data["access_token"]


@pytest.fixture(scope="function")
def auth_headers(auth_token: str) -> dict:
    """
    Create authorization headers with the auth token.

    Returns:
        dict: Headers dict with Authorization: Bearer <token>
    """
    return {"Authorization": f"Bearer {auth_token}"}
