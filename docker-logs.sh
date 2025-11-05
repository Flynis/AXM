#!/bin/bash

# Docker Logs Script for Trading Bot Dashboard

echo "=========================================="
echo "📋 Trading Bot Logs"
echo "=========================================="
echo ""
echo "Press Ctrl+C to exit"
echo ""

# Follow logs
docker-compose logs -f --tail=100 trading-bot
