"""Tests for API authentication routes."""

import pytest
from fastapi.testclient import TestClient
from api.routes.auth import router


class TestAPIRoutes:
    """Test FastAPI authentication routes."""

    def test_auth_router_has_routes(self):
        """Auth router should have registered routes."""
        routes = [route.path for route in router.routes]
        assert "/auth/register" in routes or any("/register" in r for r in routes)
        assert "/auth/login" in routes or any("/login" in r for r in routes)

    def test_auth_router_tags(self):
        """Auth router should have correct tags."""
        assert "authentication" in router.tags

    def test_auth_router_prefix(self):
        """Auth router should have /auth prefix."""
        assert router.prefix == "/auth"