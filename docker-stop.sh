#!/bin/bash

# Docker Stop Script for Trading Bot Dashboard

echo "=========================================="
echo "🛑 Stopping Trading Bot"
echo "=========================================="
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose not found"
    exit 1
fi

# Stop containers
echo "Stopping containers..."
docker-compose stop

echo ""
echo "✅ Trading Bot stopped successfully"
echo ""
echo "To start again: ./docker-start.sh"
echo "To remove containers: docker-compose down"
echo ""
