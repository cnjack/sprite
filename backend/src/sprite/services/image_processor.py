"""Image processing service for sprite sheets."""

import io
import logging

from PIL import Image, ImageColor

from sprite.core.exceptions import ImageProcessingException
from sprite.utils.image_helpers import calculate_sprite_sheet_layout

logger = logging.getLogger(__name__)


class ImageProcessor:
    """Service for processing and manipulating sprite images."""

    async def make_background_transparent(
        self, image_bytes: bytes, background_color: str = "white"
    ) -> bytes:
        """Remove specified background color and make transparent.

        Args:
            image_bytes: Image data as bytes
            background_color: Color name or hex to make transparent

        Returns:
            Processed image bytes with transparent background

        Raises:
            ImageProcessingException: If image processing fails
        """
        try:
            img: Image.Image = Image.open(io.BytesIO(image_bytes))

            # Convert to RGBA if not already
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            # Get the background color
            try:
                bg_rgb = ImageColor.getrgb(background_color)
            except ValueError as e:
                raise ImageProcessingException(
                    f"Invalid background color: {background_color}",
                    details={"color": background_color, "error": str(e)},
                ) from e

            # Make background color transparent using numpy for efficiency
            import numpy as np

            data = np.array(img)
            # Create mask for background pixels (RGB channels match)
            bg_mask = (
                (data[:, :, 0] == bg_rgb[0])
                & (data[:, :, 1] == bg_rgb[1])
                & (data[:, :, 2] == bg_rgb[2])
            )
            # Set alpha channel to 0 for background pixels
            data[bg_mask, 3] = 0

            img = Image.fromarray(data, mode="RGBA")

            # Save to bytes
            output = io.BytesIO()
            img.save(output, format="PNG")
            return output.getvalue()

        except ImageProcessingException:
            raise
        except Exception as e:
            raise ImageProcessingException(
                f"Failed to make background transparent: {str(e)}",
                details={"background_color": background_color},
            ) from e

    async def create_sprite_sheet(
        self,
        images: list[bytes],
        sprite_width: int,
        sprite_height: int,
    ) -> tuple[bytes, dict]:
        """Combine individual images into a sprite sheet.

        Args:
            images: List of image bytes to combine
            sprite_width: Width of each sprite in pixels
            sprite_height: Height of each sprite in pixels

        Returns:
            Tuple of (sprite_sheet_bytes, metadata_dict)

        Raises:
            ImageProcessingException: If sprite sheet creation fails
        """
        try:
            if not images:
                raise ImageProcessingException(
                    "No images provided for sprite sheet creation"
                )

            # Load all images
            pil_images: list[Image.Image] = []
            for img_bytes in images:
                img = Image.open(io.BytesIO(img_bytes))
                # Resize to target size if needed
                if img.size != (sprite_width, sprite_height):
                    img = img.resize(
                        (sprite_width, sprite_height), Image.Resampling.LANCZOS
                    )
                # Ensure RGBA mode
                if img.mode != "RGBA":
                    img = img.convert("RGBA")
                pil_images.append(img)

            # Calculate layout
            columns, rows, total_width, total_height = calculate_sprite_sheet_layout(
                len(pil_images), sprite_width, sprite_height
            )

            # Create sprite sheet
            sprite_sheet = Image.new("RGBA", (total_width, total_height), (0, 0, 0, 0))

            # Place each sprite in the grid
            for idx, img in enumerate(pil_images):
                row = idx // columns
                col = idx % columns
                x = col * sprite_width
                y = row * sprite_height
                sprite_sheet.paste(img, (x, y), img)

            # Save to bytes
            output = io.BytesIO()
            sprite_sheet.save(output, format="PNG")
            sprite_sheet_bytes = output.getvalue()

            # Create metadata
            metadata: dict[str, object] = {
                "format": "RGBA8888",
                "width": total_width,
                "height": total_height,
                "sprite_count": len(images),
                "columns": columns,
                "rows": rows,
                "sprite_width": sprite_width,
                "sprite_height": sprite_height,
            }

            return sprite_sheet_bytes, metadata

        except ImageProcessingException:
            raise
        except Exception as e:
            raise ImageProcessingException(
                f"Failed to create sprite sheet: {str(e)}",
                details={
                    "image_count": len(images),
                    "sprite_width": sprite_width,
                    "sprite_height": sprite_height,
                },
            ) from e

    async def optimize_image(self, image_bytes: bytes, format: str = "PNG") -> bytes:
        """Optimize image for file size.

        Args:
            image_bytes: Image data as bytes
            format: Output format (PNG, JPEG, etc.)

        Returns:
            Optimized image bytes

        Raises:
            ImageProcessingException: If optimization fails
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))

            output = io.BytesIO()
            save_kwargs = {}

            if format.upper() == "PNG":
                save_kwargs["optimize"] = True
            elif format.upper() in ("JPEG", "JPG"):
                if image.mode in ("RGBA", "LA", "P"):
                    # Convert to RGB for JPEG
                    background = Image.new("RGB", image.size, (255, 255, 255))
                    if image.mode == "P":
                        image = image.convert("RGBA")
                    if image.mode == "RGBA":
                        background.paste(image, mask=image.split()[-1])  # type: ignore
                    else:
                        background.paste(image)
                    image = background
                save_kwargs["quality"] = 85
                save_kwargs["optimize"] = True

            image.save(output, format=format, **save_kwargs)
            return output.getvalue()

        except Exception as e:
            raise ImageProcessingException(
                f"Failed to optimize image: {str(e)}", details={"format": format}
            ) from e
