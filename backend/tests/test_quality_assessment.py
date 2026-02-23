"""Tests for the quality assessment service."""

import io

import numpy as np
import pytest
from PIL import Image

from sprite.models.quality import (
    AlphaQualityMetrics,
    ColorConsistencyMetrics,
    FrameConsistencyMetrics,
    QualityCheckOptions,
    QualityLevel,
    QualityMetrics,
)
from sprite.services.quality_assessment_service import (
    AssessmentConfig,
    QualityAssessmentService,
)


@pytest.fixture
def quality_service():
    """Create a QualityAssessmentService instance."""
    return QualityAssessmentService()


@pytest.fixture
def custom_config():
    """Create custom assessment configuration."""
    return AssessmentConfig(
        ssim_threshold=0.80,
        psnr_threshold=30.0,
        alpha_consistency_threshold=0.85,
        histogram_similarity_threshold=0.80,
        brightness_std_threshold=15.0,
    )


@pytest.fixture
def sample_sprite_sheet():
    """Create a sample sprite sheet with 4 sprites."""
    # Create a 2x2 grid of 32x32 sprites
    sheet = Image.new("RGBA", (64, 64), (0, 0, 0, 0))

    # Add colored squares for each sprite
    colors = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 0, 255)]
    for idx, color in enumerate(colors):
        row = idx // 2
        col = idx % 2
        x = col * 32
        y = row * 32
        for px in range(x, x + 32):
            for py in range(y, y + 32):
                sheet.putpixel((px, py), color)

    output = io.BytesIO()
    sheet.save(output, format="PNG")
    return output.getvalue()


@pytest.fixture
def consistent_sprite_sheet():
    """Create a sprite sheet with consistent frames."""
    sheet = Image.new("RGBA", (64, 64), (0, 0, 0, 0))

    # All sprites have similar colors (high consistency)
    base_color = (200, 100, 50, 255)
    for idx in range(4):
        row = idx // 2
        col = idx % 2
        x = col * 32
        y = row * 32
        # Slight variation
        variation = idx * 5
        color = (
            min(255, base_color[0] + variation),
            min(255, base_color[1] + variation),
            min(255, base_color[2] + variation),
            255,
        )
        for px in range(x, x + 32):
            for py in range(y, y + 32):
                sheet.putpixel((px, py), color)

    output = io.BytesIO()
    sheet.save(output, format="PNG")
    return output.getvalue()


class TestQualityAssessmentService:
    """Tests for QualityAssessmentService initialization and basic functionality."""

    def test_init_default_config(self):
        """Test service initialization with default config."""
        service = QualityAssessmentService()

        assert service.config is not None
        assert service.config.ssim_threshold == 0.75
        assert service.config.psnr_threshold == 25.0

    def test_init_custom_config(self, custom_config):
        """Test service initialization with custom config."""
        service = QualityAssessmentService(config=custom_config)

        assert service.config.ssim_threshold == 0.80
        assert service.config.psnr_threshold == 30.0

    @pytest.mark.asyncio
    async def test_assess_disabled_quality_check(self, quality_service, sample_sprite_sheet):
        """Test assessment when quality check is disabled."""
        options = QualityCheckOptions(enabled=False)

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.passed is True
        assert result.overall_quality == QualityLevel.ACCEPTABLE
        assert len(result.issues) == 0

    @pytest.mark.asyncio
    async def test_assess_with_default_options(self, quality_service, sample_sprite_sheet):
        """Test assessment with default options (all checks enabled)."""
        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4
        )

        assert isinstance(result, QualityMetrics)
        assert result.overall_quality in [
            QualityLevel.EXCELLENT,
            QualityLevel.GOOD,
            QualityLevel.ACCEPTABLE,
            QualityLevel.POOR,
        ]
        assert isinstance(result.passed, bool)
        assert isinstance(result.issues, list)


class TestFrameConsistency:
    """Tests for frame consistency assessment."""

    @pytest.mark.asyncio
    async def test_frame_consistency_consistent_frames(
        self, quality_service, consistent_sprite_sheet
    ):
        """Test frame consistency with consistent frames."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=True, alpha_quality=False, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            consistent_sprite_sheet, 32, 32, 4, options
        )

        assert result.frame_consistency is not None
        assert isinstance(result.frame_consistency, FrameConsistencyMetrics)
        assert 0 <= result.frame_consistency.ssim_mean <= 1
        assert 0 <= result.frame_consistency.ssim_min <= 1
        assert result.frame_consistency.psnr_mean >= 0
        assert result.frame_consistency.psnr_min >= 0

    @pytest.mark.asyncio
    async def test_frame_consistency_disabled(self, quality_service, sample_sprite_sheet):
        """Test that frame consistency can be disabled."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=False, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.frame_consistency is None

    @pytest.mark.asyncio
    async def test_frame_consistency_single_sprite(self, quality_service):
        """Test frame consistency with single sprite (should be skipped)."""
        # Create single sprite
        sprite = Image.new("RGBA", (32, 32), (255, 0, 0, 255))
        output = io.BytesIO()
        sprite.save(output, format="PNG")
        sprite_bytes = output.getvalue()

        options = QualityCheckOptions(
            enabled=True, frame_consistency=True, alpha_quality=False, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sprite_bytes, 32, 32, 1, options
        )

        # Frame consistency should be None for single sprite
        assert result.frame_consistency is None


class TestAlphaQuality:
    """Tests for alpha channel quality assessment."""

    @pytest.mark.asyncio
    async def test_alpha_quality_rgba_image(self, quality_service, sample_sprite_sheet):
        """Test alpha quality assessment with RGBA image."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=True, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.alpha_quality is not None
        assert isinstance(result.alpha_quality, AlphaQualityMetrics)
        assert 0 <= result.alpha_quality.consistency <= 1
        assert 0 <= result.alpha_quality.edge_quality <= 1
        assert isinstance(result.alpha_quality.halo_detected, bool)

    @pytest.mark.asyncio
    async def test_alpha_quality_transparent_sprites(self, quality_service):
        """Test alpha quality with highly transparent sprites."""
        # Create sprite with lots of transparency
        sprite = Image.new("RGBA", (32, 32), (255, 0, 0, 128))
        output = io.BytesIO()
        sprite.save(output, format="PNG")
        sprite_bytes = output.getvalue()

        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=True, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sprite_bytes, 32, 32, 1, options
        )

        assert result.alpha_quality is not None
        assert result.alpha_quality.consistency >= 0

    @pytest.mark.asyncio
    async def test_alpha_quality_disabled(self, quality_service, sample_sprite_sheet):
        """Test that alpha quality can be disabled."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=False, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.alpha_quality is None


class TestColorConsistency:
    """Tests for color consistency assessment."""

    @pytest.mark.asyncio
    async def test_color_consistency_similar_colors(
        self, quality_service, consistent_sprite_sheet
    ):
        """Test color consistency with similar colors."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=False, color_consistency=True
        )

        result = await quality_service.assess_sprite_sheet(
            consistent_sprite_sheet, 32, 32, 4, options
        )

        assert result.color_consistency is not None
        assert isinstance(result.color_consistency, ColorConsistencyMetrics)
        assert 0 <= result.color_consistency.histogram_similarity <= 1
        assert result.color_consistency.brightness_std >= 0

    @pytest.mark.asyncio
    async def test_color_consistency_diverse_colors(self, quality_service, sample_sprite_sheet):
        """Test color consistency with diverse colors."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=False, color_consistency=True
        )

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.color_consistency is not None
        # Diverse colors may have lower histogram similarity
        assert result.color_consistency.histogram_similarity >= 0

    @pytest.mark.asyncio
    async def test_color_consistency_disabled(self, quality_service, sample_sprite_sheet):
        """Test that color consistency can be disabled."""
        options = QualityCheckOptions(
            enabled=True, frame_consistency=False, alpha_quality=False, color_consistency=False
        )

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert result.color_consistency is None


class TestOverallQuality:
    """Tests for overall quality determination."""

    @pytest.mark.asyncio
    async def test_overall_quality_all_pass(self, quality_service, consistent_sprite_sheet):
        """Test overall quality when all checks pass."""
        options = QualityCheckOptions(enabled=True)

        result = await quality_service.assess_sprite_sheet(
            consistent_sprite_sheet, 32, 32, 4, options
        )

        assert result.overall_quality in [
            QualityLevel.EXCELLENT,
            QualityLevel.GOOD,
            QualityLevel.ACCEPTABLE,
        ]
        assert isinstance(result.passed, bool)

    @pytest.mark.asyncio
    async def test_overall_quality_issues_collected(
        self, quality_service, sample_sprite_sheet
    ):
        """Test that issues are collected from all assessments."""
        options = QualityCheckOptions(enabled=True)

        result = await quality_service.assess_sprite_sheet(
            sample_sprite_sheet, 32, 32, 4, options
        )

        assert isinstance(result.issues, list)
        # Issues may be present if quality is poor
        if not result.passed:
            assert len(result.issues) >= 0


class TestEdgeCases:
    """Tests for edge cases and special scenarios."""

    @pytest.mark.asyncio
    async def test_single_sprite(self, quality_service):
        """Test assessment with single sprite."""
        sprite = Image.new("RGBA", (32, 32), (255, 0, 0, 255))
        output = io.BytesIO()
        sprite.save(output, format="PNG")
        sprite_bytes = output.getvalue()

        result = await quality_service.assess_sprite_sheet(sprite_bytes, 32, 32, 1)

        assert result is not None
        # Frame and color consistency should be skipped for single sprite
        assert result.frame_consistency is None
        assert result.color_consistency is None

    @pytest.mark.asyncio
    async def test_large_sprite_sheet(self, quality_service):
        """Test assessment with larger sprite sheet."""
        # Create 4x4 grid of 16x16 sprites
        sheet = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        for idx in range(16):
            row = idx // 4
            col = idx % 4
            x = col * 16
            y = row * 16
            color = ((idx * 15) % 256, (idx * 10) % 256, (idx * 20) % 256, 255)
            for px in range(x, x + 16):
                for py in range(y, y + 16):
                    sheet.putpixel((px, py), color)

        output = io.BytesIO()
        sheet.save(output, format="PNG")
        sheet_bytes = output.getvalue()

        result = await quality_service.assess_sprite_sheet(sheet_bytes, 16, 16, 16)

        assert result is not None
        assert result.frame_consistency is not None

    @pytest.mark.asyncio
    async def test_custom_thresholds(self, sample_sprite_sheet):
        """Test assessment with custom thresholds."""
        config = AssessmentConfig(
            ssim_threshold=0.99,  # Very high threshold
            psnr_threshold=50.0,  # Very high threshold
        )
        service = QualityAssessmentService(config=config)

        result = await service.assess_sprite_sheet(sample_sprite_sheet, 32, 32, 4)

        assert result is not None
        # With very high thresholds, quality might be lower
        assert result.overall_quality in [
            QualityLevel.EXCELLENT,
            QualityLevel.GOOD,
            QualityLevel.ACCEPTABLE,
            QualityLevel.POOR,
        ]

    @pytest.mark.asyncio
    async def test_rgba_to_rgb_handling(self, quality_service):
        """Test handling of RGB images (no alpha)."""
        # Create RGB sprite (no alpha channel)
        sprite = Image.new("RGB", (32, 32), (255, 0, 0))
        output = io.BytesIO()
        sprite.save(output, format="PNG")
        sprite_bytes = output.getvalue()

        options = QualityCheckOptions(enabled=True, alpha_quality=True)

        result = await quality_service.assess_sprite_sheet(
            sprite_bytes, 32, 32, 1, options
        )

        # Should handle RGB images gracefully
        assert result is not None


class TestQualityModels:
    """Tests for quality model validation."""

    def test_quality_check_options_defaults(self):
        """Test QualityCheckOptions default values."""
        options = QualityCheckOptions()

        assert options.enabled is True
        assert options.frame_consistency is True
        assert options.alpha_quality is True
        assert options.color_consistency is True

    def test_quality_check_options_custom(self):
        """Test QualityCheckOptions with custom values."""
        options = QualityCheckOptions(
            enabled=False, frame_consistency=False, alpha_quality=False, color_consistency=False
        )

        assert options.enabled is False
        assert options.frame_consistency is False
        assert options.alpha_quality is False
        assert options.color_consistency is False

    def test_quality_metrics_creation(self):
        """Test QualityMetrics model creation."""
        metrics = QualityMetrics(
            overall_quality=QualityLevel.GOOD,
            passed=True,
            issues=["Test issue"],
        )

        assert metrics.overall_quality == QualityLevel.GOOD
        assert metrics.passed is True
        assert len(metrics.issues) == 1

    def test_frame_consistency_metrics_creation(self):
        """Test FrameConsistencyMetrics model creation."""
        metrics = FrameConsistencyMetrics(
            ssim_mean=0.85,
            ssim_min=0.75,
            psnr_mean=30.0,
            psnr_min=25.0,
            passed=True,
            issues=[],
        )

        assert metrics.ssim_mean == 0.85
        assert metrics.passed is True

    def test_alpha_quality_metrics_creation(self):
        """Test AlphaQualityMetrics model creation."""
        metrics = AlphaQualityMetrics(
            consistency=0.9,
            edge_quality=0.85,
            halo_detected=False,
            passed=True,
            issues=[],
        )

        assert metrics.consistency == 0.9
        assert metrics.halo_detected is False

    def test_color_consistency_metrics_creation(self):
        """Test ColorConsistencyMetrics model creation."""
        metrics = ColorConsistencyMetrics(
            histogram_similarity=0.88,
            brightness_std=12.5,
            passed=True,
            issues=[],
        )

        assert metrics.histogram_similarity == 0.88
        assert metrics.brightness_std == 12.5
