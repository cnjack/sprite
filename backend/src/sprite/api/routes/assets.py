"""Project and Asset management endpoints with user authentication."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from sprite.core.config import settings
from sprite.models.asset import (
    Asset,
    AssetCreate,
    AssetSummary,
    Project,
    ProjectCreate,
    ProjectSummary,
    ProjectUpdate,
)
from sprite.services.asset_service import AssetService
from sprite.users.auth import AuthenticatedUserDep

router = APIRouter()

# Rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

# Global service instance
_asset_service: AssetService | None = None


def get_asset_service() -> AssetService:
    """Get or create the asset service instance.

    Returns:
        AssetService instance
    """
    global _asset_service
    if _asset_service is None:
        _asset_service = AssetService()
    return _asset_service


# ==================== Project Endpoints ====================

@router.post(
    "/projects",
    response_model=Project,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new project to organize sprite sheet assets",
)
@limiter.limit(f"{settings.rate_limit_requests}/{settings.rate_limit_period}seconds")
async def create_project(
    request: Request,  # noqa: ARG001 - Required by slowapi rate limiter
    project_request: ProjectCreate,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Project:
    """Create a new project.

    Args:
        request: FastAPI request (for rate limiting)
        project_request: Project creation request
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        Created project
    """
    return service.create_project(
        user_id=current_user["sub"],
        request=project_request,
    )


@router.get(
    "/projects",
    response_model=list[ProjectSummary],
    summary="List all projects",
    description="Get a list of all projects with asset counts",
)
async def list_projects(
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> list[ProjectSummary]:
    """List all projects for the current user.

    Args:
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        List of project summaries
    """
    return service.list_projects(user_id=current_user["sub"])


@router.get(
    "/projects/{project_id}",
    response_model=Project,
    summary="Get a project",
    description="Get project details by ID",
)
async def get_project(
    project_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Project:
    """Get a project by ID.

    Args:
        project_id: Project UUID
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        Project details

    Raises:
        HTTPException: If project not found
    """
    project = service.get_project(project_id, user_id=current_user["sub"])
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found",
        )
    return project


@router.patch(
    "/projects/{project_id}",
    response_model=Project,
    summary="Update a project",
    description="Update project name or description",
)
async def update_project(
    project_id: str,
    project_request: ProjectUpdate,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Project:
    """Update a project.

    Args:
        project_id: Project UUID
        project_request: Update request
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        Updated project

    Raises:
        HTTPException: If project not found
    """
    project = service.update_project(
        project_id,
        project_request,
        user_id=current_user["sub"],
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found",
        )
    return project


@router.delete(
    "/projects/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
    description="Delete a project and all its assets",
)
async def delete_project(
    project_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> None:
    """Delete a project.

    Args:
        project_id: Project UUID
        current_user: Authenticated user
        service: Asset service instance

    Raises:
        HTTPException: If project not found
    """
    if not service.delete_project(project_id, user_id=current_user["sub"]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found",
        )


# ==================== Asset Endpoints ====================

@router.post(
    "/projects/{project_id}/assets",
    response_model=Asset,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create a new asset",
    description="Create a new sprite sheet asset and start generation",
)
@limiter.limit(f"{settings.rate_limit_requests}/{settings.rate_limit_period}seconds")
async def create_asset(
    request: Request,  # noqa: ARG001 - Required by slowapi rate limiter
    project_id: str,
    asset_request: AssetCreate,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Asset:
    """Create a new asset in a project.

    Args:
        request: FastAPI request (for rate limiting)
        project_id: Parent project ID
        asset_request: Asset creation request
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        Created asset (in processing state)

    Raises:
        HTTPException: If project not found
    """
    try:
        return await service.create_asset(
            user_id=current_user["sub"],
            project_id=project_id,
            request=asset_request,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/projects/{project_id}/assets",
    response_model=list[AssetSummary],
    summary="List assets in a project",
    description="Get all assets in a project",
)
async def list_project_assets(
    project_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> list[AssetSummary]:
    """List all assets in a project.

    Args:
        project_id: Project UUID
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        List of asset summaries
    """
    return service.list_assets(
        user_id=current_user["sub"],
        project_id=project_id,
    )


@router.get(
    "/assets",
    response_model=list[AssetSummary],
    summary="List all assets",
    description="Get all assets across all projects for current user",
)
async def list_all_assets(
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> list[AssetSummary]:
    """List all assets for the current user.

    Args:
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        List of asset summaries
    """
    return service.list_assets(user_id=current_user["sub"])


@router.get(
    "/assets/{asset_id}",
    response_model=Asset,
    summary="Get an asset",
    description="Get asset details by ID",
)
async def get_asset(
    asset_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Asset:
    """Get an asset by ID.

    Args:
        asset_id: Asset UUID
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        Asset details

    Raises:
        HTTPException: If asset not found
    """
    asset = service.get_asset(asset_id, user_id=current_user["sub"])
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset {asset_id} not found",
        )
    return asset


@router.delete(
    "/assets/{asset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an asset",
    description="Delete an asset",
)
async def delete_asset(
    asset_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> None:
    """Delete an asset.

    Args:
        asset_id: Asset UUID
        current_user: Authenticated user
        service: Asset service instance

    Raises:
        HTTPException: If asset not found
    """
    if not service.delete_asset(asset_id, user_id=current_user["sub"]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Asset {asset_id} not found",
        )


@router.get(
    "/assets/{asset_id}/download",
    summary="Download sprite sheet",
    description="Download the generated sprite sheet PNG",
)
async def download_asset_sprite_sheet(
    asset_id: str,
    current_user: AuthenticatedUserDep,
    service: AssetService = Depends(get_asset_service),
) -> Response:
    """Download the sprite sheet for an asset.

    Args:
        asset_id: Asset UUID
        current_user: Authenticated user
        service: Asset service instance

    Returns:
        PNG image response

    Raises:
        HTTPException: If asset not found or not completed
    """
    try:
        image_bytes = await service.get_asset_sprite_sheet(asset_id)
        return Response(
            content=image_bytes,
            media_type="image/png",
            headers={
                "Content-Disposition": f'attachment; filename="sprite_sheet_{asset_id}.png"'
            },
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
