#!/bin/bash

# Julius AI CSV Agent - Quick Setup Script
# This script helps you set up the application quickly

set -e

echo "======================================"
echo "Julius AI CSV Agent - Quick Setup"
echo "======================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    echo "Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    echo "Please install Docker Compose first: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose are installed${NC}"
echo ""

# Check if .env files exist
if [ -f "backend/.env" ]; then
    echo -e "${YELLOW}Warning: backend/.env already exists${NC}"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Keeping existing backend/.env"
        SKIP_BACKEND_ENV=1
    fi
fi

if [ -z "$SKIP_BACKEND_ENV" ]; then
    echo ""
    echo "Step 1: Setting up backend/.env"
    echo "================================"

    # Copy example env
    cp backend/.env.example backend/.env

    # Ask for OpenRouter API key
    echo ""
    echo -e "${YELLOW}You need an OpenRouter API key${NC}"
    echo "Get one at: https://openrouter.ai/keys"
    echo ""
    read -p "Enter your OpenRouter API key: " OPENROUTER_KEY

    # Generate secret key
    echo ""
    echo "Generating secret key..."
    SECRET_KEY=$(openssl rand -hex 32)

    # Update .env file
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/OPENROUTER_API_KEY=.*/OPENROUTER_API_KEY=$OPENROUTER_KEY/" backend/.env
        sed -i '' "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" backend/.env
    else
        # Linux
        sed -i "s/OPENROUTER_API_KEY=.*/OPENROUTER_API_KEY=$OPENROUTER_KEY/" backend/.env
        sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" backend/.env
    fi

    echo -e "${GREEN}✓ backend/.env configured${NC}"
fi

# Setup root .env for Docker Compose
if [ -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env already exists${NC}"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Keeping existing .env"
        SKIP_ROOT_ENV=1
    fi
fi

if [ -z "$SKIP_ROOT_ENV" ]; then
    echo ""
    echo "Step 2: Setting up Docker Compose .env"
    echo "======================================"

    # Generate database password
    DB_PASSWORD=$(openssl rand -hex 16)

    # Get OpenRouter key from backend/.env if exists
    if [ -f "backend/.env" ]; then
        OPENROUTER_KEY=$(grep OPENROUTER_API_KEY backend/.env | cut -d '=' -f2)
        SECRET_KEY=$(grep SECRET_KEY backend/.env | cut -d '=' -f2)
    fi

    # Create .env file
    cat > .env << EOF
DB_PASSWORD=$DB_PASSWORD
OPENROUTER_API_KEY=$OPENROUTER_KEY
SECRET_KEY=$SECRET_KEY
CORS_ORIGINS=http://localhost:3000
EOF

    echo -e "${GREEN}✓ Docker Compose .env configured${NC}"
fi

echo ""
echo "Step 3: Starting Docker containers"
echo "==================================="
echo ""

# Start Docker Compose
docker-compose up -d

echo ""
echo "Waiting for services to start..."
sleep 10

# Check if containers are running
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}✓ Containers started successfully${NC}"
else
    echo -e "${RED}Error: Some containers failed to start${NC}"
    echo "Check logs with: docker-compose logs"
    exit 1
fi

echo ""
echo "Step 4: Initializing database"
echo "=============================="
echo ""

# Initialize database
docker-compose exec -T backend python init_db.py

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Database initialized${NC}"
else
    echo -e "${RED}Error: Database initialization failed${NC}"
    exit 1
fi

echo ""
echo "Step 5: Creating test user"
echo "=========================="
echo ""

# Create test user
docker-compose exec -T backend python scripts/create_test_user.py

echo ""
echo "======================================"
echo -e "${GREEN}✓ Setup completed successfully!${NC}"
echo "======================================"
echo ""
echo "Your application is running!"
echo ""
echo "API URL: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/health"
echo ""
echo "Test credentials:"
echo "  Email: test@example.com"
echo "  Password: test123"
echo ""
echo "Next steps:"
echo "  1. Test the API: docker-compose exec backend python scripts/test_api.py"
echo "  2. View logs: docker-compose logs -f"
echo "  3. Create frontend using docs/LOVABLE_PROMPT.md"
echo ""
echo "Useful commands:"
echo "  Stop: docker-compose down"
echo "  Restart: docker-compose restart"
echo "  Logs: docker-compose logs -f backend"
echo ""
echo -e "${GREEN}Happy analyzing! 🎉${NC}"
