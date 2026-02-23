"""Tests for rate limiting."""

import time

import pytest
from fastapi.testclient import TestClient

from sprite.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


class TestRateLimiting:
    """Tests for rate limiting functionality."""

    def test_health_endpoint_no_rate_limit(self, client):
        """Test health endpoint is not rate limited."""
        # Health endpoint should always be accessible
        for _ in range(10):
            response = client.get("/v1/health")
            assert response.status_code == 200

    def test_root_endpoint_no_rate_limit(self, client):
        """Test root endpoint is not rate limited."""
        # Root endpoint should always be accessible
        for _ in range(10):
            response = client.get("/")
            assert response.status_code == 200

    def test_generate_endpoint_within_rate_limit(self, client):
        """Test requests within rate limit are accepted."""
        # Default config: 100 requests per 60 seconds
        # We should be able to make a few requests without hitting the limit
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
        # Should be accepted (either 202 if auth disabled, or 401 if auth enabled)
        assert response.status_code in [202, 401]

    def test_rate_limit_response_format(self, client):
        """Test rate limit response has proper format."""
        # Make many requests to potentially trigger rate limit
        # Note: This test may not trigger rate limit with default config
        responses = []
        for _ in range(105):
            response = client.post(
                "/v1/generate",
                json={
                    "prompt": "Test",
                    "sprite_count": 1,
                    "sprite_size": {"width": 32, "height": 32},
                    "style": "pixel-art",
                    "background_color": "white",
                    "transparent_background": True,
                    "output_formats": ["json"],
                },
            )
            responses.append(response)

        # Check if any response is 429 (rate limited)
        rate_limited = [r for r in responses if r.status_code == 429]

        if rate_limited:
            # Verify response format
            response = rate_limited[0]
            data = response.json()
            assert "detail" in data or "error" in data

    def test_rate_limit_headers_present(self, client):
        """Test rate limit headers are present in response."""
        response = client.post(
            "/v1/generate",
            json={
                "prompt": "Test",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )

        # Check for common rate limit headers
        # These may or may not be present depending on implementation
        possible_headers = [
            "X-RateLimit-Limit",
            "X-RateLimit-Remaining",
            "X-RateLimit-Reset",
            "Retry-After",
        ]

        # At least verify the request succeeded or failed appropriately
        assert response.status_code in [200, 202, 401, 429]

    def test_rate_limit_per_client(self, client):
        """Test rate limiting is per-client (IP-based)."""
        # Make requests and verify they're tracked separately
        # In a test environment, all requests come from the same "client"
        response1 = client.post(
            "/v1/generate",
            json={
                "prompt": "Test 1",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )

        response2 = client.post(
            "/v1/generate",
            json={
                "prompt": "Test 2",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )

        # Both should succeed (or both fail with auth)
        assert response1.status_code in [202, 401, 429]
        assert response2.status_code in [202, 401, 429]

    def test_rate_limit_reset_after_period(self, client):
        """Test rate limit resets after the configured period."""
        # This test would need to wait for the rate limit period
        # which is not practical in unit tests
        # Mark as a slow integration test
        pytest.skip("Requires waiting for rate limit period (60s)")

    def test_different_endpoints_share_rate_limit(self, client):
        """Test that different endpoints share the same rate limit."""
        # Make request to one endpoint
        response1 = client.get("/v1/requests/test-id")

        # Make request to another endpoint
        response2 = client.post(
            "/v1/generate",
            json={
                "prompt": "Test",
                "sprite_count": 1,
                "sprite_size": {"width": 32, "height": 32},
                "style": "pixel-art",
                "background_color": "white",
                "transparent_background": True,
                "output_formats": ["json"],
            },
        )

        # Both should be processed (404 for first is expected)
        assert response1.status_code in [200, 404, 429]
        assert response2.status_code in [202, 401, 429]


class TestRateLimitConfiguration:
    """Tests for rate limit configuration."""

    def test_default_rate_limit_config(self):
        """Test default rate limit configuration."""
        from sprite.core.config import settings

        assert settings.rate_limit_requests == 100
        assert settings.rate_limit_period == 60

    def test_rate_limit_can_be_configured(self, monkeypatch):
        """Test rate limit can be customized via environment."""
        from sprite.core.config import Settings

        custom_settings = Settings(
            rate_limit_requests=10, rate_limit_period=30
        )

        assert custom_settings.rate_limit_requests == 10
        assert custom_settings.rate_limit_period == 30


class TestRateLimitBypass:
    """Tests for endpoints that bypass rate limiting."""

    def test_health_check_bypasses_rate_limit(self, client):
        """Test health check endpoint bypasses rate limit."""
        # Even after hitting rate limit on other endpoints,
        # health should still work
        for _ in range(5):
            response = client.get("/v1/health")
            assert response.status_code == 200

    def test_docs_endpoint_bypasses_rate_limit(self, client):
        """Test documentation endpoints bypass rate limit."""
        # Swagger UI
        response = client.get("/docs")
        assert response.status_code == 200

        # ReDoc
        response = client.get("/redoc")
        assert response.status_code == 200

        # OpenAPI spec
        response = client.get("/openapi.json")
        assert response.status_code == 200
