# AI Agent Guidelines for Sprite

This document provides guidelines for AI agents (Claude Code, GitHub Copilot, etc.) working on this codebase.

## Project Overview

**Sprite** is a full-stack web application for generating 2D game sprite sheets using AI. The project consists of:

- **Backend**: Python FastAPI REST API (AI-powered sprite generation)
- **Frontend**: Vue 3 TypeScript web application

### Key Facts
- **Monorepo Structure**: Frontend and backend in separate directories
- **Backend Package Manager**: `uv`
- **Frontend Package Manager**: `pnpm`
- **Python Version**: 3.11+
- **Node Version**: 20+

## Project Structure

```
sprite/
├── backend/                 # Python FastAPI backend
│   ├── src/sprite/          # Source code (src layout)
│   ├── tests/               # Test files
│   ├── pyproject.toml       # Python dependencies
│   ├── uv.lock              # Lock file
│   └── AGENTS.md            # Backend-specific guidelines
│
├── frontend/                # Vue 3 TypeScript frontend
│   ├── src/                 # Source code
│   ├── package.json         # Node dependencies
│   ├── vite.config.ts       # Vite configuration
│   └── AGENTS.md            # Frontend-specific guidelines
│
├── docs/                    # Documentation
│   ├── api/                 # API documentation
│   ├── architecture/        # Architecture docs
│   └── getting-started/     # Setup guides
│
├── scripts/                 # Deployment and utility scripts
│   ├── dev.sh               # Development startup
│   ├── build.sh             # Production build
│   ├── deploy-docker.sh     # Docker deployment
│   └── deploy-pm2.sh        # PM2 deployment
│
├── docker-compose.yml       # Docker Compose (simple)
├── docker-compose.prod.yml  # Docker Compose (production with Caddy)
├── ecosystem.config.js      # PM2 configuration
├── Caddyfile                # Caddy reverse proxy config
└── README.md                # Project overview
```

## Quick Start

### Development Environment

```bash
# Start both frontend and backend
./scripts/dev.sh

# Or start individually:
# Backend
cd backend && uv run uvicorn sprite.main:app --reload

# Frontend (in another terminal)
cd frontend && pnpm dev
```

Services:
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:5173

### Test Environment (PM2)

```bash
# Start with PM2
./scripts/deploy-pm2.sh start

# View status
pm2 status

# View logs
pm2 logs
```

### Production Environment (Docker)

```bash
# Simple deployment (without Caddy)
./scripts/deploy-docker.sh up

# Production deployment (with Caddy)
docker compose -f docker-compose.prod.yml up -d
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | FastAPI |
| Backend Language | Python 3.11+ |
| Backend Package Manager | uv |
| Frontend Framework | Vue 3 |
| Frontend Language | TypeScript |
| Frontend Build Tool | Vite |
| Frontend Styling | UnoCSS |
| AI Integration | SiliconFlow (Qwen/Qwen-Image) |
| Database | SQLite |
| Image Processing | Pillow, scikit-image |

## Development Workflow

### Working with AI Agents

**Important**: AI agents should read the appropriate AGENTS.md file before making changes:

1. **For backend changes**: Read `backend/AGENTS.md` first
2. **For frontend changes**: Read `frontend/AGENTS.md` first

These sub-documents contain detailed guidelines specific to each part of the stack.

### Backend Commands

```bash
cd backend

# Install dependencies
uv sync

# Install with dev dependencies
uv sync --extra dev

# Start development server
uv run uvicorn sprite.main:app --reload

# Run tests
uv run pytest

# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Type check
uv run mypy src/
```

### Frontend Commands

```bash
cd frontend

# Install dependencies
pnpm install

# Start development server
pnpm dev

# Build for production
pnpm build

# Preview production build
pnpm preview

# Type check
pnpm type-check

# Lint
pnpm lint
```

### PM2 Test Environment Workflow

For testing changes in the PM2 environment:

```bash
# After making code changes, restart PM2 services

# Option 1: Restart all services
pm2 restart ecosystem.config.js

# Option 2: Restart specific service
pm2 restart sprite-backend    # Backend only
pm2 restart sprite-frontend   # Frontend only

# Option 3: Stop and start
pm2 stop ecosystem.config.js && pm2 start ecosystem.config.js

# View status
pm2 status

# View logs (follow)
pm2 logs

# Monitor resources
pm2 monit
```

**Typical workflow after code changes:**

1. Make changes to backend or frontend code
2. Run linters/type checks locally
3. Restart PM2: `pm2 restart ecosystem.config.js`
4. Test at http://localhost:3000 (frontend via PM2)
5. View logs if issues: `pm2 logs`

## Deployment

### Docker (Production)

```bash
# Build and start
docker compose up -d

# View logs
docker compose logs -f

# Stop
docker compose down
```

### PM2 (Test/Development)

```bash
# Start all services
pm2 start ecosystem.config.js

# Restart after code changes
pm2 restart ecosystem.config.js

# Restart specific service
pm2 restart sprite-backend    # Backend only
pm2 restart sprite-frontend   # Frontend only

# Monitor
pm2 monit

# Stop
pm2 stop ecosystem.config.js

# Delete all processes
pm2 delete ecosystem.config.js
```

**PM2 Services:**
- `sprite-backend`: FastAPI backend on port 8000
- `sprite-frontend`: Vue frontend on port 3000

### Caddy (Production Traffic)

Caddy handles:
- HTTPS (automatic with Let's Encrypt)
- Reverse proxy to frontend (port 80)
- Reverse proxy to backend (/v1/*)
- Gzip compression

## Architecture

```
                    ┌─────────────────────────────────────┐
                    │           Production                │
                    │                                     │
    Internet ──────►│  Caddy (443/80)                    │
                    │       │                             │
                    │       ├── /v1/* ──► Backend :8000  │
                    │       │                             │
                    │       └── /* ─────► Frontend :80   │
                    │                                     │
                    └─────────────────────────────────────┘

                    ┌─────────────────────────────────────┐
                    │           Test/Development          │
                    │                                     │
    Browser ───────►│  Vite Dev Server :5173             │
                    │       │                             │
                    │       └── /v1/* ──► Backend :8000  │
                    │                                     │
                    └─────────────────────────────────────┘
```

## Important Notes for AI Agents

1. **Read sub-documents first**:
   - `backend/AGENTS.md` for backend changes
   - `frontend/AGENTS.md` for frontend changes
2. **Use correct package managers**: `uv` for backend, `pnpm` for frontend
3. **Respect directory structure**: Keep backend and frontend separate
4. **Run linters before committing**: Both `ruff` and `pnpm lint`
5. **Test changes**: Run tests in both frontend and backend
6. **Restart PM2 after changes**: `pm2 restart ecosystem.config.js` for immediate testing
7. **Check documentation**: See `docs/` for architecture decisions

## Common Tasks

### Adding a New Feature

1. Design API in backend
2. Implement backend logic with tests
3. Add API client in frontend
4. Create UI components
5. Update documentation

### Modifying Deployment

1. Update `docker-compose.yml` or `ecosystem.config.js`
2. Update `Caddyfile` if routing changes
3. Test deployment locally
4. Update `README.md` if needed

## Related Documents

- [Backend AGENTS.md](backend/AGENTS.md) - Python/FastAPI guidelines
- [Frontend AGENTS.md](frontend/AGENTS.md) - Vue/TypeScript guidelines
- [Architecture Overview](docs/architecture/hld.md)
- [API Documentation](docs/api/overview.md)
- [Getting Started](docs/getting-started/quickstart.md)
