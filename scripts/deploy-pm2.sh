#!/bin/bash
# PM2 deployment script for test environment
# Uses PM2 to manage both frontend and backend processes

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

COMMAND="${1:-start}"

case "$COMMAND" in
    start)
        echo "Starting services with PM2..."

        # Build frontend first
        echo "Building frontend..."
        cd "$PROJECT_ROOT/frontend"
        pnpm install
        pnpm build

        # Start with PM2
        cd "$PROJECT_ROOT"
        pm2 start ecosystem.config.js

        echo ""
        echo "Services started with PM2!"
        echo "  Frontend: http://localhost:3000"
        echo "  Backend:  http://localhost:8000"
        echo ""
        echo "PM2 commands:"
        echo "  pm2 status         - View process status"
        echo "  pm2 logs           - View logs"
        echo "  pm2 monit          - Monitor resources"
        echo "  pm2 restart all    - Restart all processes"
        echo "  pm2 stop all       - Stop all processes"
        ;;
    stop)
        echo "Stopping PM2 services..."
        pm2 stop ecosystem.config.js
        ;;
    restart)
        echo "Restarting PM2 services..."
        pm2 restart ecosystem.config.js
        ;;
    delete)
        echo "Deleting PM2 processes..."
        pm2 delete ecosystem.config.js
        ;;
    logs)
        pm2 logs
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|delete|logs}"
        exit 1
        ;;
esac
