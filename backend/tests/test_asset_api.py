"""Tests for asset API endpoints."""

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sprite.main import app
from sprite.models.asset import ProjectCreate
from sprite.services.asset_storage import AssetStorage


@pytest.fixture
def temp_db_path() -> Path:
    """Create a temporary database path for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir) / "test_api_assets.db"


@pytest.fixture
def mock_storage(temp_db_path: Path) -> AssetStorage:
    """Create a mock storage with temporary database."""
    return AssetStorage(str(temp_db_path))


@pytest.fixture
def client_with_service(mock_storage: AssetStorage) -> TestClient:
    """Create a test client with overridden dependency."""
    from sprite.api.routes.assets import get_asset_service
    from sprite.services.asset_service import AssetService

    service = AssetService(storage=mock_storage)

    app.dependency_overrides[get_asset_service] = lambda: service

    with TestClient(app) as client:
        yield client, service

    # Clean up
    app.dependency_overrides.clear()


class TestProjectEndpoints:
    """Tests for project API endpoints."""

    def test_create_project(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test creating a project via API."""
        client, _ = client_with_service
        response = client.post(
            "/v1/projects",
            json={"name": "Test Project", "description": "Test description"},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Project"
        assert data["description"] == "Test description"
        assert "id" in data
        assert "created_at" in data

    def test_create_project_minimal(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test creating a project with minimal data."""
        client, _ = client_with_service
        response = client.post("/v1/projects", json={"name": "Minimal"})

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Minimal"
        assert data["description"] is None

    def test_list_projects(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test listing projects."""
        client, service = client_with_service
        # Create some projects
        service.create_project(ProjectCreate(name="Project 1"))
        service.create_project(ProjectCreate(name="Project 2"))

        response = client.get("/v1/projects")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_project(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test getting a specific project."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))

        response = client.get(f"/v1/projects/{project.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == project.id
        assert data["name"] == "Test Project"

    def test_get_project_not_found(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test getting a non-existent project."""
        client, _ = client_with_service
        response = client.get("/v1/projects/nonexistent-id")

        assert response.status_code == 404

    def test_update_project(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test updating a project."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Original Name"))

        response = client.patch(
            f"/v1/projects/{project.id}",
            json={"name": "Updated Name", "description": "New description"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["description"] == "New description"

    def test_delete_project(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test deleting a project."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="To Delete"))

        response = client.delete(f"/v1/projects/{project.id}")

        assert response.status_code == 204

    def test_delete_project_not_found(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test deleting a non-existent project."""
        client, _ = client_with_service
        response = client.delete("/v1/projects/nonexistent-id")

        assert response.status_code == 404


class TestAssetEndpoints:
    """Tests for asset API endpoints."""

    def test_create_asset(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test creating an asset via API."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))

        response = client.post(
            f"/v1/projects/{project.id}/assets",
            json={
                "name": "Test Asset",
                "prompt": "A test sprite",
                "sprite_count": 4,
                "sprite_width": 32,
                "sprite_height": 32,
            },
        )

        assert response.status_code == 202
        data = response.json()
        assert data["name"] == "Test Asset"
        assert data["prompt"] == "A test sprite"
        assert data["status"] == "processing"

    def test_create_asset_project_not_found(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test creating an asset in non-existent project."""
        client, _ = client_with_service
        response = client.post(
            "/v1/projects/nonexistent-id/assets",
            json={
                "name": "Test Asset",
                "prompt": "A test sprite",
            },
        )

        assert response.status_code == 404

    def test_list_project_assets(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test listing assets in a project."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))
        service.storage.create_asset(project.id, "Asset 1", "Prompt 1")
        service.storage.create_asset(project.id, "Asset 2", "Prompt 2")

        response = client.get(f"/v1/projects/{project.id}/assets")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_list_all_assets(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test listing all assets."""
        client, service = client_with_service
        p1 = service.create_project(ProjectCreate(name="Project 1"))
        p2 = service.create_project(ProjectCreate(name="Project 2"))
        service.storage.create_asset(p1.id, "Asset 1", "Prompt 1")
        service.storage.create_asset(p2.id, "Asset 2", "Prompt 2")

        response = client.get("/v1/assets")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_asset(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test getting a specific asset."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))
        asset = service.storage.create_asset(project.id, "Test Asset", "Prompt")

        response = client.get(f"/v1/assets/{asset.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == asset.id
        assert data["name"] == "Test Asset"

    def test_get_asset_not_found(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test getting a non-existent asset."""
        client, _ = client_with_service
        response = client.get("/v1/assets/nonexistent-id")

        assert response.status_code == 404

    def test_delete_asset(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test deleting an asset."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))
        asset = service.storage.create_asset(project.id, "To Delete", "Prompt")

        response = client.delete(f"/v1/assets/{asset.id}")

        assert response.status_code == 204

    def test_download_asset_not_completed(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test downloading an asset that hasn't completed."""
        client, service = client_with_service
        project = service.create_project(ProjectCreate(name="Test Project"))
        asset = service.storage.create_asset(project.id, "Processing Asset", "Prompt")

        response = client.get(f"/v1/assets/{asset.id}/download")

        assert response.status_code == 404

    def test_download_asset_not_found(self, client_with_service: tuple[TestClient, "AssetService"]) -> None:
        """Test downloading a non-existent asset."""
        client, _ = client_with_service
        response = client.get("/v1/assets/nonexistent-id/download")

        assert response.status_code == 404
