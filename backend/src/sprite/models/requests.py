"""Request and response models for the sprite generation API."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

# Import quality models at top level
from sprite.models.quality import QualityCheckOptions, QualityMetrics


class Style(str, Enum):
    """Available sprite styles."""

    PIXEL_ART = "pixel-art"
    REALISTIC = "realistic"
    CARTOON = "cartoon"
    ISOMETRIC = "isometric"


class RequestStatus(str, Enum):
    """Status values for generation requests."""

    PROCESSING = "processing"
    GENERATING = "generating"
    PROCESSING_IMAGES = "processing_images"
    GENERATING_CODE = "generating_code"
    COMPLETED = "completed"
    FAILED = "failed"


class SpriteSize(BaseModel):
    """Sprite dimensions."""

    width: int = Field(ge=16, le=2048, description="Sprite width in pixels")
    height: int = Field(ge=16, le=2048, description="Sprite height in pixels")


class AnimationConfig(BaseModel):
    """Animation configuration for sprite sheets."""

    frames: int = Field(ge=1, le=256, description="Number of animation frames")
    duration: int = Field(ge=10, le=10000, description="Frame duration in milliseconds")
    looping: bool = Field(default=True, description="Whether animation loops")


class GenerationRequest(BaseModel):
    """Request to generate a sprite sheet."""

    prompt: str = Field(
        min_length=1, max_length=1000, description="Description of sprites to generate"
    )
    sprite_count: int = Field(
        ge=1, le=256, default=1, description="Number of sprites to generate"
    )
    sprite_size: SpriteSize = Field(description="Dimensions of each sprite")
    style: Style = Field(description="Art style for sprites")
    background_color: str = Field(
        default="white", description="Background color (always white)"
    )
    animation: AnimationConfig | None = Field(
        default=None, description="Animation configuration"
    )
    quality_check: QualityCheckOptions | None = Field(
        default=None, description="Quality check configuration"
    )
    # New fields for seed-based and image-to-image generation
    use_seed: bool = Field(
        default=True, description="Use fixed seed for consistent generation"
    )
    seed: int | None = Field(
        default=None, ge=0, le=2**32 - 1, description="Optional seed for reproducibility"
    )
    use_image_to_image: bool = Field(
        default=True,
        description="Use image-to-image for subsequent frames (improves consistency)",
    )
    image_to_image_strength: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Strength of transformation for image-to-image (0.0-1.0)",
    )


class GenerationResponse(BaseModel):
    """Response when creating a generation request."""

    request_id: str = Field(description="Unique identifier for the request")
    status: RequestStatus = Field(description="Current status of the request")
    estimated_completion: datetime | None = Field(
        default=None, description="Estimated completion time"
    )
    created_at: datetime = Field(
        default_factory=datetime.now, description="Creation time"
    )


class SpriteMetadata(BaseModel):
    """Metadata about generated sprite sheet."""

    format: str = Field(description="Pixel format (e.g., RGBA8888)")
    width: int = Field(description="Sprite sheet width in pixels")
    height: int = Field(description="Sprite sheet height in pixels")
    sprite_count: int = Field(description="Number of sprites in the sheet")


class GenerationResult(BaseModel):
    """Result of a completed generation request."""

    sprite_sheet_url: str = Field(description="URL to download sprite sheet")
    metadata: SpriteMetadata = Field(description="Sprite sheet metadata")
    quality_metrics: QualityMetrics | None = Field(
        default=None, description="Quality assessment metrics"
    )


class RequestStatusResponse(BaseModel):
    """Response with request status and results."""

    request_id: str = Field(description="Unique identifier for the request")
    status: RequestStatus = Field(description="Current status of the request")
    created_at: datetime = Field(description="Request creation time")
    completed_at: datetime | None = Field(
        default=None, description="Request completion time"
    )
    result: GenerationResult | None = Field(
        default=None, description="Generation result"
    )
    error: str | None = Field(default=None, description="Error message if failed")


class RequestSummary(BaseModel):
    """Summary of a request for listing."""

    request_id: str = Field(description="Unique identifier for the request")
    status: RequestStatus = Field(description="Current status of the request")
    created_at: datetime = Field(description="Request creation time")
    prompt_summary: str = Field(description="Truncated prompt for preview")
