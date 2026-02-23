#!/bin/bash
# Build script for production deployment
# Builds frontend and prepares backend for production

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "Building for production..."

# Build frontend
echo "Building frontend..."
cd "$PROJECT_ROOT/frontend"
pnpm install
pnpm build

echo "Frontend build complete!"
echo "Output: $PROJECT_ROOT/frontend/dist/"

# Sync backend dependencies (for production)
echo "Syncing backend dependencies..."
cd "$PROJECT_ROOT/backend"
uv sync --no-dev

echo ""
echo "Build complete!"
echo ""
echo "To start in production mode:"
echo "  cd backend && uv run uvicorn sprite.main:app --host 0.0.0.0 --port 8000"
