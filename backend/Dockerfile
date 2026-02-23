# Backend Dockerfile for Sprite API
# Multi-stage build for optimized production image

# Build stage
FROM python:3.11-slim AS builder

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Production stage
FROM python:3.11-slim AS production

WORKDIR /app

# Copy uv from builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application code
COPY src/ ./src/

# Create data directories
RUN mkdir -p /app/data/assets /app/data/generated

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH"
ENV SPRITE_STORAGE_PATH=/app/data/generated
ENV SPRITE_ASSET_DATA_PATH=/app/data/assets

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/v1/health').raise_for_status()" || exit 1

# Run the application
CMD ["uvicorn", "sprite.main:app", "--host", "0.0.0.0", "--port", "8000"]
