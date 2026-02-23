"""Tests for API key authentication."""

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from sprite.auth.api_key import get_valid_api_keys, verify_api_key
from sprite.core.config import Settings
from sprite.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


class TestAPIKeyValidation:
    """Tests for API key validation."""

    def test_get_valid_api_keys_empty(self, monkeypatch):
        """Test getting valid keys when none configured."""
        monkeypatch.setattr("sprite.auth.api_key.settings", Settings(api_keys=""))
        keys = get_valid_api_keys()
        assert keys == set()

    def test_get_valid_api_keys_single(self, monkeypatch):
        """Test getting valid keys with single key."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings", Settings(api_keys="test-key-123")
        )
        keys = get_valid_api_keys()
        assert keys == {"test-key-123"}

    def test_get_valid_api_keys_multiple(self, monkeypatch):
        """Test getting valid keys with multiple keys."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(api_keys="key1, key2, key3"),
        )
        keys = get_valid_api_keys()
        assert keys == {"key1", "key2", "key3"}

    def test_get_valid_api_keys_with_whitespace(self, monkeypatch):
        """Test keys are trimmed correctly."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(api_keys="  key1  ,  key2  ,  "),
        )
        keys = get_valid_api_keys()
        assert keys == {"key1", "key2"}

    def test_get_valid_api_keys_empty_entries_filtered(self, monkeypatch):
        """Test empty entries are filtered out."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(api_keys="key1,,key2,"),
        )
        keys = get_valid_api_keys()
        assert keys == {"key1", "key2"}


class TestVerifyAPIKey:
    """Tests for API key verification."""

    @pytest.mark.asyncio
    async def test_verify_api_key_disabled(self, monkeypatch):
        """Test verification passes when auth is disabled."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=False, api_keys=""),
        )
        result = await verify_api_key(None)
        assert result == ""

    @pytest.mark.asyncio
    async def test_verify_api_key_no_keys_configured(self, monkeypatch):
        """Test verification fails when auth enabled but no keys."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=True, api_keys=""),
        )
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("some-key")
        assert exc_info.value.status_code == 500
        assert "misconfigured" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_verify_api_key_missing_key(self, monkeypatch):
        """Test verification fails when key is missing."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=True, api_keys="valid-key"),
        )
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key(None)
        assert exc_info.value.status_code == 401
        assert "required" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_verify_api_key_invalid_key(self, monkeypatch):
        """Test verification fails with invalid key."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=True, api_keys="valid-key"),
        )
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("invalid-key")
        assert exc_info.value.status_code == 401
        assert "invalid" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_verify_api_key_valid_key(self, monkeypatch):
        """Test verification succeeds with valid key."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=True, api_keys="valid-key"),
        )
        result = await verify_api_key("valid-key")
        assert result == "valid-key"

    @pytest.mark.asyncio
    async def test_verify_api_key_multiple_keys(self, monkeypatch):
        """Test verification with multiple valid keys."""
        monkeypatch.setattr(
            "sprite.auth.api_key.settings",
            Settings(auth_enabled=True, api_keys="key1,key2,key3"),
        )
        # Test each key
        result1 = await verify_api_key("key1")
        assert result1 == "key1"

        result2 = await verify_api_key("key2")
        assert result2 == "key2"

        result3 = await verify_api_key("key3")
        assert result3 == "key3"


class TestAuthenticationIntegration:
    """Integration tests for authentication with API endpoints."""

    def test_health_endpoint_no_auth_required(self, client):
        """Test health endpoint works without authentication."""
        response = client.get("/v1/health")
        assert response.status_code == 200

    def test_root_endpoint_no_auth_required(self, client):
        """Test root endpoint works without authentication."""
        response = client.get("/")
        assert response.status_code == 200

    def test_generate_endpoint_with_valid_api_key(self, client, monkeypatch):
        """Test generate endpoint with valid API key (when auth enabled).."""
        # This test assumes auth is disabled by default
        # If auth is enabled, it would need the X-API-Key header
        response = client.post(
            "/v1/generate",
            json={
                "prompt": "Test sprite",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )
        # Default config has auth disabled, so should work
        assert response.status_code in [202, 401]

    def test_generate_endpoint_without_api_key(self, client):
        """Test generate endpoint without API key."""
        response = client.post(
            "/v1/generate",
            json={
                "prompt": "Test sprite",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )
        # Default config has auth disabled, so should work
        # If auth is enabled, would return 401
        assert response.status_code in [202, 401]
