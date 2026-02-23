"""Generation endpoints."""

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from sprite.auth.api_key import APIKeyDep
from sprite.core.config import settings
from sprite.models.requests import GenerationRequest, GenerationResponse
from sprite.services.generation_service import GenerationService

logger = logging.getLogger(__name__)

router = APIRouter()

# Rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

# Global service instance
_generation_service: GenerationService | None = None


def get_generation_service() -> GenerationService:
    """Get or create the generation service instance.

    Returns:
        GenerationService instance
    """
    global _generation_service
    if _generation_service is None:
        _generation_service = GenerationService()
    return _generation_service


@router.post(
    "/generate",
    response_model=GenerationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create sprite sheet generation request",
    description="Initiates an asynchronous sprite sheet generation request",
)
@limiter.limit(f"{settings.rate_limit_requests}/{settings.rate_limit_period}seconds")
async def create_generation_request(
    request: Request,  # noqa: ARG001 - Required by slowapi rate limiter
    generation_request: GenerationRequest,
    background_tasks: BackgroundTasks,
    service: GenerationService = Depends(get_generation_service),
    _api_key: APIKeyDep = "",  # Validates API key if auth enabled
) -> GenerationResponse:
    """Create a new sprite sheet generation request.

    Args:
        request: FastAPI request (for rate limiting, used by decorator)
        generation_request: Generation request details
        background_tasks: FastAPI background tasks
        service: Generation service instance
        _api_key: Validated API key (if auth enabled)

    Returns:
        Response with request ID and status
    """
    response = await service.create_request(generation_request)

    # Add background task to process generation
    background_tasks.add_task(
        service.process_generation, response.request_id, generation_request
    )

    logger.info(f"Created generation request {response.request_id}")

    return response
