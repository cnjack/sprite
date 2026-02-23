#!/bin/bash
# Development environment startup script
# Starts both frontend and backend services for local development

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "Starting development environment..."

# Function to cleanup background processes on exit
cleanup() {
    echo "Stopping services..."
    kill $(jobs -p) 2>/dev/null || true
}
trap cleanup EXIT

# Start backend
echo "Starting backend server..."
cd "$PROJECT_ROOT/backend"
uv run uvicorn sprite.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
sleep 2

# Start frontend
echo "Starting frontend dev server..."
cd "$PROJECT_ROOT/frontend"
pnpm install
pnpm dev &
FRONTEND_PID=$!

echo ""
echo "Development environment is ready!"
echo "  Backend API:  http://localhost:8000"
echo "  API Docs:     http://localhost:8000/docs"
echo "  Frontend:     http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop all services..."

# Wait for any process to exit
wait
