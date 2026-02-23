"""Shared test fixtures and configuration."""

import os
import shutil
from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock

import pytest

from sprite.core.config import Settings


@pytest.fixture
def test_settings() -> Settings:
    """Create test settings with safe defaults."""
    return Settings(
        api_host="0.0.0.0",
        api_port=8000,
        api_version="0.1.0-test",
        siliconflow_api_key="test_api_key_12345",
        siliconflow_api_url="https://api.siliconflow.cn/v1/images/generations",
        siliconflow_image_model="Qwen/Qwen-Image",
        siliconflow_vl_api_url="https://api.siliconflow.cn/v1/chat/completions",
        siliconflow_vl_model="Pro/moonshotai/Kimi-K2.5",
        storage_type="local",
        storage_path="./test_data",
        max_sprite_count=256,
        max_image_size=2048,
        default_timeout=30,
    )


@pytest.fixture
def mock_qianwen_client() -> MagicMock:
    """Create a mock QianwenClient for testing."""
    client = MagicMock()
    client.generate_image = AsyncMock(return_value=[b"fake_image_bytes"])
    client.analyze_image = AsyncMock(return_value="This is a test image analysis")
    client.analyze_image_url = AsyncMock(return_value="This is a test URL analysis")
    client.health_check = AsyncMock(return_value=True)
    return client


@pytest.fixture
def mock_image_processor() -> MagicMock:
    """Create a mock ImageProcessor for testing."""
    processor = MagicMock()
    processor.make_background_transparent = AsyncMock(
        return_value=b"transparent_image_bytes"
    )
    processor.create_sprite_sheet = AsyncMock(
        return_value=(
            b"sprite_sheet_bytes",
            {
                "width": 128,
                "height": 128,
                "columns": 4,
                "rows": 4,
                "sprite_count": 16,
                "sprite_width": 32,
                "sprite_height": 32,
            },
        )
    )
    return processor


@pytest.fixture
def sample_image_bytes() -> bytes:
    """Create a sample PNG image for testing."""
    # 1x1 red PNG image in bytes
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
        b"\x00\x00\x00\x03\x00\x01\x00\x00\x00\x00IEND\xaeB`\x82"
    )


@pytest.fixture
def sample_jpeg_bytes() -> bytes:
    """Create sample JPEG image bytes for testing."""
    # Minimal JPEG header for testing image type detection
    return b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"


@pytest.fixture
def temp_storage_dir(test_settings: Settings) -> Generator[str, None, None]:
    """Create a temporary storage directory for tests."""
    storage_path = test_settings.storage_path
    os.makedirs(storage_path, exist_ok=True)
    yield storage_path
    # Cleanup
    if os.path.exists(storage_path):
        shutil.rmtree(storage_path, ignore_errors=True)


# Pytest configuration
def pytest_configure(config: pytest.Config) -> None:
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "e2e: mark test as end-to-end test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
