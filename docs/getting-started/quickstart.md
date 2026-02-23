# Quickstart Guide

Get started with Sprite in 5 minutes.

## Prerequisites

- Python 3.11+
- uv package manager
- SiliconFlow API key

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd sprite

# Install dependencies
uv sync
```

## Configuration

Create a `.env` file in the project root:

```bash
# Required
SPRITE_IMAGE_API_KEY=your_siliconflow_api_key

# Optional (defaults shown)
SPRITE_API_HOST=0.0.0.0
SPRITE_API_PORT=8000
SPRITE_STORAGE_PATH=./data/generated
SPRITE_ASSET_DATA_PATH=./data/assets
```

Get your API key from [SiliconFlow](https://cloud.siliconflow.cn/).

## Running the Server

```bash
# Development mode
uv run uvicorn sprite.main:app --reload

# Production mode
uv run uvicorn sprite.main:app --host 0.0.0.0 --port 8000
```

The API will be available at http://localhost:8000.

## Basic Usage

### 1. Generate Sprites

```bash
curl -X POST http://localhost:8000/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A pixel art wizard with magic staff",
    "sprite_count": 4,
    "sprite_size": {"width": 64, "height": 64},
    "style": "pixel-art",
    "output_formats": ["json", "go"]
  }'
```

Response:
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "created_at": "2026-02-19T12:00:00Z"
}
```

### 2. Check Status

```bash
curl http://localhost:8000/v1/requests/550e8400-e29b-41d4-a716-446655440000
```

### 3. Download Sprite Sheet

```bash
curl http://localhost:8000/v1/requests/550e8400-e29b-41d4-a716-446655440000/download \
  --output sprite_sheet.png
```

## Project & Asset Management

### Create a Project

```bash
curl -X POST http://localhost:8000/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name": "My Game Sprites", "description": "Character sprites for my game"}'
```

### Create an Asset

```bash
curl -X POST http://localhost:8000/v1/projects/{project_id}/assets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Knight Walk Animation",
    "prompt": "A knight walking animation",
    "sprite_count": 8,
    "sprite_width": 64,
    "sprite_height": 64
  }'
```

## Running Tests

```bash
# Run all tests
uv run pytest tests/ -v

# Run with coverage
uv run pytest tests/ --cov=src/sprite --cov-report=html

# Run specific test file
uv run pytest tests/test_asset_storage.py -v
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Next Steps

- [Overview](overview.md) - Project overview
- [Features](features.md) - Feature details
- [API Overview](../api/overview.md) - API reference
- [Architecture](../architecture/hld.md) - System design
