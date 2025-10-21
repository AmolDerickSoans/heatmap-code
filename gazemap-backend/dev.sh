#!/bin/bash
# GazeMap Development Environment Startup Script
# This script starts all services in development mode with hot reload and debugging enabled

set -e  # Exit on any error

echo "🚀 Starting GazeMap Development Environment"
echo "=========================================="

# Function to cleanup background processes on script exit
cleanup() {
    echo ""
    echo "🛑 Stopping development environment..."
    # Stop all docker-compose services
    docker-compose -f docker-compose.yml -f docker-compose.override.yml down 2>/dev/null || true
    # Kill any remaining frontend processes
    pkill -f "next dev" 2>/dev/null || true
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup EXIT INT TERM

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    echo "   On macOS: Open Docker Desktop"
    echo "   On Linux: sudo systemctl start docker"
    exit 1
fi

# Check if required files exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "⚠️  Please edit .env file with your configuration before continuing"
        echo "   Press Enter to continue with default settings, or Ctrl+C to exit"
        read -r || true
    else
        echo "❌ .env.example not found. Please create .env file manually."
        exit 1
    fi
fi

# Create secrets directory for development (if needed)
mkdir -p secrets
if [ ! -f "secrets/postgres_password.txt" ]; then
    echo "🔐 Creating development database password..."
    echo "postgres" > secrets/postgres_password.txt
fi

# Start infrastructure services (database and Redis)
echo "🐳 Starting infrastructure services (PostgreSQL, Redis)..."
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d db redis

# Wait for infrastructure services to be healthy
echo "⏳ Waiting for infrastructure services to be ready..."
sleep 15

# Check if services are healthy
if ! docker-compose -f docker-compose.yml -f docker-compose.override.yml ps db | grep -q "healthy\|running"; then
    echo "❌ Database service failed to start properly"
    docker-compose -f docker-compose.yml -f docker-compose.override.yml logs db
    exit 1
fi

if ! docker-compose -f docker-compose.yml -f docker-compose.override.yml ps redis | grep -q "healthy\|running"; then
    echo "❌ Redis service failed to start properly"
    docker-compose -f docker-compose.yml -f docker-compose.override.yml logs redis
    exit 1
fi

# Start backend API server
echo "🔧 Starting backend API server..."
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d backend

# Wait for backend to be healthy
echo "⏳ Waiting for backend API to be ready..."
sleep 20

# Check if backend is healthy
if ! docker-compose -f docker-compose.yml -f docker-compose.override.yml ps backend | grep -q "healthy\|running"; then
    echo "❌ Backend service failed to start properly"
    docker-compose -f docker-compose.yml -f docker-compose.override.yml logs backend
    exit 1
fi

# Test backend health endpoint
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "⚠️  Backend health check failed, but service appears to be running"
fi

# Start frontend applications
echo "🌐 Starting frontend applications..."

# Start landing page (gazemap-frontend)
if [ -d "gazemap-frontend" ]; then
    echo "📄 Starting landing page..."
    cd gazemap-frontend
    PORT=3000 npm run dev > ../frontend.log 2>&1 &
    LANDING_PID=$!
    cd ..
else
    echo "⚠️  gazemap-frontend directory not found, skipping landing page"
fi

# Wait a moment for landing page to start
sleep 3

# Start SaaS dashboard (gazemap-saas)
if [ -d "gazemap-saas" ]; then
    echo "💼 Starting SaaS dashboard..."
    cd gazemap-saas
    PORT=3001 npm run dev > ../saas.log 2>&1 &
    SAAS_PID=$!
    cd ..
else
    echo "⚠️  gazemap-saas directory not found, skipping SaaS dashboard"
fi

# Wait for frontends to start
sleep 10

# Final status check
echo ""
echo "✅ Development environment is ready!"
echo "====================================="
echo "🔗 Service URLs:"
echo "   📊 Backend API:     http://localhost:8000"
echo "   📊 API Docs:        http://localhost:8000/docs"
echo "   🗄️  Database:        localhost:5434 (postgres/postgres)"
echo "   🔄 Redis:           localhost:6380"
if [ -d "gazemap-frontend" ]; then
    echo "   🌐 Landing Page:    http://localhost:3000"
fi
if [ -d "gazemap-saas" ]; then
    echo "   💼 SaaS Dashboard:  http://localhost:3001"
fi
echo ""
echo "🛠️  Development Commands:"
echo "   📋 View logs:        docker-compose -f docker-compose.yml -f docker-compose.override.yml logs -f"
echo "   🛑 Stop all:         docker-compose -f docker-compose.yml -f docker-compose.override.yml down"
echo "   🔄 Restart backend:  docker-compose -f docker-compose.yml -f docker-compose.override.yml restart backend"
echo ""
echo "💡 The development environment will continue running in the background."
echo "   Press Ctrl+C to stop all services and exit."

# Wait for user interrupt
wait