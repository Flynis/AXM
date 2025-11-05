#!/bin/bash

# Docker Start Script for Trading Bot Dashboard

set -e

echo "=========================================="
echo "🐳 Starting Trading Bot with Docker"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "Please install Docker from: https://www.docker.com/get-started"
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Error: Docker is not running"
    echo "Please start Docker Desktop"
    exit 1
fi

echo "✓ Docker is installed and running"
echo ""

# Check if config.py exists
if [ ! -f "config.py" ]; then
    echo "⚠️  Warning: config.py not found!"
    echo ""
    echo "Please create config.py with your Binance API credentials:"
    echo "  cp config.py.template config.py"
    echo "  # Then edit config.py with your API keys"
    echo ""
    read -p "Continue anyway? (y/n): " continue_anyway
    if [ "$continue_anyway" != "y" ]; then
        exit 1
    fi
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Check if .env file exists, if not copy from example
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "📝 Creating .env file from template..."
        cp .env.example .env
        echo "✓ .env file created"
        echo ""
    fi
fi

echo "🔨 Building Docker image..."
docker-compose build

echo ""
echo "🚀 Starting containers..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 5

# Check if container is running
if docker-compose ps | grep -q "trading-bot-dashboard"; then
    echo ""
    echo "=========================================="
    echo "✅ Trading Bot Started Successfully!"
    echo "=========================================="
    echo ""
    echo "📊 Dashboard URL: http://localhost:5000"
    echo ""
    echo "📡 API Endpoints:"
    echo "   http://localhost:5000/api/status"
    echo "   http://localhost:5000/api/positions"
    echo "   http://localhost:5000/api/health"
    echo ""
    echo "📋 Useful Commands:"
    echo "   docker-compose logs -f          # View logs"
    echo "   docker-compose ps               # Check status"
    echo "   docker-compose stop             # Stop bot"
    echo "   docker-compose restart          # Restart bot"
    echo "   docker-compose down             # Stop and remove"
    echo ""
    echo "🔍 To view logs in real-time:"
    echo "   docker-compose logs -f trading-bot"
    echo ""
else
    echo ""
    echo "❌ Error: Container failed to start"
    echo "Check logs with: docker-compose logs"
    exit 1
fi
