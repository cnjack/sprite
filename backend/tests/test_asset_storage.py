"""Tests for asset storage service."""

import os
import tempfile
from pathlib import Path

import pytest

from sprite.models.asset import Asset, AssetStatus, AssetSummary, Project, ProjectSummary
from sprite.services.asset_storage import AssetStorage


@pytest.fixture
def temp_db_path() -> Path:
    """Create a temporary database path for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir) / "test_assets.db"


@pytest.fixture
def storage(temp_db_path: Path) -> AssetStorage:
    """Create an AssetStorage instance with a temporary database."""
    return AssetStorage(str(temp_db_path))


class TestProjectOperations:
    """Tests for project CRUD operations."""

    def test_create_project(self, storage: AssetStorage) -> None:
        """Test creating a project."""
        project = storage.create_project(name="Test Project", description="A test project")

        assert project.id is not None
        assert project.name == "Test Project"
        assert project.description == "A test project"
        assert project.created_at is not None
        assert project.updated_at is not None

    def test_create_project_without_description(self, storage: AssetStorage) -> None:
        """Test creating a project without description."""
        project = storage.create_project(name="Minimal Project")

        assert project.name == "Minimal Project"
        assert project.description is None

    def test_get_project(self, storage: AssetStorage) -> None:
        """Test retrieving a project by ID."""
        created = storage.create_project(name="Get Test", description="Test retrieval")
        retrieved = storage.get_project(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == created.name
        assert retrieved.description == created.description

    def test_get_nonexistent_project(self, storage: AssetStorage) -> None:
        """Test retrieving a project that doesn't exist."""
        result = storage.get_project("nonexistent-id")
        assert result is None

    def test_update_project_name(self, storage: AssetStorage) -> None:
        """Test updating project name."""
        project = storage.create_project(name="Original Name")
        updated = storage.update_project(project.id, name="New Name")

        assert updated is not None
        assert updated.name == "New Name"
        assert updated.description == project.description

    def test_update_project_description(self, storage: AssetStorage) -> None:
        """Test updating project description."""
        project = storage.create_project(name="Test", description="Old description")
        updated = storage.update_project(project.id, description="New description")

        assert updated is not None
        assert updated.description == "New description"

    def test_update_nonexistent_project(self, storage: AssetStorage) -> None:
        """Test updating a project that doesn't exist."""
        result = storage.update_project("nonexistent-id", name="New Name")
        assert result is None

    def test_delete_project(self, storage: AssetStorage) -> None:
        """Test deleting a project."""
        project = storage.create_project(name="To Delete")
        result = storage.delete_project(project.id)

        assert result is True
        assert storage.get_project(project.id) is None

    def test_delete_nonexistent_project(self, storage: AssetStorage) -> None:
        """Test deleting a project that doesn't exist."""
        result = storage.delete_project("nonexistent-id")
        assert result is False

    def test_delete_project_cascades_assets(self, storage: AssetStorage) -> None:
        """Test that deleting a project also deletes its assets."""
        project = storage.create_project(name="Project with Assets")
        asset = storage.create_asset(project.id, "Asset 1", "Prompt 1")

        storage.delete_project(project.id)

        assert storage.get_asset(asset.id) is None

    def test_list_projects_empty(self, storage: AssetStorage) -> None:
        """Test listing projects when none exist."""
        projects = storage.list_projects()
        assert projects == []

    def test_list_projects(self, storage: AssetStorage) -> None:
        """Test listing projects."""
        p1 = storage.create_project(name="Project 1")
        p2 = storage.create_project(name="Project 2")

        projects = storage.list_projects()

        assert len(projects) == 2
        # Should be sorted by created_at DESC
        assert projects[0].name == "Project 2"
        assert projects[1].name == "Project 1"

    def test_list_projects_with_asset_count(self, storage: AssetStorage) -> None:
        """Test listing projects includes correct asset counts."""
        p1 = storage.create_project(name="Project 1")
        p2 = storage.create_project(name="Project 2")

        storage.create_asset(p1.id, "Asset 1", "Prompt 1")
        storage.create_asset(p1.id, "Asset 2", "Prompt 2")
        storage.create_asset(p2.id, "Asset 3", "Prompt 3")

        projects = storage.list_projects()
        p1_summary = next(p for p in projects if p.id == p1.id)
        p2_summary = next(p for p in projects if p.id == p2.id)

        assert p1_summary.asset_count == 2
        assert p2_summary.asset_count == 1


class TestAssetOperations:
    """Tests for asset CRUD operations."""

    @pytest.fixture
    def project(self, storage: AssetStorage) -> Project:
        """Create a test project."""
        return storage.create_project(name="Test Project")

    def test_create_asset(self, storage: AssetStorage, project: Project) -> None:
        """Test creating an asset."""
        asset = storage.create_asset(
            project_id=project.id,
            name="Test Asset",
            prompt="A test sprite",
        )

        assert asset.id is not None
        assert asset.project_id == project.id
        assert asset.name == "Test Asset"
        assert asset.prompt == "A test sprite"
        assert asset.status == AssetStatus.PROCESSING
        assert asset.sprite_sheet_url is None

    def test_get_asset(self, storage: AssetStorage, project: Project) -> None:
        """Test retrieving an asset by ID."""
        created = storage.create_asset(project.id, "Get Test", "Prompt")
        retrieved = storage.get_asset(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == created.name

    def test_get_nonexistent_asset(self, storage: AssetStorage) -> None:
        """Test retrieving an asset that doesn't exist."""
        result = storage.get_asset("nonexistent-id")
        assert result is None

    def test_update_asset(self, storage: AssetStorage, project: Project) -> None:
        """Test updating an asset."""
        asset = storage.create_asset(project.id, "Original", "Original prompt")

        asset.status = AssetStatus.COMPLETED
        asset.sprite_sheet_url = "/v1/assets/123/download"
        updated = storage.update_asset(asset)

        assert updated.status == AssetStatus.COMPLETED
        assert updated.sprite_sheet_url == "/v1/assets/123/download"

        # Verify persistence
        retrieved = storage.get_asset(asset.id)
        assert retrieved is not None
        assert retrieved.status == AssetStatus.COMPLETED

    def test_update_asset_with_error(self, storage: AssetStorage, project: Project) -> None:
        """Test updating asset with error status."""
        asset = storage.create_asset(project.id, "Error Test", "Prompt")

        asset.status = AssetStatus.FAILED
        asset.error = "Generation failed"
        updated = storage.update_asset(asset)

        assert updated.status == AssetStatus.FAILED
        assert updated.error == "Generation failed"

    def test_delete_asset(self, storage: AssetStorage, project: Project) -> None:
        """Test deleting an asset."""
        asset = storage.create_asset(project.id, "To Delete", "Prompt")
        result = storage.delete_asset(asset.id)

        assert result is True
        assert storage.get_asset(asset.id) is None

    def test_delete_nonexistent_asset(self, storage: AssetStorage) -> None:
        """Test deleting an asset that doesn't exist."""
        result = storage.delete_asset("nonexistent-id")
        assert result is False

    def test_list_assets_empty(self, storage: AssetStorage) -> None:
        """Test listing assets when none exist."""
        assets = storage.list_assets()
        assert assets == []

    def test_list_assets_by_project(self, storage: AssetStorage) -> None:
        """Test listing assets filtered by project."""
        p1 = storage.create_project(name="Project 1")
        p2 = storage.create_project(name="Project 2")

        a1 = storage.create_asset(p1.id, "Asset 1", "Prompt 1")
        a2 = storage.create_asset(p1.id, "Asset 2", "Prompt 2")
        a3 = storage.create_asset(p2.id, "Asset 3", "Prompt 3")

        p1_assets = storage.list_assets(project_id=p1.id)
        p2_assets = storage.list_assets(project_id=p2.id)

        assert len(p1_assets) == 2
        assert len(p2_assets) == 1
        assert {a.id for a in p1_assets} == {a1.id, a2.id}
        assert p2_assets[0].id == a3.id

    def test_list_all_assets(self, storage: AssetStorage) -> None:
        """Test listing all assets."""
        p1 = storage.create_project(name="Project 1")
        p2 = storage.create_project(name="Project 2")

        storage.create_asset(p1.id, "Asset 1", "Prompt 1")
        storage.create_asset(p2.id, "Asset 2", "Prompt 2")

        all_assets = storage.list_assets()
        assert len(all_assets) == 2

    def test_get_full_assets(self, storage: AssetStorage, project: Project) -> None:
        """Test getting full asset objects for a project."""
        a1 = storage.create_asset(project.id, "Asset 1", "Prompt 1")
        a2 = storage.create_asset(project.id, "Asset 2", "Prompt 2")

        # Update one asset
        a1.status = AssetStatus.COMPLETED
        storage.update_asset(a1)

        full_assets = storage.get_full_assets(project.id)

        assert len(full_assets) == 2
        # Check that we get full Asset objects with all fields
        retrieved_a1 = next(a for a in full_assets if a.id == a1.id)
        assert retrieved_a1.status == AssetStatus.COMPLETED

    def test_asset_summary_prompt_truncation(self, storage: AssetStorage, project: Project) -> None:
        """Test that long prompts are truncated in summaries."""
        long_prompt = "x" * 150
        asset = storage.create_asset(project.id, "Long Prompt", long_prompt)

        summaries = storage.list_assets(project_id=project.id)
        assert len(summaries) == 1
        assert summaries[0].prompt_summary == "x" * 100 + "..."
        assert summaries[0].id == asset.id


class TestAssetStorageWithMetadata:
    """Tests for asset storage with complex metadata."""

    @pytest.fixture
    def project(self, storage: AssetStorage) -> Project:
        """Create a test project."""
        return storage.create_project(name="Metadata Test Project")

    def test_asset_with_metadata(self, storage: AssetStorage, project: Project) -> None:
        """Test storing and retrieving asset with metadata."""
        from sprite.models.requests import GeneratedCode, SpriteMetadata

        asset = storage.create_asset(project.id, "Metadata Test", "Prompt")

        # Add metadata
        asset.status = AssetStatus.COMPLETED
        asset.metadata = SpriteMetadata(
            format="RGBA8888",
            width=256,
            height=256,
            sprite_count=16,
        )
        asset.code = GeneratedCode(
            json_data={"frames": []},
            go="package main",
            cpp="#include <iostream>",
        )

        storage.update_asset(asset)

        # Retrieve and verify
        retrieved = storage.get_asset(asset.id)
        assert retrieved is not None
        assert retrieved.metadata is not None
        assert retrieved.metadata.width == 256
        assert retrieved.metadata.sprite_count == 16
        assert retrieved.code is not None
        assert retrieved.code.json_data == {"frames": []}

    def test_asset_with_quality_metrics(self, storage: AssetStorage, project: Project) -> None:
        """Test storing asset with quality metrics."""
        from sprite.models.quality import (
            AlphaQualityMetrics,
            ColorConsistencyMetrics,
            FrameConsistencyMetrics,
            QualityLevel,
            QualityMetrics,
        )

        asset = storage.create_asset(project.id, "Quality Test", "Prompt")

        asset.status = AssetStatus.COMPLETED
        asset.quality_metrics = QualityMetrics(
            overall_quality=QualityLevel.GOOD,
            passed=True,
            alpha_quality=AlphaQualityMetrics(
                consistency=0.95,
                edge_quality=0.95,
                halo_detected=False,
                passed=True,
            ),
            color_consistency=ColorConsistencyMetrics(
                histogram_similarity=0.9,
                brightness_std=0.1,
                passed=True,
            ),
            frame_consistency=FrameConsistencyMetrics(
                ssim_mean=0.95,
                ssim_min=0.9,
                psnr_mean=30.0,
                psnr_min=28.0,
                passed=True,
            ),
        )

        storage.update_asset(asset)

        retrieved = storage.get_asset(asset.id)
        assert retrieved is not None
        assert retrieved.quality_metrics is not None
        assert retrieved.quality_metrics.overall_quality == QualityLevel.GOOD
