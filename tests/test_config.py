"""
Tests for configuration management.
"""
from app.core.config import get_settings


def test_settings_loads_defaults():
    """Test that settings can be loaded with default values."""
    settings = get_settings()
    assert settings.environment in ["development", "production"]
    assert settings.api_version is not None
    assert isinstance(settings.allowed_origins_list, list)


def test_allowed_origins_parsing():
    """Test that ALLOWED_ORIGINS string is parsed into list."""
    import os
    os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000,http://localhost:5173"
    # Clear cache to force reload with new env var
    get_settings.cache_clear()
    settings = get_settings()
    assert len(settings.allowed_origins_list) == 2
    assert "http://localhost:3000" in settings.allowed_origins_list
    assert "http://localhost:5173" in settings.allowed_origins_list
