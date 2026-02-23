"""User model for authentication and profile management."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class User(BaseModel):
    """User model representing a registered user."""

    id: str = Field(description="Unique user identifier")
    username: str = Field(min_length=3, max_length=50, description="Username for login")
    email: EmailStr = Field(description="User email address")
    password_hash: str = Field(description="Hashed password")
    display_name: str | None = Field(default=None, max_length=100, description="Display name")
    bio: str | None = Field(default=None, max_length=500, description="User biography")
    avatar_url: str | None = Field(default=None, description="Avatar image URL")
    is_active: bool = Field(default=True, description="Whether user account is active")
    created_at: datetime = Field(default_factory=datetime.now, description="Account creation time")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update time")


class UserCreate(BaseModel):
    """Request to create a new user (registration)."""

    username: str = Field(min_length=3, max_length=50, description="Username for login")
    email: EmailStr = Field(description="User email address")
    password: str = Field(min_length=8, max_length=128, description="Password")
    display_name: str | None = Field(default=None, max_length=100, description="Display name")


class UserUpdate(BaseModel):
    """Request to update user profile."""

    display_name: str | None = Field(default=None, max_length=100, description="Display name")
    bio: str | None = Field(default=None, max_length=500, description="User biography")
    avatar_url: str | None = Field(default=None, description="Avatar image URL")


class UserLogin(BaseModel):
    """Request for user login."""

    username: str = Field(description="Username or email")
    password: str = Field(description="Password")


class UserResponse(BaseModel):
    """User response without sensitive data."""

    id: str = Field(description="Unique user identifier")
    username: str = Field(description="Username")
    email: str = Field(description="Email address")
    display_name: str | None = Field(default=None, description="Display name")
    bio: str | None = Field(default=None, description="User biography")
    avatar_url: str | None = Field(default=None, description="Avatar image URL")
    created_at: datetime = Field(description="Account creation time")


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str = Field(description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Token expiration time in seconds")
    user: UserResponse = Field(description="User information")
