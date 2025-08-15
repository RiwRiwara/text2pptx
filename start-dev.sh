#!/bin/bash

# GenClip Development Startup Script

echo "🚀 Starting GenClip Development Environment"
echo "=========================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start databases with Docker Compose
echo "📦 Starting databases (PostgreSQL, Redis, Qdrant, MinIO)..."
docker-compose -f docker-compose.dev.yml up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo "🔍 Checking service health..."
docker-compose -f docker-compose.dev.yml ps

# Install/update Python dependencies
echo "📚 Installing Python dependencies..."
poetry install

# Copy environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.web.example .env
    echo "⚠️  Please edit .env file with your Azure AI credentials"
fi

# Create directories
echo "📁 Creating required directories..."
mkdir -p uploads output

echo ""
echo "✅ Development environment is ready!"
echo ""
echo "🌐 Available services:"
echo "   - PostgreSQL: localhost:5432"
echo "   - Redis: localhost:6379"
echo "   - Qdrant: localhost:6333"
echo "   - MinIO: localhost:9000 (admin: localhost:9001)"
echo ""
echo "🚀 To start the web application:"
echo "   poetry run genclip-web"
echo ""
echo "🔧 To run CLI commands:"
echo "   poetry run genclip ai \"your prompt here\""
echo "   poetry run genclip test-ai"
echo ""
echo "🛑 To stop services:"
echo "   docker-compose -f docker-compose.dev.yml down"
echo ""
echo "📖 Web interface will be available at: http://localhost:8000"
