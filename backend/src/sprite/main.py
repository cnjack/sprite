"""Main FastAPI application for sprite sheet generation API."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from sprite.api.routes.assets import router as assets_router
from sprite.api.routes.generate import router as generate_router
from sprite.api.routes.health import router as health_router
from sprite.api.routes.requests import router as requests_router
from sprite.core.config import settings
from sprite.core.exceptions import SpriteAPIException
from sprite.users import router as users_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Manage application lifecycle.

    Args:
        _app: FastAPI application instance (unused but required by FastAPI)

    Yields:
        Control to the application
    """
    # Startup
    logger.info("Starting Sprite Sheet Generator API")
    logger.info(f"Storage type: {settings.storage_type}")
    logger.info(f"Storage path: {settings.storage_path}")
    yield
    # Shutdown
    logger.info("Shutting down Sprite Sheet Generator API")


# Create FastAPI application
app = FastAPI(
    title="Sprite Sheet Generator API",
    description="RESTful API for generating 2D game sprite sheets using AI",
    version=settings.api_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add rate limiting state and middleware
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_exceeded_handler(
    _request: Request, exc: RateLimitExceeded
) -> JSONResponse:
    """Handle rate limit exceeded errors.

    Args:
        _request: FastAPI request (unused)
        exc: Rate limit exception

    Returns:
        JSON error response with rate limit info
    """
    return JSONResponse(
        status_code=429,
        content={
            "error": {
                "code": "RATE_LIMIT_EXCEEDED",
                "message": "Rate limit exceeded. Please try again later.",
                "details": {"limit": str(exc.detail)},
            }
        },
    )


app.add_middleware(SlowAPIMiddleware)


# Exception handlers
@app.exception_handler(SpriteAPIException)
async def sprite_api_exception_handler(
    _request: Request, exc: SpriteAPIException
) -> JSONResponse:
    """Handle custom sprite API exceptions.

    Args:
        _request: FastAPI request (unused)
        exc: Sprite API exception

    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            }
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors.

    Args:
        _request: FastAPI request (unused)
        exc: Validation exception

    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": {"errors": exc.errors()},
            }
        },
    )


# Include routers
app.include_router(users_router, prefix="/v1", tags=["Users"])
app.include_router(health_router, prefix="/v1", tags=["Health"])
app.include_router(generate_router, prefix="/v1", tags=["Generation"])
app.include_router(requests_router, prefix="/v1", tags=["Requests"])
app.include_router(assets_router, prefix="/v1", tags=["Assets"])


# Root endpoint
@app.get("/", tags=["Root"])
async def root() -> dict[str, object]:
    """Root endpoint with API information."""
    return {
        "name": "Sprite Sheet Generator API",
        "version": settings.api_version,
        "docs": "/docs",
        "health": "/v1/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "sprite.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
    )
