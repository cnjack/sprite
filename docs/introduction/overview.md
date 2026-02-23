# Project Overview

## What is Sprite?

Sprite is an AI-powered RESTful API for generating 2D game engine sprite sheets. It leverages SiliconFlow's AI models to transform text prompts into production-ready sprite assets.

## Problem Statement

Creating sprite sheets for games is time-consuming:
- Manual drawing of each frame
- Background removal for transparency
- Arranging sprites in optimal layouts
- Writing code for game engines

Sprite automates this entire workflow with AI.

## Solution

1. **Generate Images** - AI creates sprites from text descriptions
2. **Process Images** - Automatic background removal, transparency
3. **Create Sprite Sheets** - Optimal grid layout
4. **Manage Assets** - Projects and assets organization

## Key Features

| Feature | Description |
|---------|-------------|
| AI Generation | Text-to-image via SiliconFlow |
| Background Removal | Automatic transparency |
| Quality Metrics | SSIM/PSNR frame consistency |
| Asset Management | Projects and assets with SQLite |

## Target Users

- **Indie Game Developers** - Rapid prototyping
- **Game Studios** - Accelerate asset pipeline
- **Game Designers** - Visualize concepts
- **Educators** - Teaching game dev

## Technology Stack

| Component | Technology |
|-----------|------------|
| Framework | FastAPI |
| Language | Python 3.11+ |
| AI Model | SiliconFlow (Qwen) |
| Image Processing | Pillow, rembg |
| Database | SQLite |
| Testing | pytest |

## Design Principles

1. **Async-First** - All I/O uses async/await
2. **Type-Safe** - Strict typing with mypy
3. **Validated** - Pydantic for all inputs
4. **Documented** - Auto OpenAPI docs
5. **Tested** - 80%+ coverage target

## Project Status

| Phase | Status | Description |
|-------|--------|-------------|
| Phase 1 | ✅ Complete | Core generation |
| Phase 2 | ✅ Complete | Quality & asset management |
| Phase 3 | 📋 Planned | Webhooks, cloud storage |

## Next Steps

- [Quickstart](quickstart.md) - Get started
- [Features](features.md) - Feature details
- [Architecture](../architecture/hld.md) - System design
