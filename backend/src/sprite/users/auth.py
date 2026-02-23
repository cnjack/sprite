"""User authentication with JWT tokens."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sprite.core.config import settings

logger = logging.getLogger(__name__)

# Bcrypt cost factor (rounds)
BCRYPT_COST = 12

# JWT settings
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 60 * 24 * 7  # 7 days


def get_secret_key() -> str:
    """Get the secret key for JWT encoding/decoding.

    Returns:
        Secret key string

    Raises:
        HTTPException: If secret key is not configured
    """
    secret = settings.secret_key
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SECRET_KEY not configured",
        )
    return secret


def hash_password(password: str) -> str:
    """Hash a password.

    Args:
        password: Plain text password

    Returns:
        Hashed password

    Note:
        Bcrypt has a 72-byte limit on password length. Passwords are truncated
        to 72 bytes (UTF-8) before hashing to comply with this limitation.
    """
    # Bcrypt has a 72-byte limit on password length
    # Truncate to 72 bytes (not characters) to handle this limitation
    # Decode back to string, handling potential partial UTF-8 characters
    truncated = password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
    return bcrypt.hashpw(
        truncated.encode("utf-8"), bcrypt.gensalt(rounds=BCRYPT_COST)
    ).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash.

    Args:
        plain_password: Plain text password
        hashed_password: Hashed password

    Returns:
        True if password matches, False otherwise

    Note:
        Bcrypt has a 72-byte limit on password length. Passwords are truncated
        to 72 bytes (UTF-8) before verification to match the hashing behavior.
    """
    # Bcrypt has a 72-byte limit on password length
    # Truncate to 72 bytes (not characters) to match hash_password behavior
    # Decode back to string, handling potential partial UTF-8 characters
    truncated = plain_password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
    return bcrypt.checkpw(
        truncated.encode("utf-8"), hashed_password.encode("utf-8")
    )


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token.

    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time override

    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRATION_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, get_secret_key(), algorithm=JWT_ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict | None:
    """Decode a JWT access token.

    Args:
        token: JWT token string

    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token, get_secret_key(), algorithms=[JWT_ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid token: {e}")
        return None


# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)]
) -> dict | None:
    """Get current user from JWT token.

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User payload from token or None if invalid
    """
    if credentials is None:
        return None

    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        return None

    return payload


async def require_auth(
    current_user: Annotated[dict | None, Depends(get_current_user)]
) -> dict:
    """Require authentication, raise exception if not authenticated.

    Args:
        current_user: Current user from token

    Returns:
        User payload

    Raises:
        HTTPException: If not authenticated
    """
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user


# Type alias for dependency injection
CurrentUserDep = Annotated[dict | None, Depends(get_current_user)]
AuthenticatedUserDep = Annotated[dict, Depends(require_auth)]
