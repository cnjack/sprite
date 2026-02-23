"""Tests for the image processor service."""

import io

import pytest
from PIL import Image

from sprite.core.exceptions import ImageProcessingException
from sprite.services.image_processor import ImageProcessor


@pytest.fixture
def image_processor():
    """Create an ImageProcessor instance."""
    return ImageProcessor()


@pytest.fixture
def sample_png_bytes():
    """Create sample PNG image bytes."""
    img = Image.new("RGB", (64, 64), color="white")
    output = io.BytesIO()
    img.save(output, format="PNG")
    return output.getvalue()


@pytest.fixture
def sample_png_with_transparency():
    """Create sample PNG with alpha channel."""
    img = Image.new("RGBA", (64, 64), color=(255, 0, 0, 255))
    output = io.BytesIO()
    img.save(output, format="PNG")
    return output.getvalue()


@pytest.fixture
def sample_jpeg_bytes():
    """Create sample JPEG image bytes."""
    img = Image.new("RGB", (64, 64), color="blue")
    output = io.BytesIO()
    img.save(output, format="JPEG")
    return output.getvalue()


class TestBackgroundTransparency:
    """Tests for background transparency functionality."""

    @pytest.mark.asyncio
    async def test_make_background_transparent_white(self, image_processor):
        """Test making white background transparent."""
        # Create white background image
        img = Image.new("RGB", (64, 64), color="white")
        output = io.BytesIO()
        img.save(output, format="PNG")
        image_bytes = output.getvalue()

        result = await image_processor.make_background_transparent(
            image_bytes, "white"
        )

        # Verify result is valid PNG
        result_img = Image.open(io.BytesIO(result))
        assert result_img.mode == "RGBA"
        assert result_img.size == (64, 64)

    @pytest.mark.asyncio
    async def test_make_background_transparent_rgb_to_rgba(
        self, image_processor, sample_png_bytes
    ):
        """Test converting RGB to RGBA for transparency."""
        result = await image_processor.make_background_transparent(
            sample_png_bytes, "white"
        )

        result_img = Image.open(io.BytesIO(result))
        assert result_img.mode == "RGBA"

    @pytest.mark.asyncio
    async def test_make_background_transparent_rgba_input(
        self, image_processor, sample_png_with_transparency
    ):
        """Test with already RGBA image."""
        result = await image_processor.make_background_transparent(
            sample_png_with_transparency, "red"
        )

        result_img = Image.open(io.BytesIO(result))
        assert result_img.mode == "RGBA"
        assert result_img.size == (64, 64)

    @pytest.mark.asyncio
    async def test_make_background_transparent_hex_color(self, image_processor):
        """Test with hex color code."""
        img = Image.new("RGB", (64, 64), color=(255, 0, 0))
        output = io.BytesIO()
        img.save(output, format="PNG")
        image_bytes = output.getvalue()

        result = await image_processor.make_background_transparent(
            image_bytes, "#FF0000"
        )

        result_img = Image.open(io.BytesIO(result))
        assert result_img.mode == "RGBA"

    @pytest.mark.asyncio
    async def test_make_background_transparent_invalid_color(
        self, image_processor, sample_png_bytes
    ):
        """Test with invalid color raises exception."""
        with pytest.raises(ImageProcessingException) as exc_info:
            await image_processor.make_background_transparent(
                sample_png_bytes, "invalid_color_name_123"
            )

        assert "Invalid background color" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_make_background_transparent_preserves_content(
        self, image_processor
    ):
        """Test that non-background pixels are preserved."""
        # Create image with colored rectangle
        img = Image.new("RGB", (64, 64), color="white")
        from PIL import ImageDraw

        draw = ImageDraw.Draw(img)
        draw.rectangle([10, 10, 54, 54], fill="red")

        output = io.BytesIO()
        img.save(output, format="PNG")
        image_bytes = output.getvalue()

        result = await image_processor.make_background_transparent(
            image_bytes, "white"
        )

        result_img = Image.open(io.BytesIO(result))
        # Check center pixel is still red
        center_pixel = result_img.getpixel((32, 32))
        assert center_pixel[0] == 255  # Red channel
        assert center_pixel[1] == 0  # Green channel
        assert center_pixel[2] == 0  # Blue channel


class TestSpriteSheetCreation:
    """Tests for sprite sheet creation."""

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_single_image(self, image_processor):
        """Test creating sprite sheet with single image."""
        images = [create_test_image(32, 32)]

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            images, 32, 32
        )

        assert isinstance(result_bytes, bytes)
        assert metadata["sprite_count"] == 1
        assert metadata["width"] == 32
        assert metadata["height"] == 32
        assert metadata["columns"] == 1
        assert metadata["rows"] == 1

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_multiple_images(self, image_processor):
        """Test creating sprite sheet with multiple images."""
        images = [create_test_image(32, 32, color=(i * 10, 0, 0)) for i in range(4)]

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            images, 32, 32
        )

        assert metadata["sprite_count"] == 4
        assert metadata["width"] == 64
        assert metadata["height"] == 64
        assert metadata["columns"] == 2
        assert metadata["rows"] == 2

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_resizes_images(self, image_processor):
        """Test that images are resized to target dimensions."""
        # Create larger image
        img = Image.new("RGB", (128, 128), color="blue")
        output = io.BytesIO()
        img.save(output, format="PNG")
        large_image = output.getvalue()

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            [large_image], 32, 32
        )

        result_img = Image.open(io.BytesIO(result_bytes))
        assert result_img.size == (32, 32)

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_converts_to_rgba(self, image_processor):
        """Test that images are converted to RGBA mode."""
        # Create RGB image
        img = Image.new("RGB", (32, 32), color="green")
        output = io.BytesIO()
        img.save(output, format="PNG")
        rgb_image = output.getvalue()

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            [rgb_image], 32, 32
        )

        result_img = Image.open(io.BytesIO(result_bytes))
        assert result_img.mode == "RGBA"

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_empty_list_raises_error(
        self, image_processor
    ):
        """Test that empty image list raises exception."""
        with pytest.raises(ImageProcessingException) as exc_info:
            await image_processor.create_sprite_sheet([], 32, 32)

        assert "No images provided" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_metadata(self, image_processor):
        """Test sprite sheet metadata is correct."""
        images = [create_test_image(64, 64) for _ in range(9)]

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            images, 64, 64
        )

        assert metadata["format"] == "RGBA8888"
        assert metadata["sprite_width"] == 64
        assert metadata["sprite_height"] == 64
        assert metadata["columns"] == 3
        assert metadata["rows"] == 3
        assert metadata["width"] == 192
        assert metadata["height"] == 192

    @pytest.mark.asyncio
    async def test_create_sprite_sheet_valid_png(self, image_processor):
        """Test that result is valid PNG."""
        images = [create_test_image(32, 32)]

        result_bytes, _ = await image_processor.create_sprite_sheet(images, 32, 32)

        # Verify PNG signature
        assert result_bytes[:8] == b"\x89PNG\r\n\x1a\n"

        # Verify can be opened by PIL
        result_img = Image.open(io.BytesIO(result_bytes))
        assert result_img.format == "PNG"


class TestImageOptimization:
    """Tests for image optimization."""

    @pytest.mark.asyncio
    async def test_optimize_image_png(self, image_processor, sample_png_bytes):
        """Test PNG optimization."""
        result = await image_processor.optimize_image(sample_png_bytes, "PNG")

        # Verify result is valid PNG
        result_img = Image.open(io.BytesIO(result))
        assert result_img.format == "PNG"

    @pytest.mark.asyncio
    async def test_optimize_image_jpeg(self, image_processor, sample_jpeg_bytes):
        """Test JPEG optimization."""
        result = await image_processor.optimize_image(sample_jpeg_bytes, "JPEG")

        # Verify result is valid JPEG
        result_img = Image.open(io.BytesIO(result))
        assert result_img.format == "JPEG"

    @pytest.mark.asyncio
    async def test_optimize_image_rgba_to_jpeg(self, image_processor):
        """Test converting RGBA to JPEG (requires background)."""
        # Create RGBA image
        img = Image.new("RGBA", (64, 64), color=(255, 0, 0, 128))
        output = io.BytesIO()
        img.save(output, format="PNG")
        rgba_image = output.getvalue()

        result = await image_processor.optimize_image(rgba_image, "JPEG")

        # Verify result is RGB JPEG
        result_img = Image.open(io.BytesIO(result))
        assert result_img.format == "JPEG"
        assert result_img.mode == "RGB"

    @pytest.mark.asyncio
    async def test_optimize_image_palette_to_jpeg(self, image_processor):
        """Test converting palette mode to JPEG."""
        # Create palette image
        img = Image.new("P", (64, 64))
        output = io.BytesIO()
        img.save(output, format="PNG")
        palette_image = output.getvalue()

        result = await image_processor.optimize_image(palette_image, "JPEG")

        # Verify result is RGB JPEG
        result_img = Image.open(io.BytesIO(result))
        assert result_img.format == "JPEG"
        assert result_img.mode == "RGB"

    @pytest.mark.asyncio
    async def test_optimize_image_invalid_format(self, image_processor, sample_png_bytes):
        """Test optimization with unsupported format raises exception."""
        with pytest.raises(ImageProcessingException):
            await image_processor.optimize_image(sample_png_bytes, "INVALID_FORMAT")

    @pytest.mark.asyncio
    async def test_optimize_image_corrupted_data(self, image_processor):
        """Test optimization with corrupted image data raises exception."""
        corrupted_bytes = b"not a real image"

        with pytest.raises(ImageProcessingException):
            await image_processor.optimize_image(corrupted_bytes, "PNG")


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.mark.asyncio
    async def test_transparency_with_corrupted_image(self, image_processor):
        """Test transparency with corrupted image raises exception."""
        corrupted_bytes = b"not a real png image"

        with pytest.raises(ImageProcessingException):
            await image_processor.make_background_transparent(
                corrupted_bytes, "white"
            )

    @pytest.mark.asyncio
    async def test_sprite_sheet_with_corrupted_image(self, image_processor):
        """Test sprite sheet with corrupted image raises exception."""
        corrupted_bytes = b"corrupted"
        valid_image = create_test_image(32, 32)

        with pytest.raises(ImageProcessingException):
            await image_processor.create_sprite_sheet(
                [valid_image, corrupted_bytes], 32, 32
            )

    @pytest.mark.asyncio
    async def test_very_large_sprite_count(self, image_processor):
        """Test sprite sheet with many images."""
        images = [create_test_image(16, 16) for _ in range(100)]

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            images, 16, 16
        )

        assert metadata["sprite_count"] == 100
        assert result_bytes is not None

    @pytest.mark.asyncio
    async def test_non_square_layout(self, image_processor):
        """Test sprite sheet with non-square layout."""
        # 7 images should create 3x3 grid (with 2 empty spots)
        images = [create_test_image(32, 32) for _ in range(7)]

        result_bytes, metadata = await image_processor.create_sprite_sheet(
            images, 32, 32
        )

        assert metadata["sprite_count"] == 7
        # Should be 3 columns (ceil(sqrt(7)))
        assert metadata["columns"] == 3
        assert metadata["rows"] == 3


def create_test_image(width: int, height: int, color=(255, 255, 255)) -> bytes:
    """Helper function to create test image bytes."""
    img = Image.new("RGB", (width, height), color=color)
    output = io.BytesIO()
    img.save(output, format="PNG")
    return output.getvalue()
