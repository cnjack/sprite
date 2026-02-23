"""Integration tests for SiliconFlow API."""

import os

import pytest
from fastapi.testclient import TestClient

from sprite.main import app

# Skip these tests if API key is not configured
pytestmark = pytest.mark.skipif(
    not os.getenv("SPRITE_SILICONFLOW_API_KEY"),
    reason="SPRITE_SILICONFLOW_API_KEY not configured",
)


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_generate_sprites_with_real_api(client):
    """Test sprite generation with real SiliconFlow API."""
    request_data = {
        "prompt": "A simple pixel art character",
        "sprite_count": 2,
        "sprite_size": {"width": 128, "height": 128},
        "style": "pixel-art",
        "background_color": "white",
        "transparent_background": True,
        "output_formats": ["json"],
    }

    # Submit request
    response = client.post("/v1/generate", json=request_data)
    assert response.status_code == 202
    data = response.json()
    request_id = data["request_id"]
    assert data["status"] == "processing"

    # Check status (may still be processing)
    response = client.get(f"/v1/requests/{request_id}")
    assert response.status_code == 200
    status_data = response.json()
    assert status_data["request_id"] == request_id

    # Note: The actual generation happens in the background
    # In a real test, we would poll for completion
    # For now, we just verify the request was accepted


def test_health_check_with_api(client):
    """Test health check endpoint."""
    response = client.get("/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
