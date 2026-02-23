"""Quality assessment service for sprite sheets."""

import io
import logging
from dataclasses import dataclass

import numpy as np
from PIL import Image

from sprite.models.quality import (
    AlphaQualityMetrics,
    ColorConsistencyMetrics,
    FrameConsistencyMetrics,
    QualityCheckOptions,
    QualityLevel,
    QualityMetrics,
)

logger = logging.getLogger(__name__)


@dataclass
class AssessmentConfig:
    """Configuration for quality assessment thresholds."""

    ssim_threshold: float = 0.75
    psnr_threshold: float = 25.0
    alpha_consistency_threshold: float = 0.80
    histogram_similarity_threshold: float = 0.75
    brightness_std_threshold: float = 20.0


class QualityAssessmentService:
    """Service for assessing sprite sheet quality."""

    def __init__(self, config: AssessmentConfig | None = None):
        """Initialize with configurable thresholds.

        Args:
            config: Assessment configuration with thresholds
        """
        self.config = config or AssessmentConfig()

    async def assess_sprite_sheet(
        self,
        sprite_sheet_bytes: bytes,
        sprite_width: int,
        sprite_height: int,
        sprite_count: int,
        options: QualityCheckOptions | None = None,
    ) -> QualityMetrics:
        """
        Assess sprite sheet quality.

        Args:
            sprite_sheet_bytes: Sprite sheet image data
            sprite_width: Width of each sprite
            sprite_height: Height of each sprite
            sprite_count: Number of sprites
            options: Quality check options

        Returns:
            Combined quality assessment result
        """
        if options is None:
            options = QualityCheckOptions()

        if not options.enabled:
            return QualityMetrics(
                overall_quality=QualityLevel.ACCEPTABLE,
                passed=True,
                issues=[],
            )

        # Load sprite sheet
        sheet = Image.open(io.BytesIO(sprite_sheet_bytes))

        # Extract individual sprites
        sprites = self._extract_sprites(sheet, sprite_width, sprite_height, sprite_count)

        # Run assessments
        frame_result = None
        alpha_result = None
        color_result = None
        all_issues: list[str] = []

        if options.frame_consistency and len(sprites) > 1:
            frame_result = await self._assess_frame_consistency(sprites)
            all_issues.extend(frame_result.issues if frame_result.issues else [])

        if options.alpha_quality:
            alpha_result = await self._assess_alpha_quality(sprites)
            all_issues.extend(alpha_result.issues if alpha_result.issues else [])

        if options.color_consistency and len(sprites) > 1:
            color_result = await self._assess_color_consistency(sprites)
            all_issues.extend(color_result.issues if color_result.issues else [])

        # Determine overall quality
        overall_quality = self._determine_overall_quality(
            frame_result, alpha_result, color_result
        )

        passed = len(all_issues) == 0

        return QualityMetrics(
            frame_consistency=frame_result,
            alpha_quality=alpha_result,
            color_consistency=color_result,
            overall_quality=overall_quality,
            passed=passed,
            issues=all_issues,
        )

    def _extract_sprites(
        self,
        sheet: Image.Image,
        width: int,
        height: int,
        count: int,
    ) -> list[np.ndarray]:
        """Extract individual sprites from sprite sheet.

        Args:
            sheet: PIL Image of the sprite sheet
            width: Width of each sprite
            height: Height of each sprite
            count: Number of sprites to extract

        Returns:
            List of numpy arrays representing each sprite
        """
        # Ensure RGBA mode
        if sheet.mode != "RGBA":
            sheet = sheet.convert("RGBA")

        sprites = []
        cols = max(1, sheet.width // width)

        for i in range(count):
            row = i // cols
            col = i % cols
            x = col * width
            y = row * height

            sprite = sheet.crop((x, y, x + width, y + height))
            sprites.append(np.array(sprite))

        return sprites

    async def _assess_frame_consistency(
        self, sprites: list[np.ndarray]
    ) -> FrameConsistencyMetrics:
        """Assess frame-to-frame consistency using SSIM and PSNR.

        Args:
            sprites: List of sprite images as numpy arrays

        Returns:
            Frame consistency metrics
        """
        from skimage.metrics import peak_signal_noise_ratio as psnr
        from skimage.metrics import structural_similarity as ssim

        ssim_values: list[float] = []
        psnr_values: list[float] = []
        issues: list[str] = []

        for i in range(len(sprites) - 1):
            # Convert to grayscale for comparison
            gray1 = self._to_grayscale(sprites[i])
            gray2 = self._to_grayscale(sprites[i + 1])

            # Skip if images are too small
            if gray1.shape[0] < 7 or gray1.shape[1] < 7:
                continue

            # Calculate SSIM
            data_range = max(gray1.max() - gray1.min(), 1)
            try:
                ssim_val = ssim(gray1, gray2, data_range=data_range)
                ssim_values.append(float(ssim_val))
            except Exception as e:
                logger.warning(f"SSIM calculation failed: {e}")
                ssim_values.append(0.0)

            # Calculate PSNR (RGB channels only)
            rgb1 = sprites[i][:, :, :3]
            rgb2 = sprites[i + 1][:, :, :3]
            try:
                psnr_val = psnr(rgb1, rgb2, data_range=255)
                psnr_values.append(float(psnr_val))
            except Exception as e:
                logger.warning(f"PSNR calculation failed: {e}")
                psnr_values.append(0.0)

        if not ssim_values:
            return FrameConsistencyMetrics(
                ssim_mean=1.0,
                ssim_min=1.0,
                psnr_mean=100.0,
                psnr_min=100.0,
                passed=True,
                issues=[],
            )

        ssim_mean = float(np.mean(ssim_values))
        ssim_min = float(np.min(ssim_values))
        psnr_mean = float(np.mean(psnr_values)) if psnr_values else 100.0
        psnr_min = float(np.min(psnr_values)) if psnr_values else 100.0

        # Check thresholds
        if ssim_mean < self.config.ssim_threshold:
            issues.append(f"Low frame consistency (SSIM: {ssim_mean:.2f})")
        if ssim_min < 0.5:
            issues.append(f"Outlier frames detected (min SSIM: {ssim_min:.2f})")
        if psnr_mean < self.config.psnr_threshold:
            issues.append(f"Low image quality (PSNR: {psnr_mean:.1f} dB)")

        passed = len(issues) == 0

        return FrameConsistencyMetrics(
            ssim_mean=ssim_mean,
            ssim_min=ssim_min,
            psnr_mean=psnr_mean,
            psnr_min=psnr_min,
            passed=passed,
            issues=issues,
        )

    async def _assess_alpha_quality(
        self, sprites: list[np.ndarray]
    ) -> AlphaQualityMetrics:
        """Assess alpha channel quality.

        Args:
            sprites: List of sprite images as numpy arrays

        Returns:
            Alpha quality metrics
        """
        consistencies: list[float] = []
        edge_qualities: list[float] = []
        halo_detected = False
        issues: list[str] = []

        for sprite in sprites:
            # Check if sprite has alpha channel
            if len(sprite.shape) < 3 or sprite.shape[-1] != 4:
                consistencies.append(0.0)
                edge_qualities.append(0.0)
                continue

            alpha = sprite[:, :, 3]

            # Calculate alpha consistency (coverage)
            alpha_coverage = np.sum(alpha > 0) / max(alpha.size, 1)
            consistencies.append(float(alpha_coverage))

            # Calculate edge quality (ratio of semi-transparent pixels)
            non_binary = np.sum((alpha > 0) & (alpha < 255))
            total_pixels = alpha.size
            edge_quality = float(non_binary / max(total_pixels, 1))
            edge_qualities.append(edge_quality)

            # Check for halos (semi-transparent edges around opaque regions)
            if np.any((alpha > 200) & (alpha < 255)):
                halo_detected = True

        consistency = float(np.mean(consistencies)) if consistencies else 0.0
        edge_quality = float(np.mean(edge_qualities)) if edge_qualities else 0.0

        if consistency < self.config.alpha_consistency_threshold:
            issues.append(f"Inconsistent alpha channel (consistency: {consistency:.2f})")
        if halo_detected:
            issues.append("Potential halo artifacts detected in alpha channel")

        passed = len(issues) == 0

        return AlphaQualityMetrics(
            consistency=consistency,
            edge_quality=edge_quality,
            halo_detected=halo_detected,
            passed=passed,
            issues=issues,
        )

    async def _assess_color_consistency(
        self, sprites: list[np.ndarray]
    ) -> ColorConsistencyMetrics:
        """Assess color consistency across frames.

        Args:
            sprites: List of sprite images as numpy arrays

        Returns:
            Color consistency metrics
        """
        from scipy.stats import wasserstein_distance

        histograms: list[np.ndarray] = []
        brightness_values: list[float] = []
        issues: list[str] = []

        for sprite in sprites:
            # Calculate histogram for RGB channels
            rgb = sprite[:, :, :3] if len(sprite.shape) >= 3 else sprite

            hist = np.histogram(rgb.flatten(), bins=256, range=(0, 256))[0]
            hist = hist / max(hist.sum(), 1)  # Normalize
            histograms.append(hist)

            # Calculate brightness
            brightness = float(np.mean(rgb))
            brightness_values.append(brightness)

        # Calculate histogram similarity using Wasserstein distance
        similarities: list[float] = []
        for i in range(len(histograms) - 1):
            distance = wasserstein_distance(histograms[i], histograms[i + 1])
            similarity = max(0.0, 1.0 - distance)
            similarities.append(float(similarity))

        histogram_similarity = float(np.mean(similarities)) if similarities else 1.0
        brightness_std = float(np.std(brightness_values)) if brightness_values else 0.0

        if histogram_similarity < self.config.histogram_similarity_threshold:
            issues.append(
                f"Color palette variation detected (similarity: {histogram_similarity:.2f})"
            )
        if brightness_std > self.config.brightness_std_threshold:
            issues.append(f"Brightness flickering detected (std: {brightness_std:.1f})")

        passed = len(issues) == 0

        return ColorConsistencyMetrics(
            histogram_similarity=histogram_similarity,
            brightness_std=brightness_std,
            passed=passed,
            issues=issues,
        )

    def _to_grayscale(self, img: np.ndarray) -> np.ndarray:
        """Convert RGB/RGBA image to grayscale.

        Args:
            img: Image as numpy array

        Returns:
            Grayscale image as numpy array
        """
        if len(img.shape) == 2:
            return img.astype(float)
        if img.shape[-1] >= 3:
            return np.dot(img[:, :, :3], [0.2989, 0.5870, 0.1140])
        return img.astype(float)

    def _determine_overall_quality(
        self,
        frame_result: FrameConsistencyMetrics | None,
        alpha_result: AlphaQualityMetrics | None,
        color_result: ColorConsistencyMetrics | None,
    ) -> QualityLevel:
        """Determine overall quality level from individual assessments.

        Args:
            frame_result: Frame consistency metrics
            alpha_result: Alpha quality metrics
            color_result: Color consistency metrics

        Returns:
            Overall quality level
        """
        scores: list[float] = []

        if frame_result:
            # Normalize SSIM (0-1) and PSNR (0-50 normalized)
            ssim_score = frame_result.ssim_mean
            psnr_score = min(frame_result.psnr_mean / 50.0, 1.0)
            scores.append((ssim_score + psnr_score) / 2)

        if alpha_result:
            scores.append(alpha_result.consistency)

        if color_result:
            scores.append(color_result.histogram_similarity)

        if not scores:
            return QualityLevel.ACCEPTABLE

        avg_score = float(np.mean(scores))

        if avg_score > 0.85:
            return QualityLevel.EXCELLENT
        elif avg_score > 0.75:
            return QualityLevel.GOOD
        elif avg_score > 0.60:
            return QualityLevel.ACCEPTABLE
        else:
            return QualityLevel.POOR


# Global service instance
_quality_service: QualityAssessmentService | None = None


def get_quality_service() -> QualityAssessmentService:
    """Get or create quality assessment service instance.

    Returns:
        QualityAssessmentService instance
    """
    global _quality_service
    if _quality_service is None:
        _quality_service = QualityAssessmentService()
    return _quality_service
