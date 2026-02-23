#!/usr/bin/env python
"""Quick test to verify API connection with minimal request."""

import asyncio
import logging

from sprite.services.image_client import ImageGenerationClient
from sprite.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def quick_test():
    """Quick API test with minimal settings."""
    logger.info(f"API URL: {settings.image_api_url}")
    logger.info(f"Model: {settings.image_model}")

    client = ImageGenerationClient()

    logger.info("Generating a single test image...")
    try:
        images = await client.generate_images(
            prompt="red circle",
            style="",
            count=1,
            use_seed=True,
            seed=42,
            use_image_to_image=False,
        )

        logger.info(f"SUCCESS! Generated {len(images)} image(s)")
        logger.info(f"Image size: {len(images[0])} bytes")

        # Save image
        with open("/tmp/quick_test.png", "wb") as f:
            f.write(images[0])
        logger.info("Saved to /tmp/quick_test.png")
        return True

    except Exception as e:
        logger.error(f"FAILED: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(quick_test())
    exit(0 if success else 1)
