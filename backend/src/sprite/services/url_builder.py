"""URL builder service for generating public URLs based on storage type and reverse proxy configuration."""

import logging
from typing import Optional

from fastapi import Request

from sprite.core.config import settings

logger = logging.getLogger(__name__)


class URLBuilder:
    """Service for building public URLs for assets.

    Supports:
    - Direct URL generation (S3, MinIO, RustFS)
    - Reverse proxy aware URL generation (X-Forwarded headers)
    - Configured public URL base
    """

    def __init__(self):
        """Initialize URL builder with settings."""
        self.public_url_base = settings.public_url_base
        self.use_x_forwarded = settings.use_x_forwarded_headers
        self.storage_type = settings.storage_type

    def get_base_url(self, request: Request | None = None) -> str:
        """Get the base URL for the application.

        Priority:
        1. Configured public_url_base
        2. X-Forwarded headers (if enabled and request provided)
        3. Request base URL (if provided)
        4. Default localhost

        Args:
            request: FastAPI request object

        Returns:
            Base URL (e.g., "https://sprite.example.com")
        """
        # 1. Use configured public URL base
        if self.public_url_base:
            return self.public_url_base.rstrip("/")

        # 2. Try X-Forwarded headers
        if request and self.use_x_forwarded:
            base_url = self._extract_from_forwarded_headers(request)
            if base_url:
                return base_url

        # 3. Fall back to request base URL
        if request:
            return str(request.base_url).rstrip("/")

        # 4. Default
        return f"http://localhost:{settings.api_port}"

    def _extract_from_forwarded_headers(self, request: Request) -> Optional[str]:
        """Extract base URL from X-Forwarded headers.

        Headers used:
        - X-Forwarded-Proto: http or https
        - X-Forwarded-Host: hostname (may include port)
        - X-Forwarded-Port: port number (optional)

        Args:
            request: FastAPI request object

        Returns:
            Base URL or None if headers not present
        """
        forwarded_proto = request.headers.get("x-forwarded-proto")
        forwarded_host = request.headers.get("x-forwarded-host")

        if not forwarded_host:
            return None

        proto = forwarded_proto or "https"
        base = f"{proto}://{forwarded_host}"

        # X-Forwarded-Port is usually not needed if host includes port
        port = request.headers.get("x-forwarded-port")
        if port and port not in ("80", "443", ""):
            if ":" not in forwarded_host:
                base += f":{port}"

        return base

    def build_sprite_url(
        self,
        storage_key: str,
        request: Request | None = None,
        storage_type: str | None = None,
    ) -> str:
        """Build public URL for a sprite sheet.

        Args:
            storage_key: Storage key/path (e.g., "project_id/asset_id.png")
            request: FastAPI request for extracting base URL
            storage_type: Override storage type (uses settings if None)

        Returns:
            Full public URL for the sprite sheet
        """
        st = storage_type or self.storage_type

        if st == "s3":
            # S3 URL is built from S3 config
            return self._build_s3_url(storage_key)
        else:
            # Local storage: use reverse proxy path
            base_url = self.get_base_url(request)
            return f"{base_url}/static/sprites/{storage_key}"

    def _build_s3_url(self, key: str) -> str:
        """Build URL for S3-compatible storage.

        Args:
            key: Object key

        Returns:
            Full S3 URL
        """
        # Use configured public URL for S3
        if settings.s3_public_url:
            base = settings.s3_public_url.rstrip("/")
            bucket = settings.s3_bucket or settings.aws_s3_bucket
            return f"{base}/{bucket}/{key}"

        # Build from endpoint
        if settings.s3_endpoint_url:
            base = settings.s3_endpoint_url.rstrip("/")
            bucket = settings.s3_bucket or settings.aws_s3_bucket
            return f"{base}/{bucket}/{key}"

        # Default AWS S3 URL
        bucket = settings.s3_bucket or settings.aws_s3_bucket
        region = settings.s3_region
        return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"

    def build_api_url(self, path: str, request: Request | None = None) -> str:
        """Build full URL for an API endpoint.

        Args:
            path: API path (e.g., "/v1/health")
            request: FastAPI request for extracting base URL

        Returns:
            Full API URL
        """
        base_url = self.get_base_url(request)
        return f"{base_url}{path}"


# Global URL builder instance
url_builder = URLBuilder()
