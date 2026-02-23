"""Tests for the code generator service."""

import pytest

from sprite.models.requests import SpriteMetadata
from sprite.services.code_generator import CodeGenerator


@pytest.fixture
def code_generator():
    """Create a CodeGenerator instance."""
    return CodeGenerator()


@pytest.fixture
def sample_metadata():
    """Create sample sprite metadata."""
    return SpriteMetadata(
        format="RGBA8888",
        width=256,
        height=256,
        sprite_count=16,
    )


@pytest.fixture
def sample_frames():
    """Create sample frame definitions."""
    return [
        {
            "filename": "sprite_0.png",
            "frame": {"x": 0, "y": 0, "w": 64, "h": 64},
        },
        {
            "filename": "sprite_1.png",
            "frame": {"x": 64, "y": 0, "w": 64, "h": 64},
        },
    ]


class TestJSONGeneration:
    """Tests for JSON metadata generation."""

    @pytest.mark.asyncio
    async def test_generate_json_metadata_success(
        self, code_generator, sample_metadata, sample_frames
    ):
        """Test successful JSON metadata generation."""
        result = await code_generator.generate_json_metadata(
            sample_metadata, sample_frames
        )

        assert "frames" in result
        assert "meta" in result
        assert result["frames"] == sample_frames
        assert result["meta"]["app"] == "sprite-generator"
        assert result["meta"]["version"] == "0.1.0"
        assert result["meta"]["image"] == "sprite_sheet.png"
        assert result["meta"]["format"] == "RGBA8888"
        assert result["meta"]["size"]["w"] == 256
        assert result["meta"]["size"]["h"] == 256
        assert result["meta"]["scale"] == "1"

    @pytest.mark.asyncio
    async def test_generate_json_metadata_empty_frames(
        self, code_generator, sample_metadata
    ):
        """Test JSON generation with empty frames list."""
        result = await code_generator.generate_json_metadata(sample_metadata, [])

        assert result["frames"] == []
        assert "meta" in result

    @pytest.mark.asyncio
    async def test_generate_json_metadata_single_frame(self, code_generator):
        """Test JSON generation with single frame."""
        metadata = SpriteMetadata(
            format="RGBA8888", width=64, height=64, sprite_count=1
        )
        frames = [{"filename": "sprite_0.png", "frame": {"x": 0, "y": 0, "w": 64, "h": 64}}]

        result = await code_generator.generate_json_metadata(metadata, frames)

        assert len(result["frames"]) == 1
        assert result["meta"]["size"]["w"] == 64
        assert result["meta"]["size"]["h"] == 64


class TestGoCodeGeneration:
    """Tests for Go code generation."""

    @pytest.mark.asyncio
    async def test_generate_go_code_success(self, code_generator, sample_metadata):
        """Test successful Go code generation."""
        result = await code_generator.generate_go_code(sample_metadata)

        assert "package sprites" in result
        assert "SpriteWidth = 256" in result
        assert "SpriteHeight = 256" in result
        assert "SpriteCount = 16" in result
        assert 'Format = "RGBA8888"' in result
        assert "type SpriteSheet struct" in result
        assert "func GetSpriteSheet()" in result

    @pytest.mark.asyncio
    async def test_generate_go_code_structure(self, code_generator, sample_metadata):
        """Test Go code has correct structure."""
        result = await code_generator.generate_go_code(sample_metadata)

        # Check struct fields
        assert "Width       int" in result
        assert "Height      int" in result
        assert "SpriteCount int" in result
        assert "Format      string" in result

    @pytest.mark.asyncio
    async def test_generate_go_code_small_sprites(self, code_generator):
        """Test Go code generation with small sprite dimensions."""
        metadata = SpriteMetadata(
            format="RGBA8888", width=16, height=16, sprite_count=1
        )
        result = await code_generator.generate_go_code(metadata)

        assert "SpriteWidth = 16" in result
        assert "SpriteHeight = 16" in result
        assert "SpriteCount = 1" in result


class TestCppCodeGeneration:
    """Tests for C++ code generation."""

    @pytest.mark.asyncio
    async def test_generate_cpp_code_success(self, code_generator, sample_metadata):
        """Test successful C++ code generation."""
        result = await code_generator.generate_cpp_code(sample_metadata)

        assert "#pragma once" in result
        assert "#include <cstddef>" in result
        assert "namespace sprites" in result
        assert "constexpr int SPRITE_WIDTH = 256" in result
        assert "constexpr int SPRITE_HEIGHT = 256" in result
        assert "constexpr int SPRITE_COUNT = 16" in result
        assert 'constexpr const char* FORMAT = "RGBA8888"' in result

    @pytest.mark.asyncio
    async def test_generate_cpp_code_struct(self, code_generator, sample_metadata):
        """Test C++ code has correct struct definition."""
        result = await code_generator.generate_cpp_code(sample_metadata)

        assert "struct SpriteSheet" in result
        assert "int width" in result
        assert "int height" in result
        assert "int spriteCount" in result
        assert "const char* format" in result

    @pytest.mark.asyncio
    async def test_generate_cpp_code_function(self, code_generator, sample_metadata):
        """Test C++ code has correct function."""
        result = await code_generator.generate_cpp_code(sample_metadata)

        assert "constexpr SpriteSheet getSpriteSheet()" in result
        assert "return {" in result


class TestGodotCodeGeneration:
    """Tests for Godot code generation."""

    @pytest.mark.asyncio
    async def test_generate_godot_code_success(self, code_generator, sample_metadata):
        """Test successful Godot code generation."""
        result = await code_generator.generate_godot_code(sample_metadata)

        assert "extends Sprite2D" in result
        assert "class_name SpriteSheet" in result
        assert "const SPRITE_WIDTH = 256" in result
        assert "const SPRITE_HEIGHT = 256" in result
        assert "const SPRITE_COUNT = 16" in result
        assert 'const FORMAT = "RGBA8888"' in result

    @pytest.mark.asyncio
    async def test_generate_godot_code_function(self, code_generator, sample_metadata):
        """Test Godot code has metadata function."""
        result = await code_generator.generate_godot_code(sample_metadata)

        assert "static func get_metadata() -> Dictionary:" in result
        assert '"width": SPRITE_WIDTH' in result
        assert '"height": SPRITE_HEIGHT' in result
        assert '"sprite_count": SPRITE_COUNT' in result
        assert '"format": FORMAT' in result


class TestUnityCodeGeneration:
    """Tests for Unity C# code generation."""

    @pytest.mark.asyncio
    async def test_generate_unity_code_success(self, code_generator, sample_metadata):
        """Test successful Unity code generation."""
        result = await code_generator.generate_unity_code(sample_metadata)

        assert "using UnityEngine" in result
        assert "public class SpriteSheet : MonoBehaviour" in result
        assert "public const int SpriteWidth = 256" in result
        assert "public const int SpriteHeight = 256" in result
        assert "public const int SpriteCount = 16" in result
        assert 'public const string Format = "RGBA8888"' in result

    @pytest.mark.asyncio
    async def test_generate_unity_code_struct(self, code_generator, sample_metadata):
        """Test Unity code has metadata struct."""
        result = await code_generator.generate_unity_code(sample_metadata)

        assert "public struct SpriteSheetMetadata" in result
        assert "public int Width" in result
        assert "public int Height" in result
        assert "public int SpriteCount" in result
        assert "public string Format" in result

    @pytest.mark.asyncio
    async def test_generate_unity_code_function(self, code_generator, sample_metadata):
        """Test Unity code has GetMetadata function."""
        result = await code_generator.generate_unity_code(sample_metadata)

        assert "public static SpriteSheetMetadata GetMetadata()" in result
        assert "return new SpriteSheetMetadata" in result


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.mark.asyncio
    async def test_large_sprite_count(self, code_generator):
        """Test code generation with large sprite count."""
        metadata = SpriteMetadata(
            format="RGBA8888", width=32, height=32, sprite_count=256
        )

        go_code = await code_generator.generate_go_code(metadata)
        assert "SpriteCount = 256" in go_code

        cpp_code = await code_generator.generate_cpp_code(metadata)
        assert "SPRITE_COUNT = 256" in cpp_code

    @pytest.mark.asyncio
    async def test_different_format(self, code_generator):
        """Test code generation with different pixel format."""
        metadata = SpriteMetadata(
            format="RGB888", width=64, height=64, sprite_count=4
        )

        go_code = await code_generator.generate_go_code(metadata)
        assert 'Format = "RGB888"' in go_code

        cpp_code = await code_generator.generate_cpp_code(metadata)
        assert 'FORMAT = "RGB888"' in cpp_code

    @pytest.mark.asyncio
    async def test_non_square_sprites(self, code_generator):
        """Test code generation with non-square sprites."""
        metadata = SpriteMetadata(
            format="RGBA8888", width=128, height=64, sprite_count=8
        )

        go_code = await code_generator.generate_go_code(metadata)
        assert "SpriteWidth = 128" in go_code
        assert "SpriteHeight = 64" in go_code
        assert "SpriteCount = 8" in go_code

    @pytest.mark.asyncio
    async def test_json_metadata_with_complex_frames(self, code_generator, sample_metadata):
        """Test JSON metadata with complex frame data."""
        frames = [
            {
                "filename": f"sprite_{i}.png",
                "frame": {"x": (i % 4) * 64, "y": (i // 4) * 64, "w": 64, "h": 64},
                "rotated": False,
                "trimmed": True,
                "spriteSourceSize": {"x": 0, "y": 0, "w": 64, "h": 64},
                "sourceSize": {"w": 64, "h": 64},
            }
            for i in range(16)
        ]

        result = await code_generator.generate_json_metadata(sample_metadata, frames)

        assert len(result["frames"]) == 16
        assert result["frames"][0]["filename"] == "sprite_0.png"
        assert result["frames"][15]["filename"] == "sprite_15.png"
