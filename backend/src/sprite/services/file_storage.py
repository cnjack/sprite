"""File storage service supporting local and S3-compatible storage."""

import logging
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

from fastapi import Request
from pydantic import AnyUrl

from sprite.core.config import settings

logger = logging.getLogger(__name__)


class FileStorage(ABC):
    """Abstract base class for file storage."""

    @abstractmethod
    async def save(self, key: str, data: bytes, content_type: str = "image/png") -> str:
        """Save file and return the storage key.

        Args:
            key: Storage key/path for the file
            data: File content as bytes
            content_type: MIME type of the content

        Returns:
            Storage key (same as input key)
        """
        pass

    @abstractmethod
    async def read(self, key: str) -> bytes:
        """Read file content.

        Args:
            key: Storage key/path

        Returns:
            File content as bytes

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        pass

    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete file.

        Args:
            key: Storage key/path

        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if file exists.

        Args:
            key: Storage key/path

        Returns:
            True if file exists
        """
        pass

    @abstractmethod
    def get_url(self, key: str, request: Request | None = None) -> str:
        """Get public URL for file.

        Args:
            key: Storage key/path
            request: FastAPI request object for extracting base URL (local storage)

        Returns:
            Public URL to access the file
        """
        pass


class LocalStorage(FileStorage):
    """Local filesystem storage."""

    def __init__(self, base_path: str | None = None):
        """Initialize local storage.

        Args:
            base_path: Base directory for file storage
        """
        self.base_path = Path(base_path or settings.storage_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

        # URL prefix for serving static files
        # Can be configured via environment variable or derived from request
        self.url_prefix: str | None = None

    async def save(self, key: str, data: bytes, content_type: str = "image/png") -> str:
        """Save file to local filesystem."""
        file_path = self.base_path / key
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "wb") as f:
            f.write(data)

        logger.debug(f"Saved file to {file_path}")
        return key

    async def read(self, key: str) -> bytes:
        """Read file from local filesystem."""
        file_path = self.base_path / key

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {key}")

        with open(file_path, "rb") as f:
            return f.read()

    async def delete(self, key: str) -> bool:
        """Delete file from local filesystem."""
        file_path = self.base_path / key

        if not file_path.exists():
            return False

        file_path.unlink()
        return True

    async def exists(self, key: str) -> bool:
        """Check if file exists in local filesystem."""
        return (self.base_path / key).exists()

    def get_url(self, key: str, request: Request | None = None) -> str:
        """Get URL for local file.

        Uses X-Forwarded headers to determine base URL when behind reverse proxy.
        Falls back to request base URL or configured prefix.

        Args:
            key: Storage key/path
            request: FastAPI request for extracting base URL

        Returns:
            URL path like /static/sprites/{key} or full URL if behind proxy
        """
        # If a custom URL prefix is configured, use it
        if self.url_prefix:
            return f"{self.url_prefix.rstrip('/')}/{key}"

        # Try to build URL from request headers
        if request:
            base_url = self._get_base_url_from_request(request)
            return f"{base_url}/static/sprites/{key}"

        # Default: return relative path to be served by Caddy/nginx
        return f"/static/sprites/{key}"

    def _get_base_url_from_request(self, request: Request) -> str:
        """Extract base URL from request, respecting X-Forwarded headers.

        Args:
            request: FastAPI request object

        Returns:
            Base URL (scheme + host + optional port)
        """
        # Check X-Forwarded headers (set by Caddy/nginx)
        forwarded_proto = request.headers.get("x-forwarded-proto", "http")
        forwarded_host = request.headers.get("x-forwarded-host")
        forwarded_port = request.headers.get("x-forwarded-port", "")

        if forwarded_host:
            # Use forwarded headers
            base = f"{forwarded_proto}://{forwarded_host}"
            if forwarded_port and forwarded_port not in ("80", "443", ""):
                base += f":{forwarded_port}"
            return base

        # Fall back to request base URL
        return str(request.base_url).rstrip("/")


class S3Storage(FileStorage):
    """S3-compatible storage (works with AWS S3, MinIO, RustFS, etc.)."""

    def __init__(
        self,
        endpoint_url: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        bucket: str | None = None,
        region: str = "us-east-1",
        public_url_base: str | None = None,
    ):
        """Initialize S3 storage.

        Args:
            endpoint_url: S3 endpoint URL (e.g., http://localhost:9000 for MinIO)
            access_key: AWS access key ID
            secret_key: AWS secret access key
            bucket: S3 bucket name
            region: AWS region
            public_url_base: Base URL for public access (if different from endpoint)
        """
        self.endpoint_url = endpoint_url or os.getenv("SPRITE_S3_ENDPOINT_URL")
        self.access_key = access_key or os.getenv("SPRITE_S3_ACCESS_KEY")
        self.secret_key = secret_key or os.getenv("SPRITE_S3_SECRET_KEY")
        self.bucket = bucket or settings.aws_s3_bucket or os.getenv("SPRITE_S3_BUCKET")
        self.region = region
        self.public_url_base = public_url_base or os.getenv("SPRITE_S3_PUBLIC_URL")

        # Lazy load boto3 client
        self._client = None

    @property
    def client(self):
        """Get or create S3 client."""
        if self._client is None:
            try:
                import boto3
                from botocore.config import Config

                self._client = boto3.client(
                    "s3",
                    endpoint_url=self.endpoint_url,
                    aws_access_key_id=self.access_key,
                    aws_secret_access_key=self.secret_key,
                    region_name=self.region,
                    config=Config(
                        signature_version="s3v4",
                        s3={"addressing_style": "path"},
                    ),
                )
            except ImportError:
                raise ImportError(
                    "boto3 is required for S3 storage. "
                    "Install it with: pip install boto3"
                )
        return self._client

    async def save(self, key: str, data: bytes, content_type: str = "image/png") -> str:
        """Upload file to S3."""
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )

        logger.debug(f"Uploaded {key} to S3 bucket {self.bucket}")
        return key

    async def read(self, key: str) -> bytes:
        """Download file from S3."""
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read()
        except self.client.exceptions.NoSuchKey:
            raise FileNotFoundError(f"File not found in S3: {key}")

    async def delete(self, key: str) -> bool:
        """Delete file from S3."""
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
            return True
        except self.client.exceptions.NoSuchKey:
            return False

    async def exists(self, key: str) -> bool:
        """Check if file exists in S3."""
        try:
            self.client.head_object(Bucket=self.bucket, Key=key)
            return True
        except self.client.exceptions.NoSuchKey:
            return False

    def get_url(self, key: str, request: Request | None = None) -> str:
        """Get URL for S3 object.

        Args:
            key: Object key
            request: Not used for S3, included for interface compatibility

        Returns:
            Full URL to access the S3 object
        """
        # If custom public URL base is configured, use it
        if self.public_url_base:
            return f"{self.public_url_base.rstrip('/')}/{self.bucket}/{key}"

        # Construct URL from endpoint
        if self.endpoint_url:
            return f"{self.endpoint_url.rstrip('/')}/{self.bucket}/{key}"

        # Default AWS S3 URL format
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{key}"


def get_file_storage() -> FileStorage:
    """Get file storage instance based on configuration.

    Returns:
        FileStorage instance (Local or S3)
    """
    storage_type = settings.storage_type.lower()

    if storage_type == "s3":
        # Use new S3 config settings, fall back to env vars
        return S3Storage(
            endpoint_url=settings.s3_endpoint_url or os.getenv("SPRITE_S3_ENDPOINT_URL"),
            access_key=settings.s3_access_key or os.getenv("SPRITE_S3_ACCESS_KEY"),
            secret_key=settings.s3_secret_key or os.getenv("SPRITE_S3_SECRET_KEY"),
            bucket=settings.s3_bucket or settings.aws_s3_bucket or os.getenv("SPRITE_S3_BUCKET"),
            region=settings.s3_region,
            public_url_base=settings.s3_public_url or os.getenv("SPRITE_S3_PUBLIC_URL"),
        )
    else:
        storage = LocalStorage()
        # Configure URL prefix if public_url_base is set
        if settings.public_url_base:
            storage.url_prefix = f"{settings.public_url_base}/static/sprites"
        return storage


# Global storage instance
file_storage = get_file_storage()
