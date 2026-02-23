"""End-to-end tests for full sprite generation workflow."""

import os
import shutil
import time

import pytest
from fastapi.testclient import TestClient

from sprite.main import app

# Skip e2e tests if API key is not configured
pytestmark = pytest.mark.skipif(
    not os.getenv("SPRITE_SILICONFLOW_API_KEY"),
    reason="SPRITE_SILICONFLOW_API_KEY not configured",
)


@pytest.fixture
def client() -> TestClient:
    """Create a test client."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def cleanup_test_data() -> None:
    """Clean up test data before and after tests."""
    # Setup - clean any existing test data
    test_dirs = ["./test_data", "./data/generated"]
    for dir_path in test_dirs:
        if os.path.exists(dir_path):
            shutil.rmtree(dir_path, ignore_errors=True)

    yield

    # Teardown - clean up after test
    for dir_path in test_dirs:
        if os.path.exists(dir_path):
            shutil.rmtree(dir_path, ignore_errors=True)


@pytest.mark.e2e
@pytest.mark.slow
class TestFullGenerationWorkflow:
    """End-to-end tests for complete sprite generation workflow."""

    def test_complete_generation_workflow(self, client: TestClient) -> None:
        """Test complete workflow from request to download."""
        # Step 1: Create generation request
        request_data = {
            "prompt": "A simple pixel art character",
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
        request_id = data["request_id"]
        assert data["status"] == "processing"

        # Step 2: Poll for completion (with timeout)
        max_wait = 120  # 2 minutes max
        start_time = time.time()
        final_status = None

        while time.time() - start_time < max_wait:
            response = client.get(f"/v1/requests/{request_id}")
            assert response.status_code == 200
            status_data = response.json()
            final_status = status_data["status"]

            if final_status in ["completed", "failed"]:
                break

            time.sleep(2)

        # Step 3: Verify completion
        assert final_status == "completed", (
            f"Generation failed or timed out: {status_data}"
        )

        # Step 4: Download sprite sheet
        response = client.get(f"/v1/requests/{request_id}/download")
        assert response.status_code == 200
        assert len(response.content) > 0

        # Verify it's a valid PNG
        assert response.content[:8] == b"\x89PNG\r\n\x1a\n"

    def test_generation_with_vl_analysis(self, client: TestClient) -> None:
        """Test generation workflow with VL model analysis."""
        # Create a generation request
        request_data = {
            "prompt": "A colorful game character sprite",
            "sprite_count": 4,
            "sprite_size": {"width": 64, "height": 64},
            "style": "cartoon",
            "background_color": "transparent",
            "transparent_background": True,
            "output_formats": ["json"],
        }

        response = client.post("/v1/generate", json=request_data)
        assert response.status_code == 202
        data = response.json()
        request_id = data["request_id"]

        # Wait for completion
        max_wait = 120
        start_time = time.time()

        while time.time() - start_time < max_wait:
            response = client.get(f"/v1/requests/{request_id}")
            status_data = response.json()
            if status_data["status"] in ["completed", "failed"]:
                break
            time.sleep(2)

        assert status_data["status"] == "completed"

        # Verify result contains expected fields
        result = status_data.get("result", {})
        assert "sprite_sheet_url" in result
        assert "metadata" in result

        metadata = result["metadata"]
        assert "sprite_count" in metadata
        assert metadata["sprite_count"] == 4


@pytest.mark.e2e
class TestAPIHealthE2E:
    """End-to-end tests for API health endpoints."""

    def test_health_endpoint(self, client: TestClient) -> None:
        """Test health check endpoint returns healthy status."""
        response = client.get("/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_root_endpoint(self, client: TestClient) -> None:
        """Test root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
