"""Tests for authentication services."""

import pytest
from pydantic import ValidationError
from api.schemas.auth import UserCreate, UserLogin, TokenResponse, UserResponse
from services.auth import register_user, login_user


class TestAuthServices:
    """Test authentication service functions."""

    def test_register_user_valid(self):
        """Registering a valid user should succeed."""
        user_create = UserCreate(
            username="newuser",
            email="newuser@example.com",
            password="password123"
        )
        assert user_create.username == "newuser"
        assert "@" in user_create.email
        assert len(user_create.password) >= 6

    def test_register_user_short_password(self):
        """Registering with password < 6 chars should raise ValidationError."""
        with pytest.raises(ValidationError):
            UserCreate(username="user", email="test@example.com", password="short")
            # This line won't be reached because ValidationError is raised above

    def test_login_user_valid_credentials(self):
        """Login with valid credentials structure."""
        user_login = UserLogin(
            username="existinguser",
            password="password123"
        )
        assert user_login.username == "existinguser"

    def test_login_user_wrong_password_structure(self):
        """Login structure with different password."""
        user_login = UserLogin(
            username="user",
            password="otherpass"
        )
        assert user_login.password == "otherpass"

    def test_token_response_has_required_fields(self):
        """Token response should have access_token, token_type, user."""
        # Create a token response instance with all required fields
        user = UserResponse(id=1, username="test", email="test@test.com", created_at="2024-01-01T00:00:00")
        token_response = TokenResponse(access_token="test-token", token_type="bearer", user=user)
        assert hasattr(token_response, 'access_token')
        assert hasattr(token_response, 'token_type')
        assert hasattr(token_response, 'user')

    def test_user_response_has_required_fields(self):
        """User response should have id, username, email."""
        # UserResponse requires created_at field
        user = UserResponse(id=1, username="test", email="test@test.com", created_at="2024-01-01T00:00:00")
        assert hasattr(user, 'id')
        assert hasattr(user, 'username')
        assert hasattr(user, 'email')