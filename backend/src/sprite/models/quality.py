"""Quality assessment models for sprite sheets."""

from enum import Enum

from pydantic import BaseModel, Field


class QualityLevel(str, Enum):
    """Overall quality level."""

    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"


class FrameConsistencyMetrics(BaseModel):
    """Frame consistency metrics."""

    ssim_mean: float = Field(description="Mean SSIM across frame pairs")
    ssim_min: float = Field(description="Minimum SSIM detected")
    psnr_mean: float = Field(description="Mean PSNR in dB")
    psnr_min: float = Field(description="Minimum PSNR in dB")
    passed: bool = Field(description="Whether metrics pass thresholds")
    issues: list[str] = Field(
        default_factory=list, description="Issues detected in frame consistency"
    )


class AlphaQualityMetrics(BaseModel):
    """Alpha channel quality metrics."""

    consistency: float = Field(description="Alpha consistency score (0-1)")
    edge_quality: float = Field(description="Edge anti-aliasing quality (0-1)")
    halo_detected: bool = Field(description="Whether halo artifacts detected")
    passed: bool = Field(description="Whether metrics pass thresholds")
    issues: list[str] = Field(
        default_factory=list, description="Issues detected in alpha quality"
    )


class ColorConsistencyMetrics(BaseModel):
    """Color consistency metrics."""

    histogram_similarity: float = Field(description="Color histogram similarity (0-1)")
    brightness_std: float = Field(description="Brightness standard deviation")
    passed: bool = Field(description="Whether metrics pass thresholds")
    issues: list[str] = Field(
        default_factory=list, description="Issues detected in color consistency"
    )


class QualityMetrics(BaseModel):
    """Combined quality metrics for sprite sheet assessment."""

    frame_consistency: FrameConsistencyMetrics | None = Field(
        default=None, description="Frame-to-frame consistency metrics"
    )
    alpha_quality: AlphaQualityMetrics | None = Field(
        default=None, description="Alpha channel quality metrics"
    )
    color_consistency: ColorConsistencyMetrics | None = Field(
        default=None, description="Color consistency metrics"
    )
    overall_quality: QualityLevel = Field(description="Overall quality assessment")
    passed: bool = Field(description="Whether all checks passed")
    issues: list[str] = Field(
        default_factory=list, description="List of detected issues"
    )


class QualityCheckOptions(BaseModel):
    """Options for quality assessment."""

    enabled: bool = Field(default=True, description="Enable quality assessment")
    frame_consistency: bool = Field(
        default=True, description="Check frame consistency"
    )
    alpha_quality: bool = Field(default=True, description="Check alpha channel quality")
    color_consistency: bool = Field(default=True, description="Check color consistency")
