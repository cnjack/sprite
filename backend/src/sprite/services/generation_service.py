"""Core orchestration service for sprite generation."""

import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import cast

from sprite.core.config import settings
from sprite.core.exceptions import RequestNotFoundException
from sprite.models.quality import QualityCheckOptions, QualityMetrics
from sprite.models.requests import (
    GenerationRequest,
    GenerationResponse,
    GenerationResult,
    RequestStatus,
    RequestStatusResponse,
    SpriteMetadata,
)
from sprite.services.gitee_image_client import GiteeImageClient
from sprite.services.image_client import ImageGenerationClient
from sprite.services.image_processor import ImageProcessor
from sprite.services.quality_assessment_service import (
    QualityAssessmentService,
    get_quality_service,
)
from sprite.utils.image_helpers import calculate_sprite_sheet_layout

logger = logging.getLogger(__name__)


class GenerationService:
    """Service for orchestrating sprite sheet generation."""

    # Models that support native transparent background via API parameter
    # Note: This is no longer used as we always use white background now
    NATIVE_TRANSPARENCY_MODELS = set()

    # Gitee AI model identifiers
    GITEE_AI_MODELS = {"qwen-image-edit-2511", "qwen-Image-Edit-2511"}

    def __init__(
        self,
        image_client: ImageGenerationClient | None = None,
        gitee_client: GiteeImageClient | None = None,
        image_processor: ImageProcessor | None = None,
        quality_service: QualityAssessmentService | None = None,
    ) -> None:
        """Initialize the generation service.

        Args:
            image_client: Client for image generation API (SiliconFlow)
            gitee_client: Client for Gitee AI image editing API
            image_processor: Image processing service
            quality_service: Quality assessment service
        """
        self.image_client = image_client or ImageGenerationClient()
        self.gitee_client = gitee_client or GiteeImageClient()
        self.image_processor = image_processor or ImageProcessor()
        self.quality_service = quality_service or get_quality_service()

        # In-memory request storage (for MVP)
        self._requests: dict[str, dict[str, object]] = {}

        # Ensure storage directory exists
        if settings.storage_type == "local":
            Path(settings.storage_path).mkdir(parents=True, exist_ok=True)

    def _use_gitee_ai(self) -> bool:
        """Check if we should use Gitee AI for generation.

        Returns:
            True if the configured model is a Gitee AI model
        """
        model = settings.image_model.lower()
        return any(gitee_model in model for gitee_model in self.GITEE_AI_MODELS)

    def _supports_native_transparency(self) -> bool:
        """Check if the current model supports native transparent background.

        Returns:
            False - we always use white background now
        """
        # Always return False as we always use white background
        return False

    async def create_request(self, request: GenerationRequest) -> GenerationResponse:
        """Create a new generation request.

        Args:
            request: Generation request details

        Returns:
            Response with request ID and status
        """
        request_id = str(uuid.uuid4())

        # Store request
        self._requests[request_id] = {
            "request_id": request_id,
            "status": RequestStatus.PROCESSING,
            "created_at": datetime.now(),
            "request_data": request.model_dump(),
        }

        logger.info(f"Created generation request {request_id}")

        return GenerationResponse(
            request_id=request_id,
            status=RequestStatus.PROCESSING,
            created_at=datetime.now(),
        )

    async def get_status(self, request_id: str) -> RequestStatusResponse:
        """Get the status of an existing request.

        Args:
            request_id: Request UUID

        Returns:
            Request status and results

        Raises:
            RequestNotFoundException: If request ID not found
        """
        if request_id not in self._requests:
            raise RequestNotFoundException(request_id)

        request_data = self._requests[request_id]

        return RequestStatusResponse(
            request_id=request_id,
            status=cast(RequestStatus, request_data["status"]),
            created_at=cast(datetime, request_data["created_at"]),
            completed_at=cast(datetime | None, request_data.get("completed_at")),
            result=cast(GenerationResult | None, request_data.get("result")),
            error=cast(str | None, request_data.get("error")),
        )

    async def process_generation(
        self, request_id: str, request: GenerationRequest
    ) -> GenerationResult:
        """Process the generation workflow.

        Args:
            request_id: Request UUID
            request: Generation request details

        Returns:
            Generation result with sprite sheet and code

        Raises:
            Exception: If generation fails
        """
        try:
            logger.info(f"Processing generation request {request_id}")

            # Initialize request record if not exists
            if request_id not in self._requests:
                self._requests[request_id] = {
                    "request_id": request_id,
                    "status": RequestStatus.PROCESSING,
                    "created_at": datetime.now(),
                    "request_data": request.model_dump(),
                }

            # Update status to generating
            self._requests[request_id]["status"] = RequestStatus.GENERATING

            # Check if using Gitee AI for sprite sheet generation
            if self._use_gitee_ai():
                logger.info("Using Gitee AI Qwen-Image-Edit-2511 for sprite sheet generation")
                return await self._process_with_gitee_ai(request_id, request)
            else:
                logger.info("Using standard image generation client")
                return await self._process_with_standard_client(request_id, request)

        except Exception as e:
            logger.error(f"Generation request {request_id} failed: {e}")
            if request_id in self._requests:
                self._requests[request_id] = {
                    "request_id": request_id,
                    "status": RequestStatus.FAILED,
                    "created_at": self._requests[request_id]["created_at"],
                    "completed_at": datetime.now(),
                    "error": str(e),
                }
            raise

    async def _process_with_gitee_ai(
        self, request_id: str, request: GenerationRequest
    ) -> GenerationResult:
        """Process generation using Gitee AI Qwen-Image-Edit-2511.

        Gitee AI generates a complete sprite sheet in a single call.

        Args:
            request_id: Request UUID
            request: Generation request details

        Returns:
            Generation result with sprite sheet and code
        """
        logger.info(f"Generating sprite sheet with Gitee AI for request {request_id}")

        # Override global settings if request specifies strength
        steps = settings.gitee_ai_default_steps
        guidance = settings.gitee_ai_default_guidance
        if request.image_to_image_strength is not None:
            guidance = request.image_to_image_strength

        # Build prompt for sprite sheet generation
        # Gitee AI expects a prompt that describes the sprite sheet
        full_prompt = self._build_gitee_prompt(request)

        # For image-to-image, we need a reference image
        # For now, we'll generate without reference (text-to-image style)
        # Future: support uploading a reference image
        reference_image = None

        # Load style image from backend/asset/sample.png
        style_image_path = Path(__file__).parent.parent.parent.parent / "asset" / "sample.png"
        style_image = None
        if style_image_path.exists():
            with open(style_image_path, "rb") as f:
                style_image = f.read()
            logger.info(f"Loaded style image from {style_image_path}")
        else:
            logger.warning(f"Style image not found at {style_image_path}")

        # Generate sprite sheet using Gitee AI
        sprite_sheet_bytes = await self.gitee_client.generate_sprite_sheet(
            prompt=full_prompt,
            reference_image=reference_image,
            image=style_image,
            num_inference_steps=steps,
            guidance_scale=guidance,
        )

        # Process the sprite sheet - always keep white background
        self._requests[request_id]["status"] = RequestStatus.PROCESSING_IMAGES
        logger.info("Processing sprite sheet...")

        # No background removal - always use white background
        # The script convert_image.py has white-to-transparent logic which we don't use now

        # Save sprite sheet to storage
        await self._save_sprite_sheet(request_id, sprite_sheet_bytes)
        sprite_sheet_url = f"/v1/requests/{request_id}/download"

        # Calculate metadata based on expected sprite sheet layout
        # Gitee AI generates a 4x4 grid (16 sprites) for walking animation
        from PIL import Image
        import io

        img = Image.open(io.BytesIO(sprite_sheet_bytes))
        total_width, total_height = img.size

        metadata = SpriteMetadata(
            format="RGBA8888",
            width=total_width,
            height=total_height,
            sprite_count=16,  # 4x4 grid
        )

        # Quality assessment (optional)
        quality_metrics: QualityMetrics | None = None
        quality_options = request.quality_check or QualityCheckOptions()
        if quality_options.enabled:
            logger.info("Running quality assessment...")
            # Calculate sprite dimensions from metadata
            sprite_width = metadata.width // 4
            sprite_height = metadata.height // 4
            quality_metrics = await self.quality_service.assess_sprite_sheet(
                sprite_sheet_bytes,
                sprite_width,
                sprite_height,
                16,  # 4x4 grid
                quality_options,
            )
            logger.info(
                f"Quality assessment complete: {quality_metrics.overall_quality.value}"
            )

        # Update request as completed
        result = GenerationResult(
            sprite_sheet_url=sprite_sheet_url,  # type: ignore
            metadata=metadata,
            quality_metrics=quality_metrics,
        )

        self._requests[request_id] = {
            "request_id": request_id,
            "status": RequestStatus.COMPLETED,
            "created_at": self._requests[request_id]["created_at"],
            "completed_at": datetime.now(),
            "result": result.model_dump(),
        }

        logger.info(f"Generation request {request_id} completed successfully with Gitee AI")
        return result

    def _build_gitee_prompt(self, request: GenerationRequest) -> str:
        """Build prompt for Gitee AI sprite sheet generation.

        Args:
            request: Generation request

        Returns:
            Formatted prompt for Gitee AI
        """
        # Base prompt for sprite sheet generation
        # Gitee AI expects prompts like:
        # "Pixel art, sprite sheet, 4x4 grid walking animation: Female Innkeeper, curly red hair..."
        style_prefix = {
            "pixel-art": "Pixel art",
            "cartoon": "Cartoon style",
            "realistic": "Realistic style",
            "isometric": "Isometric pixel art",
        }.get(request.style.value, "Pixel art")

        # Determine animation type based on request
        animation_type = "walking animation"
        if request.animation and request.animation.frames > 16:
            animation_type = "animation"

        # Build the full prompt
        # Always use white background - do not add transparent background to prompt
        prompt = f"{style_prefix}, sprite sheet, 4x4 grid {animation_type}: {request.prompt}"

        return prompt

    async def _process_with_standard_client(
        self, request_id: str, request: GenerationRequest
    ) -> GenerationResult:
        """Process generation using standard image generation client (SiliconFlow).

        This is the original implementation that generates individual images
        and combines them into a sprite sheet.

        Args:
            request_id: Request UUID
            request: Generation request details

        Returns:
            Generation result with sprite sheet and code
        """
        logger.info(
            f"Generating {request.sprite_count} images "
            f"(seed: {request.use_seed}, i2i: {request.use_image_to_image})"
        )

        # Override global settings if request specifies strength
        if request.image_to_image_strength is not None:
            original_strength = settings.image_to_image_strength
            settings.image_to_image_strength = request.image_to_image_strength

        images = await self.image_client.generate_images(
            prompt=request.prompt,
            style=request.style.value,
            count=request.sprite_count,
            use_seed=request.use_seed,
            seed=request.seed,
            use_image_to_image=request.use_image_to_image,
        )

        # Restore original strength if modified
        if request.image_to_image_strength is not None:
            settings.image_to_image_strength = original_strength

        # Process images - always keep white background
        self._requests[request_id]["status"] = RequestStatus.PROCESSING_IMAGES
        logger.info("Processing images...")

        # No background removal - always use white background
        processed_images = images

        # Create sprite sheet
        logger.info("Creating sprite sheet...")
        (
            sprite_sheet_bytes,
            metadata_dict,
        ) = await self.image_processor.create_sprite_sheet(
            processed_images,
            request.sprite_size.width,
            request.sprite_size.height,
        )

        # Save sprite sheet to storage
        await self._save_sprite_sheet(request_id, sprite_sheet_bytes)
        sprite_sheet_url = f"/v1/requests/{request_id}/download"

        # Create metadata object
        metadata = SpriteMetadata(**metadata_dict)

        # Quality assessment
        quality_metrics: QualityMetrics | None = None
        quality_options = request.quality_check or QualityCheckOptions()
        if quality_options.enabled:
            logger.info("Running quality assessment...")
            quality_metrics = await self.quality_service.assess_sprite_sheet(
                sprite_sheet_bytes,
                request.sprite_size.width,
                request.sprite_size.height,
                request.sprite_count,
                quality_options,
            )
            logger.info(
                f"Quality assessment complete: {quality_metrics.overall_quality.value}"
            )

        # Update request as completed
        result = GenerationResult(
            sprite_sheet_url=sprite_sheet_url,  # type: ignore
            metadata=metadata,
            quality_metrics=quality_metrics,
        )

        self._requests[request_id] = {
            "request_id": request_id,
            "status": RequestStatus.COMPLETED,
            "created_at": self._requests[request_id]["created_at"],
            "completed_at": datetime.now(),
            "result": result.model_dump(),
        }

        logger.info(f"Generation request {request_id} completed successfully")
        return result

    async def _save_sprite_sheet(self, request_id: str, image_bytes: bytes) -> str:
        """Save sprite sheet to storage.

        Args:
            request_id: Request UUID
            image_bytes: Sprite sheet image data

        Returns:
            Path where sprite sheet was saved
        """
        if settings.storage_type == "local":
            filename = f"{request_id}.png"
            path = Path(settings.storage_path) / filename
            with open(path, "wb") as f:
                f.write(image_bytes)
            return str(path)
        else:
            # For MVP, only local storage is implemented
            raise NotImplementedError(
                f"Storage type {settings.storage_type} not implemented"
            )

    async def get_sprite_sheet(self, request_id: str) -> bytes:
        """Retrieve sprite sheet image.

        Args:
            request_id: Request UUID

        Returns:
            Sprite sheet image bytes

        Raises:
            RequestNotFoundException: If request not found or not completed
        """
        if request_id not in self._requests:
            raise RequestNotFoundException(request_id)

        request_data = self._requests[request_id]
        if request_data["status"] != RequestStatus.COMPLETED:
            raise RequestNotFoundException(request_id)

        if settings.storage_type == "local":
            filename = f"{request_id}.png"
            path = Path(settings.storage_path) / filename
            if not path.exists():
                raise RequestNotFoundException(request_id)
            with open(path, "rb") as f:
                return f.read()
        else:
            raise NotImplementedError(
                f"Storage type {settings.storage_type} not implemented"
            )

    async def _generate_placeholder_images(
        self, count: int, width: int, height: int
    ) -> list[bytes]:
        """Generate placeholder images for MVP testing.

        Args:
            count: Number of images to generate
            width: Image width
            height: Image height

        Returns:
            List of image bytes
        """
        import io

        from PIL import Image, ImageDraw

        images = []
        for i in range(count):
            # Create a simple colored square
            img = Image.new("RGB", (width, height), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)

            # Draw a colored rectangle with different colors for each sprite
            color = (
                (i * 50) % 256,
                ((i * 100) % 256),
                ((i * 150) % 256),
            )
            draw.rectangle([10, 10, width - 10, height - 10], fill=color)

            # Add text
            text = f"#{i + 1}"
            # Get text bounding box
            bbox = draw.textbbox((0, 0), text)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Center the text
            x = (width - text_width) // 2
            y = (height - text_height) // 2
            draw.text((x, y), text, fill=(0, 0, 0))

            # Convert to bytes
            output = io.BytesIO()
            img.save(output, format="PNG")
            images.append(output.getvalue())

        return images
