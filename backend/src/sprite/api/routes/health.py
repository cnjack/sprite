"""Health check endpoint."""

import logging

from fastapi import APIRouter

from sprite.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, object]:
    """Health check endpoint.

    Returns:
        Health status with version and dependency status
    """
    return {
        "status": "healthy",
        "version": settings.api_version,
        "dependencies": {
            "image_api": "ok" if settings.image_api_key else "not_configured",
            "storage": settings.storage_type,
        },
    }
