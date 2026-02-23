"""API layer for FastAPI routes."""

from sprite.api.routes.generate import router as generate_router
from sprite.api.routes.health import router as health_router
from sprite.api.routes.requests import router as requests_router

__all__ = ["generate_router", "requests_router", "health_router"]
