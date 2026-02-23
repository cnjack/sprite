"""Asset and Project models for sprite sheet management."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from sprite.models.requests import SpriteMetadata
from sprite.models.quality import QualityMetrics


class AssetStatus(str, Enum):
    """Status values for assets."""

    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Project(BaseModel):
    """A project that contains multiple sprite sheet assets."""

    id: str = Field(description="Unique project identifier")
    name: str = Field(min_length=1, max_length=100, description="Project name")
    description: str | None = Field(default=None, max_length=500, description="Project description")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation time")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update time")


class ProjectCreate(BaseModel):
    """Request to create a new project."""

    name: str = Field(min_length=1, max_length=100, description="Project name")
    description: str | None = Field(default=None, max_length=500, description="Project description")


class ProjectUpdate(BaseModel):
    """Request to update a project."""

    name: str | None = Field(default=None, min_length=1, max_length=100, description="Project name")
    description: str | None = Field(default=None, max_length=500, description="Project description")


class Asset(BaseModel):
    """A sprite sheet asset belonging to a project."""

    id: str = Field(description="Unique asset identifier")
    project_id: str = Field(description="Parent project ID")
    name: str = Field(min_length=1, max_length=100, description="Asset name")
    prompt: str = Field(description="Original prompt used to generate this asset")
    status: AssetStatus = Field(default=AssetStatus.PROCESSING, description="Asset generation status")
    sprite_sheet_url: str | None = Field(default=None, description="URL to download sprite sheet")
    metadata: SpriteMetadata | None = Field(default=None, description="Sprite sheet metadata")
    quality_metrics: QualityMetrics | None = Field(default=None, description="Quality assessment metrics")
    error: str | None = Field(default=None, description="Error message if failed")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation time")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update time")


class AssetCreate(BaseModel):
    """Request to create a new asset (triggers generation)."""

    name: str = Field(min_length=1, max_length=100, description="Asset name")
    prompt: str = Field(min_length=1, max_length=1000, description="Description of sprites to generate")
    sprite_count: int = Field(ge=1, le=256, default=1, description="Number of sprites to generate")
    sprite_width: int = Field(ge=16, le=2048, default=64, description="Sprite width in pixels")
    sprite_height: int = Field(ge=16, le=2048, default=64, description="Sprite height in pixels")
    style: str = Field(default="pixel-art", description="Art style for sprites")
    background_color: str = Field(default="white", description="Background color (always white)")
    use_seed: bool = Field(default=True, description="Use fixed seed for consistent generation")
    seed: int | None = Field(default=None, ge=0, le=2**32 - 1, description="Optional seed for reproducibility")
    use_image_to_image: bool = Field(default=True, description="Use image-to-image for subsequent frames")
    image_to_image_strength: float | None = Field(
        default=None, ge=0.0, le=1.0,
        description="Strength of transformation for image-to-image"
    )


class AssetSummary(BaseModel):
    """Summary of an asset for listing."""

    id: str = Field(description="Unique asset identifier")
    project_id: str = Field(description="Parent project ID")
    name: str = Field(description="Asset name")
    status: AssetStatus = Field(description="Asset generation status")
    prompt_summary: str = Field(description="Truncated prompt for preview")
    created_at: datetime = Field(description="Creation time")


class ProjectSummary(BaseModel):
    """Summary of a project for listing."""

    id: str = Field(description="Unique project identifier")
    name: str = Field(description="Project name")
    description: str | None = Field(default=None, description="Project description")
    asset_count: int = Field(default=0, description="Number of assets in project")
    created_at: datetime = Field(description="Creation time")
