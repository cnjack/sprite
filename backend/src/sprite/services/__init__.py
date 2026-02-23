"""Service layer for sprite generation."""

from sprite.services.generation_service import GenerationService
from sprite.services.image_client import (
    GenerationConfig,
    GenerationMode,
    GenerationResult,
    ImageGenerationClient,
)
from sprite.services.image_processor import ImageProcessor
from sprite.services.quality_assessment_service import (
    AssessmentConfig,
    QualityAssessmentService,
    get_quality_service,
)

# Legacy alias for backward compatibility
QianwenClient = ImageGenerationClient

__all__ = [
    # New image client
    "ImageGenerationClient",
    "GenerationConfig",
    "GenerationMode",
    "GenerationResult",
    # Legacy alias
    "QianwenClient",
    # Other services
    "ImageProcessor",
    "GenerationService",
    "QualityAssessmentService",
    "AssessmentConfig",
    "get_quality_service",
]
