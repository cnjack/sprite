"""Request status endpoints."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response as FastAPIResponse

from sprite.api.routes.generate import get_generation_service
from sprite.models.requests import RequestStatusResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/requests/{request_id}",
    response_model=RequestStatusResponse,
    summary="Get request status",
    description="Retrieves the status and results of a generation request",
)
async def get_request_status(
    request_id: str,
) -> RequestStatusResponse:
    """Get the status of a generation request.

    Args:
        request_id: Request UUID

    Returns:
        Request status and results

    Raises:
        HTTPException: If request not found
    """
    service = get_generation_service()
    try:
        status_response = await service.get_status(request_id)
        return status_response
    except Exception as e:
        logger.error(f"Error getting request status: {e}")
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get(
    "/requests/{request_id}/download",
    summary="Download sprite sheet",
    description="Downloads the generated sprite sheet image",
)
async def download_sprite_sheet(
    request_id: str,
) -> FastAPIResponse:
    """Download the generated sprite sheet.

    Args:
        request_id: Request UUID
        service: Generation service instance

    Returns:
        Sprite sheet image file

    Raises:
        HTTPException: If request not found or not completed
    """
    service = get_generation_service()
    try:
        image_bytes = await service.get_sprite_sheet(request_id)
        return FastAPIResponse(
            content=image_bytes,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename={request_id}.png"},
        )
    except Exception as e:
        logger.error(f"Error downloading sprite sheet: {e}")
        raise HTTPException(status_code=404, detail=str(e)) from e
