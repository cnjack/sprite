"""API Key authentication for Sprite API."""

import logging
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from sprite.core.config import settings

logger = logging.getLogger(__name__)

# API Key header scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def get_valid_api_keys() -> set[str]:
    """Get set of valid API keys from configuration.

    Returns:
        Set of valid API keys
    """
    if not settings.api_keys:
        return set()
    return {key.strip() for key in settings.api_keys.split(",") if key.strip()}


async def get_api_key(api_key: Annotated[str | None, Depends(api_key_header)]) -> str | None:
    """Extract API key from request header.

    Args:
        api_key: API key from X-API-Key header

    Returns:
        API key string or None
    """
    return api_key


async def verify_api_key(api_key: Annotated[str | None, Depends(get_api_key)]) -> str:
    """Verify API key and raise exception if invalid.

    Args:
        api_key: API key from request

    Returns:
        Validated API key

    Raises:
        HTTPException: If authentication is enabled and key is invalid
    """
    # If authentication is disabled, allow all requests
    if not settings.auth_enabled:
        return api_key or ""

    valid_keys = get_valid_api_keys()

    # If no keys configured, deny all requests when auth is enabled
    if not valid_keys:
        logger.warning("Authentication enabled but no API keys configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication misconfigured: no API keys set",
        )

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Provide X-API-Key header.",
        )

    if api_key not in valid_keys:
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return api_key


# Type alias for dependency injection
APIKeyDep = Annotated[str, Depends(verify_api_key)]
