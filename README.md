# Sprite - AI Sprite Sheet Generator

> Transform your ideas into professional game sprites using AI

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node Version](https://img.shields.io/badge/node-20+-green.svg)](https://nodejs.org/)
[![Code Style](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

## What is Sprite?

Sprite is an AI-powered web application that generates high-quality 2D sprite sheets for game engines. Simply describe what you need, and let AI create game-ready assets in seconds.

![Home Page](docs/screenshot/home_page.png)

### Why Use Sprite?

- **No Art Skills Needed** - Generate professional sprites from text descriptions
- **Save Time** - Create complete sprite sheets in minutes, not hours
- **JSON Metadata Export** - Export sprite sheet metadata in standard JSON format
- **Consistent Quality** - AI ensures uniform style and sizing across all frames
- **Built-in Quality Metrics** - Automatic assessment of frame and color consistency

## Key Features

### AI-Powered Generation
Describe your character or object in plain English, and our AI generates a complete sprite sheet with multiple frames for animation.

![Generate Sprite](docs/screenshot/generate_image.png)

### Project Management
Organize your sprites into projects and assets. Keep all your game assets in one place.

### JSON Metadata Export
Export sprite sheet metadata in standard JSON format, ready to use in your game projects.

### Style Options
Choose from different art styles including pixel art, with more styles being added.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- pnpm (`npm install -g pnpm`)
- uv (`curl -LsSf https://astral.sh/uv/install.sh | sh`)

### Development

```bash
# Start both frontend and backend
./scripts/dev.sh
```

Services will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

For detailed setup instructions, see the [Quick Start Guide](docs/getting-started/quickstart.md).

## Deployment

### Docker (Production)

```bash
export SPRITE_IMAGE_API_KEY=your_api_key
docker compose up -d
```

### PM2 (Test Environment)

```bash
./scripts/deploy-pm2.sh start
pm2 status
pm2 logs
```

## Documentation

| Document | Description |
|----------|-------------|
| [Introduction](docs/introduction/overview.md) | Project overview and features |
| [Quick Start](docs/getting-started/quickstart.md) | Get started in 5 minutes |
| [API Reference](docs/api/overview.md) | Complete API documentation |
| [Architecture](docs/architecture/hld.md) | System design and components |
| [AGENTS.md](AGENTS.md) | Guidelines for AI agents |

## Project Structure

```
sprite/
├── backend/              # Python FastAPI backend
├── frontend/             # Vue 3 TypeScript frontend
├── docs/                 # Documentation
├── scripts/              # Deployment scripts
└── docker-compose.yml    # Docker deployment
```

## Development

### Backend

```bash
cd backend
uv run pytest        # Run tests
uv run ruff format . # Format code
uv run ruff check .  # Lint code
```

### Frontend

```bash
cd frontend
pnpm dev        # Development server
pnpm build      # Production build
pnpm lint       # Lint code
```

## License

MIT
