"""Unit tests for QianwenClient including VL model functionality."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from sprite.core.exceptions import QianwenAPIException
from sprite.services.qianwen_client import QianwenClient


class TestQianwenClientInit:
    """Tests for QianwenClient initialization."""

    def test_init_with_defaults(self) -> None:
        """Test initialization with default settings."""
        client = QianwenClient()

        assert client.api_key is not None
        assert client.base_url is not None
        assert client.model is not None
        assert client.vl_api_url is not None
        assert client.vl_model is not None

    def test_init_with_custom_values(self) -> None:
        """Test initialization with custom values."""
        client = QianwenClient(
            api_key="custom_key",
            base_url="https://custom.api.url",
            model="custom/model",
        )

        assert client.api_key == "custom_key"
        assert client.base_url == "https://custom.api.url"
        assert client.model == "custom/model"


class TestGenerateImage:
    """Tests for image generation functionality."""

    @pytest.mark.asyncio
    async def test_generate_image_success(self) -> None:
        """Test successful image generation."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "data": [{"url": "https://example.com/image.png"}]
        }
        mock_response.raise_for_status = MagicMock()

        mock_image_response = MagicMock()
        mock_image_response.content = b"fake_image_bytes"
        mock_image_response.raise_for_status = MagicMock()

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.get = AsyncMock(return_value=mock_image_response)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.generate_image("a cat", "cartoon", 1)

        assert len(result) == 1
        assert result[0] == b"fake_image_bytes"

    @pytest.mark.asyncio
    async def test_generate_image_no_api_key(self) -> None:
        """Test image generation fails without API key."""
        client = QianwenClient()
        client.api_key = ""  # Force empty api_key

        with pytest.raises(QianwenAPIException) as exc_info:
            await client.generate_image("a cat", "cartoon", 1)

        assert "API key not configured" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_generate_image_api_error(self) -> None:
        """Test image generation handles API errors."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = '{"error": "Unauthorized"}'

        http_error = httpx.HTTPStatusError(
            "Unauthorized", request=MagicMock(), response=mock_response
        )

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(side_effect=http_error)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            with pytest.raises(QianwenAPIException) as exc_info:
                await client.generate_image("a cat", "cartoon", 1)

            assert "401" in str(exc_info.value)


class TestAnalyzeImage:
    """Tests for VL model image analysis functionality."""

    @pytest.mark.asyncio
    async def test_analyze_image_success(self, sample_image_bytes: bytes) -> None:
        """Test successful image analysis with VL model."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "This is a red pixel image"}}]
        }
        mock_response.raise_for_status = MagicMock()

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.analyze_image(
                image_bytes=sample_image_bytes,
                prompt="What is this image?",
            )

        assert result == "This is a red pixel image"

    @pytest.mark.asyncio
    async def test_analyze_image_no_api_key(self, sample_image_bytes: bytes) -> None:
        """Test image analysis fails without API key."""
        client = QianwenClient()
        client.api_key = ""  # Force empty api_key

        with pytest.raises(QianwenAPIException) as exc_info:
            await client.analyze_image(sample_image_bytes, "Describe this")

        assert "API key not configured" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_analyze_image_detects_png(self, sample_image_bytes: bytes) -> None:
        """Test that PNG images are correctly detected."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "PNG image detected"}}]
        }
        mock_response.raise_for_status = MagicMock()

        captured_payload: dict = {}

        async def capture_post(_url: str, **kwargs) -> MagicMock:
            captured_payload.update(kwargs.get("json", {}))
            return mock_response

        mock_client = MagicMock()
        mock_client.post = AsyncMock(side_effect=capture_post)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            await client.analyze_image(sample_image_bytes, "Describe this")

        # Verify the image URL contains PNG mime type
        image_url = captured_payload["messages"][0]["content"][0]["image_url"]["url"]
        assert image_url.startswith("data:image/png;base64,")

    @pytest.mark.asyncio
    async def test_analyze_image_detects_jpeg(self, sample_jpeg_bytes: bytes) -> None:
        """Test that JPEG images are correctly detected."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "JPEG image detected"}}]
        }
        mock_response.raise_for_status = MagicMock()

        captured_payload: dict = {}

        async def capture_post(_url: str, **kwargs) -> MagicMock:
            captured_payload.update(kwargs.get("json", {}))
            return mock_response

        mock_client = MagicMock()
        mock_client.post = AsyncMock(side_effect=capture_post)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            await client.analyze_image(sample_jpeg_bytes, "Describe this")

        # Verify the image URL contains JPEG mime type
        image_url = captured_payload["messages"][0]["content"][0]["image_url"]["url"]
        assert image_url.startswith("data:image/jpeg;base64,")

    @pytest.mark.asyncio
    async def test_analyze_image_empty_response(
        self, sample_image_bytes: bytes
    ) -> None:
        """Test image analysis handles empty API response."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {"choices": []}
        mock_response.raise_for_status = MagicMock()

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            with pytest.raises(QianwenAPIException) as exc_info:
                await client.analyze_image(sample_image_bytes, "Describe this")

            assert "No response from VL model" in str(exc_info.value)


class TestAnalyzeImageUrl:
    """Tests for VL model URL-based image analysis."""

    @pytest.mark.asyncio
    async def test_analyze_image_url_success(self) -> None:
        """Test successful URL-based image analysis."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "This is a placeholder image"}}]
        }
        mock_response.raise_for_status = MagicMock()

        captured_payload: dict = {}

        async def capture_post(_url: str, **kwargs) -> MagicMock:
            captured_payload.update(kwargs.get("json", {}))
            return mock_response

        mock_client = MagicMock()
        mock_client.post = AsyncMock(side_effect=capture_post)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.analyze_image_url(
                image_url="https://example.com/image.png",
                prompt="Describe this",
            )

        assert result == "This is a placeholder image"

        # Verify the payload structure
        assert captured_payload["model"] == client.vl_model
        assert captured_payload["messages"][0]["content"][0]["type"] == "image_url"
        assert (
            captured_payload["messages"][0]["content"][0]["image_url"]["url"]
            == "https://example.com/image.png"
        )

    @pytest.mark.asyncio
    async def test_analyze_image_url_with_different_detail_levels(self) -> None:
        """Test URL analysis with different detail levels."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Analysis result"}}]
        }
        mock_response.raise_for_status = MagicMock()

        def make_capture_post(payload_dict: dict, resp: MagicMock):
            async def capture_post(_url: str, **kwargs) -> MagicMock:
                payload_dict.update(kwargs.get("json", {}))
                return resp

            return capture_post

        for detail in ["low", "high", "auto"]:
            captured_payload: dict = {}

            mock_client = MagicMock()
            mock_client.post = AsyncMock(
                side_effect=make_capture_post(captured_payload, mock_response)
            )

            with patch(
                "sprite.services.qianwen_client.httpx.AsyncClient"
            ) as mock_async_client:
                mock_async_client.return_value.__aenter__.return_value = mock_client

                await client.analyze_image_url(
                    image_url="https://example.com/image.png",
                    prompt="Describe",
                    detail=detail,
                )

            assert (
                captured_payload["messages"][0]["content"][0]["image_url"]["detail"]
                == detail
            )


class TestHealthCheck:
    """Tests for health check functionality."""

    @pytest.mark.asyncio
    async def test_health_check_success(self) -> None:
        """Test successful health check."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.status_code = 200

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.health_check()

        assert result is True

    @pytest.mark.asyncio
    async def test_health_check_no_api_key(self) -> None:
        """Test health check fails without API key."""
        client = QianwenClient()
        client.api_key = ""  # Force empty api_key

        result = await client.health_check()

        assert result is False

    @pytest.mark.asyncio
    async def test_health_check_server_error(self) -> None:
        """Test health check handles server errors."""
        client = QianwenClient(api_key="test_key")

        mock_response = MagicMock()
        mock_response.status_code = 500

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.health_check()

        assert result is False

    @pytest.mark.asyncio
    async def test_health_check_connection_error(self) -> None:
        """Test health check handles connection errors."""
        client = QianwenClient(api_key="test_key")

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(
            side_effect=httpx.RequestError("Connection failed")
        )

        with patch(
            "sprite.services.qianwen_client.httpx.AsyncClient"
        ) as mock_async_client:
            mock_async_client.return_value.__aenter__.return_value = mock_client

            result = await client.health_check()

        assert result is False
