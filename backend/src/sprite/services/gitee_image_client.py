"""Client for interacting with Gitee AI Image Edit API.

Supports:
- Asynchronous task submission for image editing
- Task status polling
- Image-to-image sprite sheet generation using Qwen-Image-Edit-2511
"""

import asyncio
import logging
import time

import httpx

from sprite.core.config import settings
from sprite.core.exceptions import QianwenAPIException

logger = logging.getLogger(__name__)


class GiteeImageClient:
    """Client for Gitee AI image editing API (Qwen-Image-Edit-2511)."""

    # Task status constants
    STATUS_WAITING = "waiting"
    STATUS_RUNNING = "running"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        task_api_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
        poll_interval: float = 2.0,
        max_poll_time: float = 300.0,
    ) -> None:
        """Initialize the Gitee AI client.

        Args:
            api_key: Gitee AI API key (defaults to settings)
            base_url: Base URL for task submission (defaults to settings)
            task_api_url: Base URL for task status checks (defaults to settings)
            model: Image model name (defaults to settings)
            timeout: Request timeout in seconds
            poll_interval: Seconds between status polls
            max_poll_time: Maximum seconds to wait for task completion
        """
        self.api_key = api_key or settings.gitee_ai_api_key
        self.base_url = base_url or settings.gitee_ai_image_api_url
        self.task_api_url = task_api_url or settings.gitee_ai_task_api_url
        self.model = model or settings.gitee_ai_image_model
        self.timeout = timeout or settings.default_timeout
        self.poll_interval = poll_interval
        self.max_poll_time = max_poll_time

        if not self.api_key:
            logger.warning("Gitee AI API key not configured")

    async def generate_sprite_sheet(
        self,
        prompt: str,
        reference_image: bytes | None = None,
        image: bytes | None = None,
        num_inference_steps: int = 50,
        guidance_scale: float = 1.0,
    ) -> bytes:
        """Generate a sprite sheet image using Qwen-Image-Edit-2511.

        This is an asynchronous API:
        1. Submit task with image and prompt
        2. Poll task status until completion
        3. Download the generated image

        Args:
            prompt: Text description for sprite sheet generation
            reference_image: Optional reference image for image-to-image
            image: Optional style image (样式图)
            num_inference_steps: Number of inference steps (default: 50)
            guidance_scale: Guidance scale (default: 1.0)

        Returns:
            Generated sprite sheet image bytes

        Raises:
            QianwenAPIException: If API call fails or task times out
        """
        if not self.api_key:
            raise QianwenAPIException("Gitee AI API key not configured")

        logger.info(
            f"Generating sprite sheet with prompt: '{prompt}', "
            f"model: {self.model}, steps: {num_inference_steps}"
        )

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Step 1: Submit task
                task_id = await self._submit_task(
                    client,
                    prompt=prompt,
                    reference_image=reference_image,
                    image=image,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                )

                logger.info(f"Task submitted with ID: {task_id}")

                # Step 2: Poll for task completion
                image_url = await self._poll_task_status(client, task_id)

                logger.info(f"Task completed, downloading image from: {image_url}")

                # Step 3: Download the generated image
                image_bytes = await self._download_image(client, image_url)

                logger.info("Successfully downloaded generated sprite sheet")
                return image_bytes

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Gitee AI API: {e.response.status_code}")
            logger.error(f"Response body: {e.response.text}")
            raise QianwenAPIException(
                f"Gitee AI API returned error: {e.response.status_code}",
                details={
                    "status_code": e.response.status_code,
                    "response": e.response.text,
                },
            ) from e
        except httpx.RequestError as e:
            logger.error(f"Request error calling Gitee AI API: {e}")
            raise QianwenAPIException(
                f"Failed to connect to Gitee AI API: {e}",
                details={"error": str(e)},
            ) from e
        except TimeoutError as e:
            logger.error(f"Task timed out waiting for completion")
            raise QianwenAPIException(
                "Task timed out waiting for completion",
                details={"max_poll_time": self.max_poll_time},
            ) from e
        except QianwenAPIException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error generating sprite sheet: {e}")
            raise QianwenAPIException(
                f"Unexpected error generating sprite sheet: {e}",
                details={"error": str(e), "type": type(e).__name__},
            ) from e

    async def _submit_task(
        self,
        client: httpx.AsyncClient,
        prompt: str,
        reference_image: bytes | None = None,
        image: bytes | None = None,
        num_inference_steps: int = 50,
        guidance_scale: float = 1.0,
    ) -> str:
        """Submit image generation task to Gitee AI API.

        Args:
            client: HTTP client instance
            prompt: Generation prompt
            reference_image: Optional reference image
            image: Optional style image (样式图)
            num_inference_steps: Number of inference steps
            guidance_scale: Guidance scale

        Returns:
            Task ID for tracking progress

        Raises:
            QianwenAPIException: If task submission fails
        """
        # Build multipart form data
        form_data = {
            "model": self.model,
            "prompt": prompt,
            "num_inference_steps": str(num_inference_steps),
            "guidance_scale": str(guidance_scale),
        }

        # Prepare files
        files = []
        for key, value in form_data.items():
            files.append((key, (None, value, "text/plain")))

        # Add reference image if provided
        if reference_image:
            # Detect image format
            if reference_image[:8] == b"\x89PNG\r\n\x1a\n":
                content_type = "image/png"
                filename = "reference.png"
            elif reference_image[:2] == b"\xff\xd8":
                content_type = "image/jpeg"
                filename = "reference.jpg"
            else:
                content_type = "image/png"
                filename = "reference.png"

            files.append(("reference_image", (filename, reference_image, content_type)))

        # Add style image if provided
        if image:
            # Detect image format
            if image[:8] == b"\x89PNG\r\n\x1a\n":
                content_type = "image/png"
                filename = "image.png"
            elif image[:2] == b"\xff\xd8":
                content_type = "image/jpeg"
                filename = "image.jpg"
            else:
                content_type = "image/png"
                filename = "image.png"

            files.append(("image", (filename, image, content_type)))

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            # Don't set Content-Type - let httpx set it with boundary
        }

        # Remove Content-Type from headers so httpx sets it with multipart boundary
        response = await client.post(
            self.base_url,
            headers={k: v for k, v in headers.items() if k != "Content-Type"},
            files=files,  # type: ignore
        )
        response.raise_for_status()

        data = response.json()

        if "task_id" not in data:
            raise QianwenAPIException(
                "No task_id in API response",
                details={"response": data},
            )

        task_id = data["task_id"]
        initial_status = data.get("status", "unknown")
        logger.info(f"Task submitted: {task_id}, initial status: {initial_status}")

        return task_id

    async def _poll_task_status(
        self,
        client: httpx.AsyncClient,
        task_id: str,
    ) -> str:
        """Poll task status until completion.

        Args:
            client: HTTP client instance
            task_id: Task ID to poll

        Returns:
            Image URL when task completes

        Raises:
            QianwenAPIException: If task fails or times out
        """
        start_time = time.time()
        last_status = "unknown"

        while True:
            # Check for timeout
            elapsed = time.time() - start_time
            if elapsed > self.max_poll_time:
                raise QianwenAPIException(
                    f"Task {task_id} timed out after {elapsed:.1f}s",
                    details={
                        "task_id": task_id,
                        "elapsed_time": elapsed,
                        "max_poll_time": self.max_poll_time,
                    },
                )

            # Get task status
            status_url = f"{self.task_api_url}/{task_id}"
            response = await client.get(
                status_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            response.raise_for_status()

            data = response.json()
            status = data.get("status", "unknown")

            if status != last_status:
                logger.info(f"Task {task_id} status: {status}")
                last_status = status

            # Check status
            if status == self.STATUS_SUCCESS:
                # Task completed successfully
                output = data.get("output", {})
                image_url = output.get("file_url")
                if not image_url:
                    raise QianwenAPIException(
                        "Task completed but no image URL in response",
                        details={"response": data},
                    )
                return image_url

            if status == self.STATUS_FAILED:
                raise QianwenAPIException(
                    f"Task {task_id} failed",
                    details={
                        "task_id": task_id,
                        "response": data,
                    },
                )

            if status in (self.STATUS_WAITING, self.STATUS_RUNNING):
                # Continue polling
                await asyncio.sleep(self.poll_interval)
            else:
                # Unknown status, wait and retry
                logger.warning(f"Task {task_id} has unknown status: {status}")
                await asyncio.sleep(self.poll_interval)

    async def _download_image(
        self,
        client: httpx.AsyncClient,
        image_url: str,
    ) -> bytes:
        """Download image from URL.

        Args:
            client: HTTP client instance
            image_url: URL to download from

        Returns:
            Image bytes

        Raises:
            QianwenAPIException: If download fails
        """
        response = await client.get(image_url)
        response.raise_for_status()
        return response.content

    async def health_check(self) -> bool:
        """Check if Gitee AI API is accessible.

        Returns:
            True if API is accessible, False otherwise
        """
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Try a minimal task submission to check connectivity
                # We'll cancel it immediately to avoid unnecessary charges
                form_data = {
                    "model": self.model,
                    "prompt": "test",
                    "num_inference_steps": "1",
                    "guidance_scale": "1",
                }

                files = []
                for key, value in form_data.items():
                    files.append((key, (None, value, "text/plain")))

                response = await client.post(
                    self.base_url,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    files=files,  # type: ignore
                )

                # We consider 2xx or 4xx as "API is reachable"
                if response.status_code < 500:
                    # If we got a task_id, try to cancel the task
                    data = response.json()
                    task_id = data.get("task_id")
                    if task_id and response.status_code == 200:
                        # Cancel the test task
                        cancel_url = f"{self.task_api_url}/{task_id}/cancel"
                        try:
                            await client.post(
                                cancel_url,
                                headers={"Authorization": f"Bearer {self.api_key}"},
                            )
                        except Exception:
                            pass  # Ignore cancel errors
                    return True
                return False

        except Exception as e:
            logger.warning(f"Gitee AI API health check failed: {e}")
            return False

