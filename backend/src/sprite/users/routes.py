"""User API routes for authentication and profile management."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from sprite.users.auth import (
    AuthenticatedUserDep,
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from sprite.users.models import (
    TokenResponse,
    User,
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
)
from sprite.users.storage import UserStorage, user_storage

logger = logging.getLogger(__name__)

router = APIRouter()

# Rate limiter for this router
limiter = Limiter(key_func=get_remote_address)


def get_user_storage() -> UserStorage:
    """Get the user storage instance.

    Returns:
        UserStorage instance
    """
    return user_storage


@router.post(
    "/auth/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account and return JWT token",
)
@limiter.limit("10/minutes")
async def register(
    request: Request,  # noqa: ARG001 - Required by slowapi
    user_data: UserCreate,
    storage: UserStorage = Depends(get_user_storage),
) -> TokenResponse:
    """Register a new user.

    Args:
        request: FastAPI request (for rate limiting)
        user_data: User registration data
        storage: User storage instance

    Returns:
        JWT token and user information

    Raises:
        HTTPException: If username or email already exists
    """
    # Check if username exists
    existing_user = storage.get_user_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )

    # Check if email exists
    existing_user = storage.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash password and create user
    password_hash = hash_password(user_data.password)

    try:
        user = storage.create_user(
            username=user_data.username,
            email=user_data.email,
            password_hash=password_hash,
            display_name=user_data.display_name,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    # Create JWT token
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username}
    )

    user_response = UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        display_name=user.display_name,
        bio=user.bio,
        avatar_url=user.avatar_url,
        created_at=user.created_at,
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=60 * 60 * 24 * 7,  # 7 days
        user=user_response,
    )


@router.post(
    "/auth/login",
    response_model=TokenResponse,
    summary="User login",
    description="Authenticate user and return JWT token",
)
@limiter.limit("10/minutes")
async def login(
    request: Request,  # noqa: ARG001 - Required by slowapi
    credentials: UserLogin,
    storage: UserStorage = Depends(get_user_storage),
) -> TokenResponse:
    """Login user.

    Args:
        request: FastAPI request (for rate limiting)
        credentials: Login credentials (username/email + password)
        storage: User storage instance

    Returns:
        JWT token and user information

    Raises:
        HTTPException: If credentials are invalid
    """
    # Try to find user by username or email
    user = storage.get_user_by_username(credentials.username)
    if not user:
        user = storage.get_user_by_email(credentials.username)

    if not user:
        # Use constant time comparison to prevent timing attacks
        verify_password(credentials.password, "dummy_hash")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )

    # Create JWT token
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username}
    )

    user_response = UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        display_name=user.display_name,
        bio=user.bio,
        avatar_url=user.avatar_url,
        created_at=user.created_at,
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=60 * 60 * 24 * 7,  # 7 days
        user=user_response,
    )


@router.get(
    "/auth/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the currently authenticated user's profile",
)
async def get_me(
    current_user: AuthenticatedUserDep,
    storage: UserStorage = Depends(get_user_storage),
) -> UserResponse:
    """Get current user profile.

    Args:
        current_user: Authenticated user from token
        storage: User storage instance

    Returns:
        User profile information

    Raises:
        HTTPException: If not authenticated
    """
    user = storage.get_user_by_id(current_user["sub"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        display_name=user.display_name,
        bio=user.bio,
        avatar_url=user.avatar_url,
        created_at=user.created_at,
    )


@router.put(
    "/auth/me",
    response_model=UserResponse,
    summary="Update current user",
    description="Update the currently authenticated user's profile",
)
async def update_me(
    update_data: UserUpdate,
    current_user: AuthenticatedUserDep,
    storage: UserStorage = Depends(get_user_storage),
) -> UserResponse:
    """Update current user profile.

    Args:
        update_data: Update data
        current_user: Authenticated user from token
        storage: User storage instance

    Returns:
        Updated user profile information

    Raises:
        HTTPException: If not authenticated or user not found
    """
    user = storage.get_user_by_id(current_user["sub"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    updated_user = storage.update_user(user.id, update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user",
        )

    return UserResponse(
        id=updated_user.id,
        username=updated_user.username,
        email=updated_user.email,
        display_name=updated_user.display_name,
        bio=updated_user.bio,
        avatar_url=updated_user.avatar_url,
        created_at=updated_user.created_at,
    )


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Get user profile",
    description="Get a user's public profile by ID",
)
async def get_user_profile(
    user_id: str,
    storage: UserStorage = Depends(get_user_storage),
    _current_user: Annotated[dict | None, Depends(get_current_user)] = None,
) -> UserResponse:
    """Get user profile by ID.

    Args:
        user_id: User UUID
        storage: User storage instance
        _current_user: Optional current user (for auth check)

    Returns:
        User profile information

    Raises:
        HTTPException: If user not found
    """
    user = storage.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        display_name=user.display_name,
        bio=user.bio,
        avatar_url=user.avatar_url,
        created_at=user.created_at,
    )
