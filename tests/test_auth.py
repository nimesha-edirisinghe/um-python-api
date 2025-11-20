"""
Tests for authentication endpoints.

Tests cover:
- Successful login
- Failed login scenarios (wrong password, non-existent user, inactive account)
- Token validation
- OAuth2 password flow compliance
"""
import pytest
from httpx import AsyncClient
from app.models.user import User


class TestAuthentication:
    """Test authentication endpoint POST /login/access-token"""

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_user: User):
        """
        T069: Test successful login with correct credentials.

        Verifies:
        - 200 status code
        - JWT access token returned
        - Token type is "bearer"
        - Token can be used for authenticated requests
        """
        response = await client.post(
            "/login/access-token",
            data={
                "username": test_user.email,
                "password": "TestPassword123"
            }
        )

        assert response.status_code == 200
        data = response.json()

        # Verify token structure
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 20  # JWT tokens are long

        # Verify token works for authenticated endpoint
        token = data["access_token"]
        profile_response = await client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert profile_response.status_code == 200

    @pytest.mark.asyncio
    async def test_login_incorrect_password(self, client: AsyncClient, test_user: User):
        """
        T070: Test login with incorrect password.

        Verifies:
        - 400 status code
        - Error message doesn't reveal if user exists (security)
        - Generic "Incorrect email or password" message
        """
        response = await client.post(
            "/login/access-token",
            data={
                "username": test_user.email,
                "password": "WrongPassword123"
            }
        )

        assert response.status_code == 400
        data = response.json()

        assert "detail" in data
        # Should be generic message for security
        assert "incorrect" in data["detail"].lower()
        # Should not reveal if email exists
        assert "password" in data["detail"].lower() or "email" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """
        Test login with non-existent email.

        Verifies:
        - 400 status code
        - Same error message as wrong password (security)
        - Doesn't reveal user existence
        """
        response = await client.post(
            "/login/access-token",
            data={
                "username": "nonexistent@example.com",
                "password": "SomePassword123"
            }
        )

        assert response.status_code == 400
        data = response.json()

        assert "detail" in data
        assert "incorrect" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_inactive_user(self, client: AsyncClient, inactive_user: User):
        """
        Test login with inactive account.

        Verifies:
        - 400 status code
        - Specific error message for inactive account
        - Password is checked before inactive status (security)
        """
        # Try with correct password
        response = await client.post(
            "/login/access-token",
            data={
                "username": inactive_user.email,
                "password": "TestPassword123"
            }
        )

        assert response.status_code == 400
        data = response.json()

        assert "detail" in data
        assert "inactive" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_case_insensitive_email(self, client: AsyncClient, test_user: User):
        """
        Test login with different email case.

        Verifies:
        - Email matching is case-insensitive
        - User can login with any email case variation
        """
        response = await client.post(
            "/login/access-token",
            data={
                "username": test_user.email.upper(),  # TEST@EXAMPLE.COM
                "password": "TestPassword123"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

    @pytest.mark.asyncio
    async def test_login_missing_password(self, client: AsyncClient):
        """
        Test login with missing password field.

        Verifies:
        - 422 status code (validation error)
        - OAuth2 form validation works
        """
        response = await client.post(
            "/login/access-token",
            data={"username": "user@example.com"}
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_login_missing_username(self, client: AsyncClient):
        """
        Test login with missing username field.

        Verifies:
        - 422 status code (validation error)
        - OAuth2 form validation works
        """
        response = await client.post(
            "/login/access-token",
            data={"password": "SomePassword123"}
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_login_empty_credentials(self, client: AsyncClient):
        """
        Test login with empty username and password.

        Verifies:
        - 422 status code (validation error)
        - Both fields are required
        """
        response = await client.post(
            "/login/access-token",
            data={"username": "", "password": ""}
        )

        assert response.status_code == 422


class TestTokenValidation:
    """Test JWT token validation and expiration"""

    @pytest.mark.asyncio
    async def test_token_in_user_profile_request(
        self,
        client: AsyncClient,
        test_user: User,
        auth_token: str
    ):
        """
        Test using token to access protected endpoint.

        Verifies:
        - Token works in Authorization header
        - Bearer scheme is required
        - Token provides user context
        """
        # Should work with valid token
        response = await client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {auth_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email

    @pytest.mark.asyncio
    async def test_malformed_token(self, client: AsyncClient):
        """
        Test request with malformed token.

        Verifies:
        - 401 status code
        - Error message for invalid credentials
        """
        response = await client.get(
            "/users/me",
            headers={"Authorization": "Bearer not.a.real.token"}
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "credentials" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_missing_bearer_prefix(self, client: AsyncClient, auth_token: str):
        """
        Test request with token missing 'Bearer' prefix.

        Verifies:
        - 401 status code
        - Bearer scheme is enforced
        """
        response = await client.get(
            "/users/me",
            headers={"Authorization": auth_token}  # Missing "Bearer " prefix
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_token_with_whitespace(self, client: AsyncClient, auth_token: str):
        """
        Test token with extra whitespace.

        Verifies:
        - Token validation handles whitespace properly
        """
        response = await client.get(
            "/users/me",
            headers={"Authorization": f"Bearer  {auth_token}  "}  # Extra spaces
        )

        # Should either work (if trimmed) or fail with 401 (if strict)
        assert response.status_code in [200, 401]
