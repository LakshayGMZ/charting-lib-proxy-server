#!/bin/bash

# CORS Bypass Proxy - Production Startup Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting CORS Bypass Proxy Server...${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -r requirements.txt

# Check if .env file exists, if not copy from example
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from example...${NC}"
    cp .env.example .env
    echo -e "${RED}Please edit .env file with your configuration before running again!${NC}"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Set default values if not provided
export PORT=${PORT:-5000}
export WORKERS=${WORKERS:-4}
export LOG_LEVEL=${LOG_LEVEL:-info}

echo -e "${GREEN}Configuration:${NC}"
echo -e "  Target URL: ${TARGET_BASE_URL}"
echo -e "  Port: ${PORT}"
echo -e "  Workers: ${WORKERS}"
echo -e "  Log Level: ${LOG_LEVEL}"

# Start the server with gunicorn
echo -e "${GREEN}Starting server with Gunicorn...${NC}"
exec gunicorn \
    --config gunicorn.conf.py \
    --bind "0.0.0.0:${PORT}" \
    --workers ${WORKERS} \
    --log-level ${LOG_LEVEL} \
    app:app
