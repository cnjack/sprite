"""Client for interacting with image generation APIs (Xinference/SiliconFlow).

Supports:
- Seed-based consistent generation
- Image-to-image transformation
- Retry mechanism with exponential backoff
- b64_json response format
"""

import base64
import hashlib
import logging
import random
from dataclasses import dataclass
from enum import Enum
from typing import Any

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from sprite.core.config import settings
from sprite.core.exceptions import QianwenAPIException

logger = logging.getLogger(__name__)


class GenerationMode(str, Enum):
    """Image generation modes."""

    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_TO_IMAGE = "image_to_image"


@dataclass
class GenerationConfig:
    """Configuration for image generation."""

    prompt: str
    style: str = ""
    seed: int | None = None
    mode: GenerationMode = GenerationMode.TEXT_TO_IMAGE
    reference_image: bytes | None = None  # For image-to-image
    strength: float = 0.75  # For image-to-image (how much to transform)
    num_inference_steps: int = 20
    guidance_scale: float = 7.5
    image_size: str = "1024x1024"


@dataclass
class GenerationResult:
    """Result of image generation."""

    image_bytes: bytes
    seed: int
    generation_mode: GenerationMode


class ImageGenerationClient:
    """Unified client for image generation APIs with advanced features."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
    ) -> None:
        """Initialize the image generation client.

        Args:
            api_key: API key (defaults to settings based on provider)
            base_url: API base URL (defaults to settings based on provider)
            model: Image model name (defaults to settings based on provider)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or settings.image_api_key
        self.base_url = base_url or settings.image_api_url
        self.model = model or settings.image_model
        self.timeout = timeout or settings.default_timeout
        self.response_format = settings.image_response_format

        if not self.api_key:
            logger.warning("Image API key not configured")

    async def generate_images(
        self,
        prompt: str,
        style: str,
        count: int = 1,
        use_seed: bool = True,
        seed: int | None = None,
        use_image_to_image: bool = False,
        reference_image: bytes | None = None,
    ) -> list[bytes]:
        """Generate images with optional seed consistency and image-to-image.

        Generation strategy:
        - If reference_image provided: Start with image-to-image
        - First image: text-to-image with fixed seed
        - Subsequent images:
          - If use_image_to_image: image-to-image using previous image as reference
          - Else: text-to-image with seed derived from first seed

        Args:
            prompt: Text description of images to generate
            style: Art style for generation
            count: Number of images to generate
            use_seed: Whether to use fixed seed for consistency
            seed: Optional seed value (auto-generated if None)
            use_image_to_image: Use image-to-image for subsequent frames
            reference_image: Optional reference image for first image-to-image

        Returns:
            List of generated image bytes

        Raises:
            QianwenAPIException: If API call fails
        """
        if not self.api_key:
            raise QianwenAPIException("Image API key not configured")

        # Determine seed
        effective_seed = seed if seed is not None else self._generate_seed(prompt, style)
        if not use_seed:
            effective_seed = random.randint(0, 2**32 - 1)

        logger.info(
            f"Generating {count} images with prompt: '{prompt}', "
            f"style: '{style}', seed: {effective_seed}, "
            f"mode: {'image-to-image' if use_image_to_image else 'text-to-image'}"
        )

        images: list[bytes] = []

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Step 1: Generate first image
                # If reference_image provided, use image-to-image for first frame
                if reference_image is not None and use_image_to_image:
                    first_config = GenerationConfig(
                        prompt=prompt,
                        style=style,
                        seed=effective_seed,
                        mode=GenerationMode.IMAGE_TO_IMAGE,
                        reference_image=reference_image,
                        strength=settings.image_to_image_strength,
                        num_inference_steps=settings.image_default_steps,
                        guidance_scale=settings.image_default_guidance,
                        image_size=settings.image_default_size,
                    )
                else:
                    first_config = GenerationConfig(
                        prompt=prompt,
                        style=style,
                        seed=effective_seed,
                        mode=GenerationMode.TEXT_TO_IMAGE,
                        num_inference_steps=settings.image_default_steps,
                        guidance_scale=settings.image_default_guidance,
                        image_size=settings.image_default_size,
                    )

                first_result = await self._generate_single_image_with_retry(
                    client, first_config
                )
                images.append(first_result.image_bytes)

                # Step 2: Generate remaining images
                for i in range(1, count):
                    if use_image_to_image and len(images) > 0:
                        # Use previous image as reference for consistency
                        config = GenerationConfig(
                            prompt=prompt,
                            style=style,
                            seed=self._derive_seed(effective_seed, i),
                            mode=GenerationMode.IMAGE_TO_IMAGE,
                            reference_image=images[-1],  # Use previous image
                            strength=settings.image_to_image_strength,
                            num_inference_steps=settings.image_default_steps,
                            guidance_scale=settings.image_default_guidance,
                            image_size=settings.image_default_size,
                        )
                    else:
                        # Text-to-image with derived seed
                        config = GenerationConfig(
                            prompt=prompt,
                            style=style,
                            seed=self._derive_seed(effective_seed, i),
                            mode=GenerationMode.TEXT_TO_IMAGE,
                            num_inference_steps=settings.image_default_steps,
                            guidance_scale=settings.image_default_guidance,
                            image_size=settings.image_default_size,
                        )

                    result = await self._generate_single_image_with_retry(
                        client, config, index=i, total=count
                    )
                    images.append(result.image_bytes)

                logger.info(f"Successfully generated {len(images)} images")
                return images

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Image API: {e.response.status_code}")
            logger.error(f"Response body: {e.response.text}")
            raise QianwenAPIException(
                f"Image API returned error: {e.response.status_code}",
                details={
                    "status_code": e.response.status_code,
                    "response": e.response.text,
                },
            ) from e
        except httpx.RequestError as e:
            logger.error(f"Request error calling Image API: {e}")
            raise QianwenAPIException(
                f"Failed to connect to Image API: {e}",
                details={"error": str(e)},
            ) from e
        except QianwenAPIException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error generating image: {e}")
            raise QianwenAPIException(
                f"Unexpected error generating image: {e}",
                details={"error": str(e), "type": type(e).__name__},
            ) from e

    @retry(
        stop=stop_after_attempt(settings.retry_max_attempts),
        wait=wait_exponential(
            multiplier=1, min=settings.retry_min_wait, max=settings.retry_max_wait
        ),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        reraise=True,
    )
    async def _generate_single_image_with_retry(
        self,
        client: httpx.AsyncClient,
        config: GenerationConfig,
        index: int = 0,
        total: int = 1,
    ) -> GenerationResult:
        """Generate a single image with retry mechanism.

        Args:
            client: HTTP client instance
            config: Generation configuration
            index: Current image index (for logging)
            total: Total number of images (for logging)

        Returns:
            GenerationResult with image bytes and metadata
        """
        logger.info(
            f"Generating image {index + 1}/{total} "
            f"(mode: {config.mode.value}, seed: {config.seed})"
        )

        if config.mode == GenerationMode.IMAGE_TO_IMAGE:
            return await self._generate_image_to_image(client, config, index, total)
        else:
            return await self._generate_text_to_image(client, config, index, total)

    async def _generate_text_to_image(
        self,
        client: httpx.AsyncClient,
        config: GenerationConfig,
        index: int,
        total: int,
    ) -> GenerationResult:
        """Generate image from text prompt.

        Args:
            client: HTTP client instance
            config: Generation configuration
            index: Current image index
            total: Total number of images

        Returns:
            GenerationResult with image bytes
        """
        full_prompt = f"{config.style} style: {config.prompt}" if config.style else config.prompt

        payload = self._build_text_to_image_payload(full_prompt, config)

        response = await client.post(
            self.base_url,
            headers=self._get_headers(),
            json=payload,
        )
        response.raise_for_status()

        image_bytes = await self._extract_image_from_response(response)
        logger.info(f"Successfully generated image {index + 1}/{total}")

        return GenerationResult(
            image_bytes=image_bytes,
            seed=config.seed or 0,
            generation_mode=GenerationMode.TEXT_TO_IMAGE,
        )

    async def _generate_image_to_image(
        self,
        client: httpx.AsyncClient,
        config: GenerationConfig,
        index: int,
        total: int,
    ) -> GenerationResult:
        """Generate image from reference image.

        Args:
            client: HTTP client instance
            config: Generation configuration (must have reference_image)
            index: Current image index
            total: Total number of images

        Returns:
            GenerationResult with image bytes
        """
        if not config.reference_image:
            raise QianwenAPIException(
                "Reference image required for image-to-image generation"
            )

        full_prompt = f"{config.style} style: {config.prompt}" if config.style else config.prompt

        # Convert reference image to base64
        ref_image_b64 = base64.b64encode(config.reference_image).decode("utf-8")

        payload = self._build_image_to_image_payload(
            full_prompt, ref_image_b64, config
        )

        response = await client.post(
            self.base_url,
            headers=self._get_headers(),
            json=payload,
        )
        response.raise_for_status()

        image_bytes = await self._extract_image_from_response(response)
        logger.info(f"Successfully generated image-to-image {index + 1}/{total}")

        return GenerationResult(
            image_bytes=image_bytes,
            seed=config.seed or 0,
            generation_mode=GenerationMode.IMAGE_TO_IMAGE,
        )

    def _build_text_to_image_payload(
        self, prompt: str, config: GenerationConfig
    ) -> dict[str, Any]:
        """Build API payload for text-to-image generation.

        Args:
            prompt: Full prompt including style
            config: Generation configuration

        Returns:
            API payload dictionary
        """
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "size": config.image_size,
            "response_format": self.response_format,
            "num_inference_steps": config.num_inference_steps,
            "guidance_scale": config.guidance_scale,
        }

        # Add seed for reproducibility
        if config.seed is not None:
            payload["seed"] = config.seed

        return payload

    def _build_image_to_image_payload(
        self, prompt: str, image_b64: str, config: GenerationConfig
    ) -> dict[str, Any]:
        """Build API payload for image-to-image generation.

        Args:
            prompt: Full prompt including style
            image_b64: Base64-encoded reference image
            config: Generation configuration

        Returns:
            API payload dictionary
        """
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "image": image_b64,  # Reference image for image-to-image
            "size": config.image_size,
            "response_format": self.response_format,
            "strength": config.strength,  # How much to transform
            "num_inference_steps": config.num_inference_steps,
            "guidance_scale": config.guidance_scale,
        }

        # Add seed for reproducibility
        if config.seed is not None:
            payload["seed"] = config.seed

        return payload

    async def _extract_image_from_response(
        self, response: httpx.Response
    ) -> bytes:
        """Extract image bytes from API response.

        Supports both b64_json and URL response formats.

        Args:
            response: HTTP response from API

        Returns:
            Image bytes

        Raises:
            QianwenAPIException: If response format is invalid
        """
        data = response.json()

        if "data" not in data or len(data["data"]) == 0:
            raise QianwenAPIException(
                "No image data in API response",
                details={"response": data},
            )

        image_data = data["data"][0]

        # Check for b64_json format
        if "b64_json" in image_data:
            logger.debug("Extracting image from b64_json response")
            return base64.b64decode(image_data["b64_json"])

        # Fall back to URL format
        if "url" in image_data:
            logger.debug("Downloading image from URL")
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                img_response = await client.get(image_data["url"])
                img_response.raise_for_status()
                return img_response.content

        raise QianwenAPIException(
            "Invalid response format: neither b64_json nor url provided",
            details={"response": data},
        )

    def _get_headers(self) -> dict[str, str]:
        """Get API request headers.

        Returns:
            Headers dictionary
        """
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _generate_seed(self, prompt: str, style: str) -> int:
        """Generate deterministic seed from prompt and style.

        Args:
            prompt: Generation prompt
            style: Art style

        Returns:
            Deterministic seed value
        """
        if settings.use_fixed_seed:
            return settings.default_seed

        # Generate seed from prompt hash
        combined = f"{style}:{prompt}"
        hash_bytes = hashlib.md5(combined.encode()).digest()
        return int.from_bytes(hash_bytes[:4], byteorder="big")

    def _derive_seed(self, base_seed: int, index: int) -> int:
        """Derive a new seed from base seed for consistent variation.

        Args:
            base_seed: Base seed value
            index: Image index

        Returns:
            Derived seed value
        """
        # Simple derivation that maintains consistency
        return (base_seed + index * 1000) % (2**32)

    async def health_check(self) -> bool:
        """Check if API is accessible.

        Returns:
            True if API is accessible, False otherwise
        """
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                payload = {
                    "model": self.model,
                    "prompt": "test",
                    "size": "256x256",
                    "num_inference_steps": 1,
                    "response_format": "b64_json",
                }

                response = await client.post(
                    self.base_url,
                    headers=self._get_headers(),
                    json=payload,
                )
                # Any 2xx or 4xx means the service is up
                return response.status_code < 500
        except Exception as e:
            logger.warning(f"Image API health check failed: {e}")
            return False


# Legacy alias for backward compatibility
QianwenClient = ImageGenerationClient
