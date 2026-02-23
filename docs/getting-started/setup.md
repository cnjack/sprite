# Setup Guide

## Prerequisites

- Python 3.11+
- uv package manager
- SiliconFlow API key

## Installation

```bash
uv sync
```

## Configuration

Create `.env` file:

```bash
SPRITE_IMAGE_API_KEY=your_key
```

## Run

```bash
uv run uvicorn sprite.main:app --reload
```

## Next Steps

- [Quick Start](quickstart.md)
- [API Reference](../api/overview.md)
