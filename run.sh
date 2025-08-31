#!/bin/bash

# Quick run script for SocialPulse
echo "🚀 Starting SocialPulse..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Running setup first..."
    ./setup.sh
    exit 0
fi

# Start services
echo "🐳 Starting Docker services..."
docker-compose up

echo "✅ SocialPulse is running!"
echo "   Frontend: http://localhost:3000"
echo "   Backend: http://localhost:8000"
