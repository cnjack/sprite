#!/usr/bin/env python
"""Test script to verify image generation API integration.

Tests:
1. Health check
2. Text-to-image generation with seed
3. Multi-frame generation with image-to-image
4. Retry mechanism
"""

import asyncio
import logging
import os
from pathlib import Path

from sprite.services.image_client import ImageGenerationClient
from sprite.core.exceptions import QianwenAPIException
from sprite.core.config import settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def test_health_check(client: ImageGenerationClient) -> bool:
    """Test API health check."""
    logger.info("\n" + "=" * 50)
    logger.info("1. Testing health check...")
    logger.info("=" * 50)

    is_healthy = await client.health_check()
    logger.info(f"   Health check result: {is_healthy}")

    if is_healthy:
        logger.info("   ✓ Health check passed")
    else:
        logger.warning("   ✗ Health check failed (API may be down or key invalid)")

    return is_healthy


async def test_text_to_image(client: ImageGenerationClient) -> bool:
    """Test basic text-to-image generation with seed."""
    logger.info("\n" + "=" * 50)
    logger.info("2. Testing text-to-image generation with seed...")
    logger.info("=" * 50)

    try:
        logger.info("   Generating 1 image with fixed seed=42")
        logger.info(f"   Prompt: 'A simple red circle on white background'")
        logger.info(f"   Style: 'pixel-art'")

        images = await client.generate_images(
            prompt="A simple red circle on white background",
            style="pixel-art",
            count=1,
            use_seed=True,
            seed=42,
            use_image_to_image=False,
        )

        logger.info(f"   ✓ Successfully generated {len(images)} images")
        logger.info(f"   Image size: {len(images[0])} bytes")

        # Save test image
        output_dir = Path("/tmp/sprite_test")
        output_dir.mkdir(exist_ok=True)

        test_image_path = output_dir / "test_t2i_seed42.png"
        with open(test_image_path, "wb") as f:
            f.write(images[0])
        logger.info(f"   Saved to: {test_image_path}")

        return True

    except QianwenAPIException as e:
        logger.error(f"   ✗ API Error: {e.message}")
        if e.details:
            logger.error(f"      Details: {e.details}")
        return False
    except Exception as e:
        logger.error(f"   ✗ Unexpected error: {e}")
        return False


async def test_multi_frame_with_seed(client: ImageGenerationClient) -> bool:
    """Test multi-frame generation with seed consistency."""
    logger.info("\n" + "=" * 50)
    logger.info("3. Testing multi-frame generation with seed...")
    logger.info("=" * 50)

    try:
        logger.info("   Generating 3 images with same seed (should be similar)")
        logger.info(f"   Prompt: 'A cute pixel art wizard character'")
        logger.info(f"   Style: 'pixel-art'")
        logger.info(f"   Seed: 12345")

        images = await client.generate_images(
            prompt="A cute pixel art wizard character",
            style="pixel-art",
            count=3,
            use_seed=True,
            seed=12345,
            use_image_to_image=False,  # Pure text-to-image with derived seeds
        )

        logger.info(f"   ✓ Successfully generated {len(images)} images")

        # Save all images
        output_dir = Path("/tmp/sprite_test")
        output_dir.mkdir(exist_ok=True)

        for i, img in enumerate(images):
            path = output_dir / f"test_multi_frame_{i}.png"
            with open(path, "wb") as f:
                f.write(img)
            logger.info(f"   Saved frame {i}: {path} ({len(img)} bytes)")

        return True

    except QianwenAPIException as e:
        logger.error(f"   ✗ API Error: {e.message}")
        if e.details:
            logger.error(f"      Details: {e.details}")
        return False
    except Exception as e:
        logger.error(f"   ✗ Unexpected error: {e}")
        return False


async def test_image_to_image(client: ImageGenerationClient) -> bool:
    """Test image-to-image generation for frame consistency."""
    logger.info("\n" + "=" * 50)
    logger.info("4. Testing image-to-image generation...")
    logger.info("=" * 50)

    try:
        logger.info("   Generating 4 frames with image-to-image for consistency")
        logger.info(f"   Prompt: 'A running knight character animation frame'")
        logger.info(f"   Style: 'pixel-art'")
        logger.info(f"   Image-to-image strength: {settings.image_to_image_strength}")

        images = await client.generate_images(
            prompt="A running knight character animation frame",
            style="pixel-art",
            count=4,
            use_seed=True,
            seed=99999,
            use_image_to_image=True,  # Enable image-to-image
        )

        logger.info(f"   ✓ Successfully generated {len(images)} images")

        # Save all images
        output_dir = Path("/tmp/sprite_test")
        output_dir.mkdir(exist_ok=True)

        for i, img in enumerate(images):
            path = output_dir / f"test_i2i_frame_{i}.png"
            with open(path, "wb") as f:
                f.write(img)
            logger.info(f"   Saved frame {i}: {path} ({len(img)} bytes)")

        return True

    except QianwenAPIException as e:
        logger.error(f"   ✗ API Error: {e.message}")
        if e.details:
            logger.error(f"      Details: {e.details}")
        return False
    except Exception as e:
        logger.error(f"   ✗ Unexpected error: {e}")
        return False


async def test_config_override(client: ImageGenerationClient) -> bool:
    """Test with custom image-to-image strength."""
    logger.info("\n" + "=" * 50)
    logger.info("5. Testing custom strength override...")
    logger.info("=" * 50)

    try:
        original_strength = settings.image_to_image_strength
        settings.image_to_image_strength = 0.5  # Lower strength = more similar

        logger.info(f"   Overridden strength: 0.5 (more similar to reference)")
        logger.info("   Generating 2 frames...")

        images = await client.generate_images(
            prompt="A jumping slime monster",
            style="cartoon",
            count=2,
            use_seed=True,
            seed=77777,
            use_image_to_image=True,
        )

        settings.image_to_image_strength = original_strength  # Restore

        logger.info(f"   ✓ Successfully generated {len(images)} images")

        # Save all images
        output_dir = Path("/tmp/sprite_test")
        output_dir.mkdir(exist_ok=True)

        for i, img in enumerate(images):
            path = output_dir / f"test_strength_override_{i}.png"
            with open(path, "wb") as f:
                f.write(img)
            logger.info(f"   Saved frame {i}: {path} ({len(img)} bytes)")

        return True

    except QianwenAPIException as e:
        logger.error(f"   ✗ API Error: {e.message}")
        if e.details:
            logger.error(f"      Details: {e.details}")
        settings.image_to_image_strength = original_strength  # Ensure restore
        return False
    except Exception as e:
        logger.error(f"   ✗ Unexpected error: {e}")
        settings.image_to_image_strength = original_strength  # Ensure restore
        return False


async def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("  Image Generation API Test Suite")
    logger.info("=" * 60)

    # Display configuration
    logger.info(f"\nConfiguration:")
    logger.info(f"  Provider: {settings.image_provider}")
    logger.info(f"  API URL: {settings.effective_image_api_url}")
    logger.info(f"  Model: {settings.effective_image_model}")
    logger.info(f"  Response Format: {settings.image_response_format}")
    logger.info(f"  Fixed Seed: {settings.use_fixed_seed} (default: {settings.default_seed})")
    logger.info(f"  Image-to-Image: strength={settings.image_to_image_strength}")
    logger.info(f"  Retry: max_attempts={settings.retry_max_attempts}")

    # Check API key
    api_key = settings.effective_image_api_key
    if not api_key:
        logger.error("\n✗ API key not configured!")
        logger.error("  Please set SPRITE_XINFERENCE_API_KEY or SPRITE_SILICONFLOW_API_KEY")
        return False

    logger.info(f"  API Key: {api_key[:20]}...")

    # Create client
    client = ImageGenerationClient()

    # Run tests
    results = {}

    results["health_check"] = await test_health_check(client)

    # Only run other tests if health check passes or we want to try anyway
    results["text_to_image"] = await test_text_to_image(client)
    results["multi_frame_seed"] = await test_multi_frame_with_seed(client)
    results["image_to_image"] = await test_image_to_image(client)
    results["config_override"] = await test_config_override(client)

    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("  Test Summary")
    logger.info("=" * 60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"  {test_name}: {status}")

    logger.info(f"\n  Total: {passed}/{total} tests passed")

    if passed == total:
        logger.info("\n  All tests passed!")
        return True
    else:
        logger.warning(f"\n  {total - passed} test(s) failed")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
