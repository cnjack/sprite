"""Asset service for managing projects and sprite sheet assets."""

import asyncio
import logging
from pathlib import Path

from sprite.core.config import settings
from sprite.models.asset import (
    Asset,
    AssetCreate,
    AssetStatus,
    AssetSummary,
    Project,
    ProjectCreate,
    ProjectSummary,
    ProjectUpdate,
)
from sprite.models.quality import QualityCheckOptions
from sprite.models.requests import GenerationRequest, SpriteSize, Style
from sprite.services.asset_storage import AssetStorage
from sprite.services.generation_service import GenerationService

logger = logging.getLogger(__name__)


class AssetService:
    """Service for managing projects and assets with generation integration."""

    def __init__(
        self,
        storage: AssetStorage | None = None,
        generation_service: GenerationService | None = None,
    ) -> None:
        """Initialize the asset service.

        Args:
            storage: Asset storage backend
            generation_service: Sprite generation service
        """
        self.storage = storage or AssetStorage()
        self.generation_service = generation_service or GenerationService()

        # Ensure storage directories exist
        Path(settings.storage_path).mkdir(parents=True, exist_ok=True)

    # Project operations
    def create_project(
        self,
        user_id: str,
        request: ProjectCreate,
    ) -> Project:
        """Create a new project.

        Args:
            user_id: User UUID
            request: Project creation request

        Returns:
            Created project
        """
        return self.storage.create_project(
            user_id=user_id,
            name=request.name,
            description=request.description,
        )

    def get_project(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> Project | None:
        """Get a project by ID.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            Project if found, None otherwise
        """
        return self.storage.get_project(project_id, user_id)

    def update_project(
        self,
        project_id: str,
        request: ProjectUpdate,
        user_id: str | None = None,
    ) -> Project | None:
        """Update a project.

        Args:
            project_id: Project UUID
            request: Update request
            user_id: Optional user ID for authorization

        Returns:
            Updated project if found, None otherwise
        """
        return self.storage.update_project(
            project_id=project_id,
            name=request.name,
            description=request.description,
            user_id=user_id,
        )

    def delete_project(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> bool:
        """Delete a project and all its assets.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            True if deleted, False if not found
        """
        return self.storage.delete_project(project_id, user_id)

    def list_projects(
        self,
        user_id: str,
    ) -> list[ProjectSummary]:
        """List all projects for a user.

        Args:
            user_id: User UUID

        Returns:
            List of project summaries
        """
        return self.storage.list_projects(user_id=user_id)

    # Asset operations
    async def create_asset(
        self,
        user_id: str,
        project_id: str,
        request: AssetCreate,
    ) -> Asset:
        """Create a new asset and start generation.

        Args:
            user_id: User UUID
            project_id: Parent project ID
            request: Asset creation request

        Returns:
            Created asset (in processing state)
        """
        # Verify project exists and belongs to user
        project = self.storage.get_project(project_id, user_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")

        # Create asset record
        asset = self.storage.create_asset(
            user_id=user_id,
            project_id=project_id,
            name=request.name,
            prompt=request.prompt,
        )

        # Start async generation
        asyncio.create_task(
            self._generate_asset(asset.id, request)
        )

        logger.info(f"Created asset {asset.id} in project {project_id}")
        return asset

    def get_asset(
        self,
        asset_id: str,
        user_id: str | None = None,
    ) -> Asset | None:
        """Get an asset by ID.

        Args:
            asset_id: Asset UUID
            user_id: Optional user ID for authorization

        Returns:
            Asset if found, None otherwise
        """
        return self.storage.get_asset(asset_id, user_id)

    def delete_asset(
        self,
        asset_id: str,
        user_id: str | None = None,
    ) -> bool:
        """Delete an asset.

        Args:
            asset_id: Asset UUID
            user_id: Optional user ID for authorization

        Returns:
            True if deleted, False if not found
        """
        return self.storage.delete_asset(asset_id, user_id)

    def list_assets(
        self,
        user_id: str | None = None,
        project_id: str | None = None,
    ) -> list[AssetSummary]:
        """List assets, optionally filtered by user and project.

        Args:
            user_id: Optional user filter
            project_id: Optional project filter

        Returns:
            List of asset summaries
        """
        return self.storage.list_assets(user_id=user_id, project_id=project_id)

    def get_project_assets(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> list[Asset]:
        """Get all full assets for a project.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            List of assets
        """
        return self.storage.get_full_assets(project_id, user_id)

    async def _generate_asset(self, asset_id: str, request: AssetCreate) -> None:
        """Generate sprite sheet for an asset.

        Args:
            asset_id: Asset UUID
            request: Asset creation request with generation parameters
        """
        try:
            asset = self.storage.get_asset(asset_id)
            if not asset:
                logger.error(f"Asset {asset_id} not found for generation")
                return

            # Convert AssetCreate to GenerationRequest
            gen_request = GenerationRequest(
                prompt=request.prompt,
                sprite_count=request.sprite_count,
                sprite_size=SpriteSize(
                    width=request.sprite_width,
                    height=request.sprite_height,
                ),
                style=Style(request.style),
                background_color=request.background_color,
                quality_check=QualityCheckOptions(enabled=False),
                use_seed=request.use_seed,
                seed=request.seed,
                use_image_to_image=request.use_image_to_image,
                image_to_image_strength=request.image_to_image_strength,
            )

            # Use asset_id as request_id for consistent file naming
            result = await self.generation_service.process_generation(
                asset_id, gen_request
            )

            # Update asset with results
            asset.status = AssetStatus.COMPLETED
            asset.sprite_sheet_url = f"/v1/assets/{asset_id}/download"
            asset.metadata = result.metadata
            asset.quality_metrics = result.quality_metrics

            self.storage.update_asset(asset)
            logger.info(f"Asset {asset_id} generation completed")

        except Exception as e:
            logger.error(f"Asset {asset_id} generation failed: {e}")

            # Update asset with error
            asset = self.storage.get_asset(asset_id)
            if asset:
                asset.status = AssetStatus.FAILED
                # Extract meaningful error message
                error_msg = str(e)
                # Handle KeyError case (e.g., "3613f597-f641-4ea0-8c83-1aae63ce73f7")
                if isinstance(e, KeyError):
                    error_msg = f"Internal error: missing generation request record for asset {asset_id}"
                asset.error = error_msg
                self.storage.update_asset(asset)

    async def get_asset_sprite_sheet(self, asset_id: str) -> bytes:
        """Get the sprite sheet image for an asset.

        Args:
            asset_id: Asset UUID

        Returns:
            Sprite sheet image bytes

        Raises:
            ValueError: If asset not found or not completed
        """
        asset = self.storage.get_asset(asset_id)
        if not asset:
            raise ValueError(f"Asset {asset_id} not found")

        if asset.status != AssetStatus.COMPLETED:
            raise ValueError(f"Asset {asset_id} is not completed (status: {asset.status})")

        # Use the generation service to get the sprite sheet
        return await self.generation_service.get_sprite_sheet(asset_id)


# Global service instance
asset_service = AssetService()
