#!/bin/bash
# Docker deployment script
# Build and run the application using Docker Compose

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

COMMAND="${1:-up}"

case "$COMMAND" in
    up)
        echo "Starting services with Docker Compose..."
        docker compose up -d
        echo ""
        echo "Services are running!"
        echo "  Frontend: http://localhost:80"
        echo "  Backend:  http://localhost:8000"
        echo ""
        echo "To view logs: docker compose logs -f"
        echo "To stop:      ./scripts/deploy-docker.sh down"
        ;;
    down)
        echo "Stopping Docker services..."
        docker compose down
        ;;
    build)
        echo "Building Docker images..."
        docker compose build --no-cache
        ;;
    logs)
        docker compose logs -f
        ;;
    *)
        echo "Usage: $0 {up|down|build|logs}"
        exit 1
        ;;
esac
