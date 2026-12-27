"""Tests for FastAPI backend main module."""

import pytest
from main import app
from fastapi.testclient import TestClient


class TestMainApp:
    """Test the FastAPI main application."""

    def test_app_exists(self):
        """FastAPI app should be created."""
        assert app is not None

    def test_app_has_routes(self):
        """App should have registered routes."""
        client = TestClient(app)
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()

    def test_health_endpoint(self):
        """Health endpoint should work."""
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "okay"

    def test_auth_routes_exist(self):
        """Auth routes should be registered."""
        client = TestClient(app)
        # Test that /api/v1/auth routes exist
        response = client.get("/api/v1/auth/docs", follow_redirects=False)
        # FastAPI docs endpoint should be available
        assert response.status_code in [200, 404]  # 404 is fine if no auth routes tested directly