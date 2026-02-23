# AI Agent Guidelines for Sprite

This document provides guidelines for AI agents (Claude Code, GitHub Copilot, etc.) working on this codebase.

## Project Overview

**Sprite** is an AI-powered RESTful API for generating 2D game engine sprite sheets.

### Key Facts
- **Package Manager**: `uv`
- **Python Version**: 3.11+
- **Project Layout**: src layout (`src/sprite/`)
- **Framework**: FastAPI
- **Database**: SQLite (for project/asset metadata)
- **AI Integration**: SiliconFlow API (Qwen/Qwen-Image)

## Quick Start

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --extra dev

# Start development server
uv run uvicorn sprite.main:app --reload
```

## Documentation Structure

```
/
├── index.md                    # Main documentation index
├── AGENTS.md                   # This file
│
└── docs/
    ├── introduction/           # Getting started
    │   ├── overview.md
    │   └── ...
    │
    ├── architecture/           # System design
    │   ├── adr/                # Architecture Decision Records
    │   ├── hld.md              # High Level Design
    │   ├── lld.md              # Low Level Design
    │   └── srs.md              # Software Requirements
    │
    ├── api/                    # API documentation
    │   ├── overview.md
    │   └── assets-api.md
    │
    ├── getting-started/        # Setup guides
    ├── guides/                 # User guides
    └── research/               # Research and POCs
```

## Project Structure

```
src/sprite/
├── main.py                 # FastAPI app entry point
├── api/routes/             # API endpoints
│   ├── generate.py         # POST /v1/generate
│   ├── requests.py         # GET /v1/requests/{id}
│   ├── health.py           # GET /v1/health
│   └── assets.py           # Project & Asset management
├── models/                 # Pydantic models
│   ├── requests.py         # Generation models
│   ├── quality.py          # Quality metrics
│   └── asset.py            # Project/Asset models
├── services/               # Business logic
│   ├── generation_service.py
│   ├── image_client.py     # SiliconFlow integration
│   ├── image_processor.py
│   ├── code_generator.py
│   ├── quality_assessment_service.py
│   ├── asset_service.py
│   └── asset_storage.py    # SQLite storage
├── core/                   # Configuration
│   ├── config.py
│   └── exceptions.py
├── auth/                   # Authentication
│   └── api_key.py
└── utils/                  # Utilities
```

## Development Workflow

### Running Commands

```bash
# Always use uv run
uv run python -m sprite
uv run ruff check .
uv run mypy src/
uv run pytest
```

### PM2 Test Environment

For testing backend changes in the PM2 environment:

```bash
# From project root directory
cd ..  # Go to project root

# Restart backend only
pm2 restart sprite-backend

# View backend logs
pm2 logs sprite-backend

# Check status
pm2 status sprite-backend
```

**After making code changes:**
1. Run linters: `uv run ruff format . && uv run ruff check .`
2. Run type check: `uv run mypy src/`
3. Restart PM2: `pm2 restart sprite-backend`
4. Test API at http://localhost:8000/docs

### Code Quality

Before committing:

```bash
# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Type check
uv run mypy src/

# Run tests
uv run pytest
```

### Code Style

- **Line Length**: 88 characters
- **Import Style**: isort (via ruff)
- **Type Hints**: Required (mypy strict mode)
- **Quote Style**: Double quotes

## Architecture Decisions

See `docs/architecture/adr/` for detailed decisions:

1. **ADR-001**: Technology Stack (FastAPI, Python 3.11+, SQLite)
2. **ADR-002**: API Design (Async request-response pattern)
3. **ADR-003**: Storage Strategy (SQLite + Local files)

## Key Components

### GenerationService
Orchestrates sprite generation workflow:
1. Generate images via SiliconFlow API
2. Process images (background removal)
3. Create sprite sheet
4. Generate code
5. Run quality assessment

### AssetStorage
SQLite-based storage for projects and assets:
- Projects: Container for organizing assets
- Assets: Generated sprite sheets with metadata

### API Endpoints

| Endpoint | Description |
|----------|-------------|
| POST /v1/generate | Create generation request |
| GET /v1/requests/{id} | Get request status |
| GET /v1/requests/{id}/download | Download sprite sheet |
| POST /v1/projects | Create project |
| POST /v1/projects/{id}/assets | Create asset |

## Testing Guidelines

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/sprite

# Run specific file
uv run pytest tests/test_asset_storage.py

# Run e2e tests
uv run pytest -m e2e
```

### Writing Tests

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
async def test_service():
    # Arrange
    mock_client = MagicMock()
    mock_client.generate = AsyncMock(return_value=[b"image"])

    service = MyService(client=mock_client)

    # Act
    result = await service.process()

    # Assert
    assert result is not None
```

### Test Coverage

- Target: 80%+ coverage
- Critical paths: 100% coverage
- Use `pytest-cov` to track

## Configuration

### Environment Variables

```bash
# API Configuration
SPRITE_API_HOST=0.0.0.0
SPRITE_API_PORT=8000

# SiliconFlow API
SPRITE_IMAGE_API_KEY=your_key
SPRITE_IMAGE_API_URL=https://api.siliconflow.cn/v1/images/generations
SPRITE_IMAGE_MODEL=Qwen/Qwen-Image

# Storage
SPRITE_STORAGE_PATH=./data/generated
SPRITE_ASSET_DATA_PATH=./data/assets

# Rate Limiting
SPRITE_RATE_LIMIT_REQUESTS=100
SPRITE_RATE_LIMIT_PERIOD=60

# Authentication
SPRITE_AUTH_ENABLED=false
SPRITE_API_KEYS=
```

## Important Notes for AI Agents

1. **Always use `uv run`** for commands
2. **Run linters before completing work**
3. **Follow src layout** - all code in `src/sprite/`
4. **Type hints are required** - all functions need annotations
5. **Write testable code** - use dependency injection
6. **Check documentation** - see `docs/architecture/` for design decisions

## Common Tasks

### Adding a New API Endpoint

1. Create route in `src/sprite/api/routes/`
2. Create Pydantic models in `src/sprite/models/`
3. Implement service in `src/sprite/services/`
4. Register router in `src/sprite/main.py`
5. Add tests in `tests/`

### Adding a New Service

1. Create service class in `src/sprite/services/`
2. Use dependency injection for external clients
3. Add type hints for all methods
4. Write unit tests with mocks

### Modifying Storage

1. Update `asset_storage.py` for SQLite changes
2. Update models in `asset.py` if schema changes
3. Add migration logic if needed
4. Update tests in `test_asset_storage.py`

## Related Documents

- [Architecture: HLD](docs/architecture/hld.md)
- [Architecture: LLD](docs/architecture/lld.md)
- [API Overview](docs/api/overview.md)
- [Asset API](docs/api/assets-api.md)
