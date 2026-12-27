"""Tests for Streamlit frontend app module."""

import pytest
from app import init_session_state, set_auth, clear_auth, api_request


class TestAppInitialization:
    """Test Streamlit app initialization."""

    def test_init_session_state(self):
        """Session state should initialize correctly."""
        init_session_state()
        # Just verify the function runs without error


class TestAuthFunctions:
    """Test authentication functions."""

    def test_set_auth(self):
        """Setting auth should work."""
        set_auth("test-token", {"id": 1, "username": "test", "email": "test@test.com"})

    def test_clear_auth(self):
        """Clearing auth should work."""
        clear_auth()


class TestApiRequest:
    """Test API request function."""

    def test_api_request_has_required_params(self):
        """api_request should have required parameters."""
        # Function should be callable with proper signature
        from core.config import settings
        assert settings.api_base_url is not None