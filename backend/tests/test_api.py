"""Basic API tests."""

import pytest
from fastapi.testclient import TestClient

from sprite.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


def test_create_generation_request(client):
    """Test creating a generation request."""
    request_data = {
        "prompt": "A test sprite",
        "sprite_count": 2,
        "sprite_size": {"width": 32, "height": 32},
        "style": "pixel-art",
        "background_color": "white",
        "transparent_background": True,
        "output_formats": ["json"],
    }

    response = client.post("/v1/generate", json=request_data)
    assert response.status_code == 202
    data = response.json()
    assert "request_id" in data
    assert data["status"] == "processing"


def test_invalid_request(client):
    """Test invalid request validation."""
    invalid_data = {
        "prompt": "",  # Empty prompt should fail
        "sprite_count": 2,
        "sprite_size": {"width": 32, "height": 32},
        "style": "pixel-art",
        "background_color": "white",
        "transparent_background": True,
        "output_formats": ["json"],
    }

    response = client.post("/v1/generate", json=invalid_data)
    assert response.status_code == 422


def test_nonexistent_request(client):
    """Test getting status for non-existent request."""
    response = client.get("/v1/requests/nonexistent-id")
    assert response.status_code == 404
