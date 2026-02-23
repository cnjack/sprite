#!/bin/bash
# Sprite Frontend & Backend Development Startup Script

echo "=== Sprite Development Environment Setup ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env exists in backend
if [ ! -f "backend/.env" ]; then
    echo -e "${YELLOW}Creating backend .env file from .env.example...${NC}"
    cp backend/.env.example backend/.env

    # Generate SECRET_KEY for JWT
    if command -v python3 &> /dev/null; then
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
        sed -i.bak "s/SPRITE_SECRET_KEY=/SPRITE_SECRET_KEY=$SECRET_KEY/" backend/.env
        rm backend/.env.bak 2>/dev/null
        echo -e "${GREEN}Generated SECRET_KEY for JWT authentication${NC}"
    else
        echo -e "${YELLOW}Warning: python3 not found. Please manually set SPRITE_SECRET_KEY in backend/.env${NC}"
    fi
fi

# Run database migration
echo ""
echo -e "${YELLOW}Running database migration...${NC}"
cd backend
if command -v uv &> /dev/null; then
    uv run python scripts/migrate_to_users.py
else
    echo -e "${RED}Error: uv not found. Please install uv first.${NC}"
    exit 1
fi
cd ..

echo ""
echo -e "${GREEN}=== Setup Complete! ===${NC}"
echo ""
echo "To start the development environment:"
echo ""
echo "1. Start the backend:"
echo "   cd backend"
echo "   uv run uvicorn sprite.main:app --reload"
echo ""
echo "2. Start the frontend (in another terminal):"
echo "   cd frontend"
echo "   pnpm dev"
echo ""
echo "Then visit: http://localhost:5173"
echo ""
echo -e "${YELLOW}Note: Make sure to configure your API keys in backend/.env${NC}"
