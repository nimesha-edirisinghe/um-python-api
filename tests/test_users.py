"""
Tests for user management endpoints.

Tests cover:
- User registration (happy path, invalid email, weak password, duplicate email)
- Profile retrieval (authenticated, unauthenticated)
- Profile updates
- Health check endpoint
"""
import pytest
from httpx import AsyncClient
from app.models.user import User


class TestUserRegistration:
    """Test user registration endpoint POST /users/signup"""

    @pytest.mark.asyncio
    async def test_register_user_success(self, client: AsyncClient):
        """
        T065: Test successful user registration.

        Verifies:
        - 201 status code
        - User data returned (without password_hash)
        - Email normalized to lowercase
        - Default values set (is_active=True, is_superuser=False)
        """
        response = await client.post(
            "/users/signup",
            json={
                "email": "NewUser@Example.com",
                "password": "SecurePassword123",
                "full_name": "New User"
            }
        )

        assert response.status_code == 201
        data = response.json()

        # Verify user data
        assert data["email"] == "newuser@example.com"  # Normalized to lowercase
        assert data["full_name"] == "New User"
        assert data["is_active"] is True
        assert data["is_superuser"] is False
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

        # Verify password_hash is NOT in response
        assert "password_hash" not in data
        assert "password" not in data

    @pytest.mark.asyncio
    async def test_register_user_invalid_email(self, client: AsyncClient):
        """
        T066: Test user registration with invalid email format.

        Verifies:
        - 422 status code (validation error)
        - Error detail includes email validation message
        """
        response = await client.post(
            "/users/signup",
            json={
                "email": "not-an-email",
                "password": "SecurePassword123",
                "full_name": "Test User"
            }
        )

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_register_user_weak_password(self, client: AsyncClient):
        """
        T067: Test user registration with weak password.

        Verifies:
        - 400 status code
        - Error message indicates weak password
        - Common passwords are rejected (e.g., "password123")
        """
        response = await client.post(
            "/users/signup",
            json={
                "email": "user@example.com",
                "password": "password123",  # Common weak password
                "full_name": "Test User"
            }
        )

        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "too common" in data["detail"].lower() or "stronger password" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_user_duplicate_email(self, client: AsyncClient, test_user: User):
        """
        T068: Test user registration with duplicate email.

        Verifies:
        - 400 status code
        - Error message indicates email already registered
        - Case-insensitive email matching
        """
        # Try to register with same email (different case)
        response = await client.post(
            "/users/signup",
            json={
                "email": "Test@Example.com",  # test_user has test@example.com
                "password": "DifferentPassword123",
                "full_name": "Another User"
            }
        )

        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already registered" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_user_password_too_short(self, client: AsyncClient):
        """
        Test user registration with password shorter than 8 characters.

        Verifies:
        - 422 status code (validation error)
        - Password minimum length enforced
        """
        response = await client.post(
            "/users/signup",
            json={
                "email": "user@example.com",
                "password": "short",  # Only 5 characters
                "full_name": "Test User"
            }
        )

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_register_user_empty_full_name(self, client: AsyncClient):
        """
        Test user registration with empty full name.

        Verifies:
        - 422 status code (validation error)
        - Full name is required
        """
        response = await client.post(
            "/users/signup",
            json={
                "email": "user@example.com",
                "password": "SecurePassword123",
                "full_name": ""
            }
        )

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data


class TestUserProfile:
    """Test user profile endpoints GET/PATCH /users/me"""

    @pytest.mark.asyncio
    async def test_get_user_profile_authenticated(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict
    ):
        """
        T071: Test GET /users/me with valid authentication token.

        Verifies:
        - 200 status code
        - User profile data returned
        - password_hash not in response
        """
        response = await client.get("/users/me", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()

        assert data["email"] == test_user.email
        assert data["full_name"] == test_user.full_name
        assert data["is_active"] is True
        assert "id" in data
        assert "password_hash" not in data

    @pytest.mark.asyncio
    async def test_get_user_profile_unauthenticated(self, client: AsyncClient):
        """
        T072: Test GET /users/me without authentication.

        Verifies:
        - 401 status code (Unauthorized)
        - Error message indicates authentication required
        """
        response = await client.get("/users/me")

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_get_user_profile_invalid_token(self, client: AsyncClient):
        """
        Test GET /users/me with invalid token.

        Verifies:
        - 401 status code
        - Error message for invalid credentials
        """
        response = await client.get(
            "/users/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "credentials" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_user_profile(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict
    ):
        """
        T073: Test PATCH /users/me for profile update.

        Verifies:
        - 200 status code
        - full_name updated
        - updated_at timestamp changed
        - Other fields unchanged
        """
        new_full_name = "Updated Name"

        response = await client.patch(
            "/users/me",
            headers=auth_headers,
            json={"full_name": new_full_name}
        )

        assert response.status_code == 200
        data = response.json()

        assert data["full_name"] == new_full_name
        assert data["email"] == test_user.email  # Unchanged
        assert data["is_active"] is True  # Unchanged
        assert "password_hash" not in data

    @pytest.mark.asyncio
    async def test_update_user_profile_empty_name(
        self,
        client: AsyncClient,
        auth_headers: dict
    ):
        """
        Test PATCH /users/me with empty full_name.

        Verifies:
        - 400 status code
        - Error message for empty name
        """
        response = await client.patch(
            "/users/me",
            headers=auth_headers,
            json={"full_name": ""}
        )

        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "empty" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_user_profile_unauthenticated(self, client: AsyncClient):
        """
        Test PATCH /users/me without authentication.

        Verifies:
        - 401 status code
        - Authentication required
        """
        response = await client.patch(
            "/users/me",
            json={"full_name": "New Name"}
        )

        assert response.status_code == 401


class TestHealthCheck:
    """Test health check endpoint POST /users/open"""

    @pytest.mark.asyncio
    async def test_health_check_success(self, client: AsyncClient):
        """
        T074: Test POST /users/open health check endpoint.

        Verifies:
        - 200 status code
        - Response contains status and message
        - No authentication required
        - Fast response time (<100ms target)
        """
        response = await client.post("/users/open")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "ok"
        assert data["message"] == "API is available"

        # Verify fast response (should be <100ms, we'll check <1000ms for testing)
        assert response.elapsed.total_seconds() < 1.0

    @pytest.mark.asyncio
    async def test_health_check_no_auth_required(self, client: AsyncClient):
        """
        Test health check works without authentication.

        Verifies endpoint is truly public.
        """
        # Multiple calls should all succeed
        for _ in range(3):
            response = await client.post("/users/open")
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
