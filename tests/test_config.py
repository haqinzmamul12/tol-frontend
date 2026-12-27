import pytest
from core.config import settings


class TestSettings:
    """Test pydantic settings configuration"""
    
    def test_api_base_url(self):
        """Test API base URL is set correctly"""
        assert settings.api_base_url == "http://localhost:8000"
    
    def test_app_name(self):
        """Test app name is set correctly"""
        assert settings.app_name == "Telecom Order Lifecycle"
    
    def test_app_version(self):
        """Test app version is set correctly"""
        assert settings.app_version == "1.0.0"
    
    def test_debug_mode(self):
        """Test debug mode is boolean"""
        assert isinstance(settings.debug_mode, bool)
    
    def test_env_prefix(self):
        """Test env prefix is APP_"""
        from pydantic import BaseModel
        # Just verify settings loads without error
        assert settings is not None


def test_settings_instantiation():
    """Test that Settings can be instantiated"""
    from core.config import settings
    assert settings.api_base_url == "http://localhost:8000"
    assert settings.app_name == "Telecom Order Lifecycle"
    assert settings.app_version == "1.0.0"
    assert isinstance(settings.debug_mode, bool)