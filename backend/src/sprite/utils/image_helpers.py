"""Image utility functions."""

import math


def calculate_sprite_sheet_layout(
    sprite_count: int, sprite_width: int, sprite_height: int
) -> tuple[int, int, int, int]:
    """Calculate optimal sprite sheet grid layout.

    Args:
        sprite_count: Number of sprites to arrange
        sprite_width: Width of each sprite in pixels
        sprite_height: Height of each sprite in pixels

    Returns:
        Tuple of (columns, rows, total_width, total_height)
    """
    if sprite_count == 0:
        return 0, 0, 0, 0

    # Calculate columns to make sprite sheet roughly square
    columns = math.ceil(math.sqrt(sprite_count))
    rows = math.ceil(sprite_count / columns)

    total_width = columns * sprite_width
    total_height = rows * sprite_height

    return columns, rows, total_width, total_height
