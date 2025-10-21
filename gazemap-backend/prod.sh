#!/bin/bash
# GazeMap Production Deployment Script
# This script builds and deploys the application in production mode

set -e  # Exit on any error

echo "🚀 Deploying GazeMap to Production"
echo "==================================="

# Function to handle errors
error_handler() {
    echo "❌ Deployment failed at line $1"
    echo "🔍 Check the logs above for more details"
    exit 1
}

# Set trap to catch errors
trap 'error_handler $LINENO' ERR

# Check if required production files exist
echo "🔍 Checking production requirements..."

if [ ! -f "secrets/postgres_password.txt" ]; then
    echo "❌ Production database password not found!"
    echo "   Please create the file: secrets/postgres_password.txt"
    echo "   with your production PostgreSQL password"
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "❌ Environment configuration not found!"
    echo "   Please create .env file with production settings"
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create production secrets directory if it doesn't exist
mkdir -p secrets

# Backup current environment (optional)
if [ -f "docker-compose.yml" ]; then
    echo "💾 Backing up current docker-compose configuration..."
    cp docker-compose.yml docker-compose.yml.backup 2>/dev/null || true
fi

# Build production images
echo "🏗️  Building production images..."
echo "   This may take several minutes on first run..."

docker-compose -f docker-compose.yml -f docker-compose.prod.yml build --no-cache

if [ $? -ne 0 ]; then
    echo "❌ Failed to build production images"
    exit 1
fi

echo "✅ Production images built successfully"

# Start production services
echo "🚀 Starting production services..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Wait for services to start
echo "⏳ Waiting for production deployment..."
sleep 30

# Health checks
echo "🔍 Running health checks..."

# Check database
if docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps db | grep -q "healthy"; then
    echo "✅ Database is healthy"
else
    echo "❌ Database health check failed"
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs db
    exit 1
fi

# Check Redis
if docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps redis | grep -q "healthy"; then
    echo "✅ Redis is healthy"
else
    echo "❌ Redis health check failed"
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs redis
    exit 1
fi

# Check backend API
if curl -f --max-time 10 http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API health check failed"
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs backend
    exit 1
fi

# Run database migrations if needed (uncomment when alembic is configured)
# echo "🗄️  Running database migrations..."
# docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec backend alembic upgrade head

echo ""
echo "✅ Production deployment complete!"
echo "==================================="
echo "🔗 Production URLs:"
echo "   📊 Backend API:     http://localhost:8000"
echo "   📊 API Docs:        http://localhost:8000/docs"
echo "   🗄️  Database:        Internal only (not exposed)"
echo "   🔄 Redis:           Internal only (not exposed)"
echo ""
echo "🛠️  Production Management Commands:"
echo "   📋 View logs:        docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f [service]"
echo "   📊 View status:      docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps"
echo "   🔄 Restart service:  docker-compose -f docker-compose.yml -f docker-compose.prod.yml restart [service]"
echo "   🛑 Stop all:         docker-compose -f docker-compose.yml -f docker-compose.prod.yml down"
echo "   📈 Monitor resources: docker stats"
echo ""
echo "🔒 Security Notes:"
echo "   - Database and Redis are not exposed externally"
echo "   - All services run with resource limits"
echo "   - Secrets are managed via Docker secrets"
echo "   - Non-root user is used for backend service"
echo ""
echo "📝 Next Steps:"
echo "   1. Configure reverse proxy (nginx/caddy) for SSL and load balancing"
echo "   2. Set up monitoring (Prometheus/Grafana)"
echo "   3. Configure backup strategy for database"
echo "   4. Set up log aggregation"
echo ""
echo "💡 Production environment is now running in the background."