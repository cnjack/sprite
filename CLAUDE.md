# Claude Code Guidelines for Sprite

This document provides quick reference for Claude Code when working on the Sprite project.

## Important: Read This First

**Before making any changes, read the main [AGENTS.md](AGENTS.md) file** which contains comprehensive guidelines for all AI agents working on this codebase.

For specific changes, also read the relevant sub-guidelines:
- **Backend changes**: Read [`backend/AGENTS.md`](backend/AGENTS.md) first
- **Frontend changes**: Read [`frontend/AGENTS.md`](frontend/AGENTS.md) first

## Quick Reference

### Project Structure
- **Backend**: `backend/` - Python FastAPI REST API (uses `uv` package manager)
- **Frontend**: `frontend/` - Vue 3 TypeScript app (uses `pnpm` package manager)

### Key Commands

#### Backend (using `uv`)
```bash
cd backend
uv sync                    # Install dependencies
uv run uvicorn sprite.main:app --reload  # Dev server
uv run pytest              # Run tests
uv run ruff format .       # Format code
uv run ruff check .        # Lint code
```

#### Frontend (using `pnpm`)
```bash
cd frontend
pnpm install               # Install dependencies
pnpm dev                   # Dev server
pnpm build                 # Production build
pnpm lint                  # Lint code
pnpm type-check            # Type check
```

#### PM2 (Test Environment)
```bash
pm2 restart ecosystem.config.js   # Restart all services
pm2 logs                          # View logs
pm2 monit                         # Monitor resources
```

### Development URLs
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend (dev): http://localhost:5173
- Frontend (PM2): http://localhost:3000

## Workflow

1. **Before coding**: Read AGENTS.md and relevant sub-guidelines
2. **Make changes**: Follow existing patterns in the codebase
3. **Test**: Run linters and tests before committing
4. **PM2 testing**: Restart services with `pm2 restart ecosystem.config.js`
5. **Verify**: Check logs with `pm2 logs` if issues arise

## Documentation

- [Main AGENTS.md](AGENTS.md) - Master guidelines for all AI agents
- [Backend AGENTS.md](backend/AGENTS.md) - Python/FastAPI specific guidelines
- [Frontend AGENTS.md](frontend/AGENTS.md) - Vue/TypeScript specific guidelines
- [Architecture Overview](docs/architecture/hld.md) - High-level design
- [API Documentation](docs/api/overview.md) - API reference
