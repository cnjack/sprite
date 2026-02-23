"""Users module for authentication and profile management."""

from sprite.users.auth import (
    AuthenticatedUserDep,
    CurrentUserDep,
    create_access_token,
    decode_access_token,
    get_current_user,
    hash_password,
    require_auth,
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
from sprite.users.routes import router
from sprite.users.storage import UserStorage, user_storage

__all__ = [
    # Router
    "router",
    # Models
    "User",
    "UserCreate",
    "UserUpdate",
    "UserLogin",
    "UserResponse",
    "TokenResponse",
    # Storage
    "UserStorage",
    "user_storage",
    # Auth
    "hash_password",
    "verify_password",
    "create_access_token",
    "decode_access_token",
    "get_current_user",
    "require_auth",
    "CurrentUserDep",
    "AuthenticatedUserDep",
]
