"""Client for interacting with SiliconFlow API."""

import asyncio
import base64
import logging

import httpx

from sprite.core.config import settings
from sprite.core.exceptions import QianwenAPIException

logger = logging.getLogger(__name__)


class QianwenClient:
    """Client for SiliconFlow image generation API."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        """Initialize the SiliconFlow client.

        Args:
            api_key: SiliconFlow API key (defaults to settings)
            base_url: SiliconFlow API base URL for image generation (defaults to settings)
            model: Image model name (defaults to settings)
        """
        # Prefer SiliconFlow settings, fall back to legacy Qianwen settings
        self.api_key = (
            api_key or settings.siliconflow_api_key or settings.qianwen_api_key
        )
        self.base_url = (
            base_url or settings.siliconflow_api_url or settings.qianwen_api_url
        )
        self.model = model or settings.siliconflow_image_model or settings.qianwen_model
        self.timeout = settings.default_timeout

        # VL model configuration
        self.vl_api_url = settings.siliconflow_vl_api_url
        self.vl_model = settings.siliconflow_vl_model

        if not self.api_key:
            logger.warning("SiliconFlow API key not configured")

    async def generate_image(
        self, prompt: str, style: str, count: int = 1
    ) -> list[bytes]:
        """Generate images using SiliconFlow API.

        Uses parallel requests for multiple images to improve performance.

        Args:
            prompt: Text description of images to generate
            style: Art style for generation
            count: Number of images to generate

        Returns:
            List of generated image bytes

        Raises:
            QianwenAPIException: If API call fails
        """
        if not self.api_key:
            raise QianwenAPIException("SiliconFlow API key not configured")

        # Combine style and prompt
        full_prompt = f"{style} style: {prompt}"
        logger.info(
            f"Generating {count} images with prompt: '{full_prompt}', model: {self.model}"
        )

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Create tasks for parallel generation
                tasks = [
                    self._generate_single_image(client, full_prompt, i, count)
                    for i in range(count)
                ]

                # Execute all requests in parallel
                results = await asyncio.gather(*tasks, return_exceptions=True)

                # Process results and handle exceptions
                images = []
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(f"Failed to generate image {i + 1}/{count}: {result}")
                        raise result
                    images.append(result)

                logger.info(f"Successfully generated {len(images)} images in parallel")
                return images

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from SiliconFlow API: {e.response.status_code}")
            logger.error(f"Response body: {e.response.text}")
            raise QianwenAPIException(
                f"SiliconFlow API returned error: {e.response.status_code}",
                details={
                    "status_code": e.response.status_code,
                    "response": e.response.text,
                },
            ) from e
        except httpx.RequestError as e:
            logger.error(f"Request error calling SiliconFlow API: {e}")
            raise QianwenAPIException(
                f"Failed to connect to SiliconFlow API: {e}",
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

    async def _generate_single_image(
        self,
        client: httpx.AsyncClient,
        full_prompt: str,
        index: int,
        total: int,
    ) -> bytes:
        """Generate a single image using SiliconFlow API.

        Args:
            client: HTTP client instance
            full_prompt: Full prompt including style
            index: Current image index (0-based)
            total: Total number of images being generated

        Returns:
            Generated image bytes

        Raises:
            QianwenAPIException: If API call fails
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # Qwen-Image supported sizes
        # Using 1024x1024 as default for sprite sheets
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "image_size": "1024x1024",
            # Optional parameters with sensible defaults
            "num_inference_steps": 20,
            "guidance_scale": 7.5,
        }

        logger.info(f"Sending request {index + 1}/{total} to {self.base_url}")
        response = await client.post(self.base_url, headers=headers, json=payload)
        response.raise_for_status()

        data = response.json()

        # SiliconFlow returns an image URL (valid for 1 hour)
        # We need to download it
        if "data" not in data or len(data["data"]) == 0:
            raise QianwenAPIException(
                "No image data in API response",
                details={"response": data},
            )

        image_url = data["data"][0]["url"]
        logger.info(f"Got image URL for request {index + 1}/{total}: {image_url}")

        # Download the image
        img_response = await client.get(image_url)
        img_response.raise_for_status()
        logger.info(f"Successfully downloaded image {index + 1}/{total}")

        return img_response.content

    async def analyze_image(
        self,
        image_bytes: bytes,
        prompt: str,
        detail: str = "high",
    ) -> str:
        """Analyze an image using SiliconFlow VL model.

        Uses /chat/completions endpoint with multimodal input.

        Args:
            image_bytes: Image data as bytes
            prompt: Text prompt for image analysis
            detail: Image detail level ('low', 'high', 'auto')

        Returns:
            Analysis text from the VL model

        Raises:
            QianwenAPIException: If API call fails
        """
        if not self.api_key:
            raise QianwenAPIException("SiliconFlow API key not configured")

        # Convert image to base64 data URL
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")
        # Detect image type from bytes (simple detection)
        if image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
            mime_type = "image/png"
        elif image_bytes[:2] == b"\xff\xd8":
            mime_type = "image/jpeg"
        elif image_bytes[:6] in (b"GIF87a", b"GIF89a"):
            mime_type = "image/gif"
        else:
            mime_type = "image/png"  # Default to PNG

        data_url = f"data:{mime_type};base64,{image_base64}"

        logger.info(f"Analyzing image with VL model: {self.vl_model}")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                }

                # VL model uses chat completions format with image_url content
                payload = {
                    "model": self.vl_model,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": data_url,
                                        "detail": detail,
                                    },
                                },
                                {
                                    "type": "text",
                                    "text": prompt,
                                },
                            ],
                        }
                    ],
                }

                response = await client.post(
                    self.vl_api_url, headers=headers, json=payload
                )
                response.raise_for_status()

                data = response.json()

                if "choices" not in data or len(data["choices"]) == 0:
                    raise QianwenAPIException(
                        "No response from VL model",
                        details={"response": data},
                    )

                content = data["choices"][0]["message"]["content"]
                logger.info("Successfully analyzed image with VL model")
                return content

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error from SiliconFlow VL API: {e.response.status_code}"
            )
            logger.error(f"Response body: {e.response.text}")
            raise QianwenAPIException(
                f"SiliconFlow VL API returned error: {e.response.status_code}",
                details={
                    "status_code": e.response.status_code,
                    "response": e.response.text,
                },
            ) from e
        except httpx.RequestError as e:
            logger.error(f"Request error calling SiliconFlow VL API: {e}")
            raise QianwenAPIException(
                f"Failed to connect to SiliconFlow VL API: {e}",
                details={"error": str(e)},
            ) from e
        except Exception as e:
            logger.error(f"Unexpected error analyzing image: {e}")
            raise QianwenAPIException(
                f"Unexpected error analyzing image: {e}",
                details={"error": str(e), "type": type(e).__name__},
            ) from e

    async def analyze_image_url(
        self,
        image_url: str,
        prompt: str,
        detail: str = "high",
    ) -> str:
        """Analyze an image from URL using SiliconFlow VL model.

        Uses /chat/completions endpoint with multimodal input.

        Args:
            image_url: URL of the image to analyze
            prompt: Text prompt for image analysis
            detail: Image detail level ('low', 'high', 'auto')

        Returns:
            Analysis text from the VL model

        Raises:
            QianwenAPIException: If API call fails
        """
        if not self.api_key:
            raise QianwenAPIException("SiliconFlow API key not configured")

        logger.info(f"Analyzing image URL with VL model: {self.vl_model}")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                }

                # VL model uses chat completions format with image_url content
                payload = {
                    "model": self.vl_model,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": image_url,
                                        "detail": detail,
                                    },
                                },
                                {
                                    "type": "text",
                                    "text": prompt,
                                },
                            ],
                        }
                    ],
                }

                response = await client.post(
                    self.vl_api_url, headers=headers, json=payload
                )
                response.raise_for_status()

                data = response.json()

                if "choices" not in data or len(data["choices"]) == 0:
                    raise QianwenAPIException(
                        "No response from VL model",
                        details={"response": data},
                    )

                content = data["choices"][0]["message"]["content"]
                logger.info("Successfully analyzed image URL with VL model")
                return content

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error from SiliconFlow VL API: {e.response.status_code}"
            )
            logger.error(f"Response body: {e.response.text}")
            raise QianwenAPIException(
                f"SiliconFlow VL API returned error: {e.response.status_code}",
                details={
                    "status_code": e.response.status_code,
                    "response": e.response.text,
                },
            ) from e
        except httpx.RequestError as e:
            logger.error(f"Request error calling SiliconFlow VL API: {e}")
            raise QianwenAPIException(
                f"Failed to connect to SiliconFlow VL API: {e}",
                details={"error": str(e)},
            ) from e
        except Exception as e:
            logger.error(f"Unexpected error analyzing image URL: {e}")
            raise QianwenAPIException(
                f"Unexpected error analyzing image URL: {e}",
                details={"error": str(e), "type": type(e).__name__},
            ) from e

    async def health_check(self) -> bool:
        """Check if SiliconFlow API is accessible.

        Returns:
            True if API is accessible, False otherwise
        """
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Try a minimal API call to check connectivity
                # Note: SiliconFlow doesn't have a dedicated health endpoint
                # So we'll try to make a minimal generation request
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                }
                payload = {
                    "model": self.model,
                    "prompt": "test",
                    "image_size": "1024x1024",
                    "num_inference_steps": 1,
                }

                response = await client.post(
                    self.base_url, headers=headers, json=payload
                )
                # We consider 400 or 401 as "API is reachable but request invalid"
                # Any 2xx or 4xx means the service is up
                return response.status_code < 500
        except Exception as e:
            logger.warning(f"SiliconFlow API health check failed: {e}")
            return False
