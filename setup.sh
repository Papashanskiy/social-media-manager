#!/bin/bash

# SocialPulse Setup Script
echo "🚀 Setting up SocialPulse - Content Publishing Service"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your Instagram API credentials."
    echo ""
    echo "📋 Required steps:"
    echo "1. Go to https://developers.facebook.com/"
    echo "2. Create a new app and add Instagram Basic Display"
    echo "3. Get your Client ID and Client Secret"
    echo "4. Add redirect URI: http://localhost:8000/auth/callback"
    echo "5. Generate a secret key: openssl rand -hex 32"
    echo "6. Update the .env file with your credentials"
    echo ""
    echo "⚠️  Please configure your .env file before continuing!"
    read -p "Press Enter after configuring .env file..."
fi

# Create uploads directory
echo "📁 Creating uploads directory..."
mkdir -p uploads

# Build and start services
echo "🐳 Building Docker containers..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check backend health
if curl -s http://localhost:8000/health | grep -q "ok"; then
    echo "✅ Backend service is healthy"
else
    echo "❌ Backend service is not responding"
fi

# Check frontend
if curl -s http://localhost:3000 &> /dev/null; then
    echo "✅ Frontend service is healthy"
else
    echo "❌ Frontend service is not responding"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📱 Your SocialPulse application is running:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "📝 Next steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Click 'Continue with Instagram' to authenticate"
echo "3. Start uploading and scheduling your content!"
echo ""
echo "🛠️  Useful commands:"
echo "   Stop services: docker-compose down"
echo "   View logs: docker-compose logs -f"
echo "   Restart: docker-compose restart"
