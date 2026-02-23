"""End-to-end tests for Vision Language (VL) Model integration."""

import os

import pytest

from sprite.services.qianwen_client import QianwenClient

# Skip e2e tests if API key is not configured
pytestmark = pytest.mark.skipif(
    not os.getenv("SPRITE_SILICONFLOW_API_KEY"),
    reason="SPRITE_SILICONFLOW_API_KEY not configured",
)


@pytest.fixture
def vl_client() -> QianwenClient:
    """Create a QianwenClient configured for VL model testing."""
    return QianwenClient()


@pytest.mark.e2e
@pytest.mark.asyncio
class TestVLModelE2E:
    """End-to-end tests for VL model image analysis."""

    async def test_analyze_image_with_bytes(
        self, vl_client: QianwenClient, sample_image_bytes: bytes
    ) -> None:
        """Test analyzing an image using bytes with real VL model."""
        result = await vl_client.analyze_image(
            image_bytes=sample_image_bytes,
            prompt="What do you see in this image?",
            detail="low",
        )

        assert isinstance(result, str)
        assert len(result) > 0

    async def test_analyze_image_url(self, vl_client: QianwenClient) -> None:
        """Test analyzing an image from URL with real VL model."""
        # Use a publicly available test image
        test_image_url = "https://via.placeholder.com/150"

        result = await vl_client.analyze_image_url(
            image_url=test_image_url,
            prompt="Describe this image briefly",
            detail="low",
        )

        assert isinstance(result, str)
        assert len(result) > 0

    async def test_vl_model_different_prompts(
        self, vl_client: QianwenClient, sample_image_bytes: bytes
    ) -> None:
        """Test VL model with different types of prompts."""
        prompts = [
            "Describe this image",
            "What colors are in this image?",
            "Is this a photograph or illustration?",
        ]

        for prompt in prompts:
            result = await vl_client.analyze_image(
                image_bytes=sample_image_bytes,
                prompt=prompt,
                detail="low",
            )
            assert isinstance(result, str)
            assert len(result) > 0

    async def test_vl_model_detail_levels(
        self, vl_client: QianwenClient, sample_image_bytes: bytes
    ) -> None:
        """Test VL model with different detail levels."""
        for detail in ["low", "high", "auto"]:
            result = await vl_client.analyze_image(
                image_bytes=sample_image_bytes,
                prompt="What is this?",
                detail=detail,
            )
            assert isinstance(result, str)

    async def test_vl_model_health_check(self, vl_client: QianwenClient) -> None:
        """Test that VL model API is accessible."""
        result = await vl_client.health_check()
        assert result is True
