# GazeMap Docker Setup Guide

This guide explains how to run the GazeMap application using Docker for both development and production environments.

## 🏗️ Architecture Overview

The application consists of multiple services:

- **Backend API** (FastAPI) - Port 8000
- **PostgreSQL Database** - Port 5434 (dev) / internal (prod)
- **Redis Cache** - Port 6380 (dev) / internal (prod)
- **Frontend Applications** (Next.js)
  - Landing Page - Port 3000
  - SaaS Dashboard - Port 3001

## 🚀 Quick Start

### Development Environment

```bash
# Start all services with hot reload
./dev.sh
```

This will:
- Start PostgreSQL and Redis containers
- Build and start the backend API with hot reload
- Start frontend applications
- Provide access to all services on localhost

### Production Environment

```bash
# Deploy to production
./prod.sh
```

This will:
- Build optimized production images
- Start services with resource limits
- Run comprehensive health checks
- Keep sensitive services internal-only

## 📋 Prerequisites

- Docker and Docker Compose installed
- At least 4GB RAM available
- Ports 3000, 3001, 5434, 6380, 8000 available (development)

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5434/gaze-map

# Redis
REDIS_URL=redis://localhost:6380

# API Keys (get from respective services)
GEMINI_API_KEY=your_gemini_api_key
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret

# Application
ENVIRONMENT=dev
LOG_LEVEL=DEBUG
DEBUG=true
```

### Production Secrets

For production, create `secrets/postgres_password.txt` with your database password:

```bash
echo "your_secure_password" > secrets/postgres_password.txt
```

## 🐳 Docker Files Explained

### Dockerfile
- Multi-stage build for optimized images
- Installs Python dependencies and system libraries
- Creates non-root user for security
- Includes health checks

### docker-compose.yml (Base)
- Defines core services (db, redis, backend)
- Includes health checks and dependencies
- Configures networking between services

### docker-compose.override.yml (Development)
- Mounts source code for hot reload
- Exposes database ports for development tools
- Enables debug logging
- Less strict resource limits

### docker-compose.prod.yml (Production)
- Uses Docker secrets for sensitive data
- Resource limits and reservations
- No external database ports
- Optimized for production workloads

## 🔍 Service URLs

### Development
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Landing Page**: http://localhost:3000
- **SaaS Dashboard**: http://localhost:3001
- **Database**: localhost:5434 (user: postgres, pass: postgres)
- **Redis**: localhost:6380

### Production
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- Database and Redis are internal only

## 🛠️ Development Workflow

### Starting Services
```bash
# Start everything
./dev.sh

# Or start specific services
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d db redis
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d backend
```

### Viewing Logs
```bash
# All services
docker-compose -f docker-compose.yml -f docker-compose.override.yml logs -f

# Specific service
docker-compose -f docker-compose.yml -f docker-compose.override.yml logs -f backend
```

### Restarting Services
```bash
# Restart backend after code changes
docker-compose -f docker-compose.yml -f docker-compose.override.yml restart backend

# Restart all services
docker-compose -f docker-compose.yml -f docker-compose.override.yml restart
```

### Stopping Services
```bash
# Stop all services
docker-compose -f docker-compose.yml -f docker-compose.override.yml down

# Stop and remove volumes (⚠️ destroys data)
docker-compose -f docker-compose.yml -f docker-compose.override.yml down -v
```

## 🚀 Production Deployment

### Initial Setup
```bash
# 1. Configure environment
cp .env.example .env
# Edit .env with production values

# 2. Set up secrets
echo "your_secure_db_password" > secrets/postgres_password.txt

# 3. Deploy
./prod.sh
```

### Production Management
```bash
# View service status
docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps

# Monitor resources
docker stats

# Update deployment
docker-compose -f docker-compose.yml -f docker-compose.prod.yml pull
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Backup database
docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec db pg_dump -U postgres gaze-map > backup.sql
```

## 🔧 Troubleshooting

### Common Issues

#### Backend Won't Start
```bash
# Check logs
docker-compose -f docker-compose.yml -f docker-compose.override.yml logs backend

# Check if dependencies are healthy
docker-compose -f docker-compose.yml -f docker-compose.override.yml ps

# Rebuild without cache
docker-compose -f docker-compose.yml -f docker-compose.override.yml build --no-cache backend
```

#### Database Connection Issues
```bash
# Check database logs
docker-compose -f docker-compose.yml -f docker-compose.override.yml logs db

# Connect directly to database
docker-compose -f docker-compose.yml -f docker-compose.override.yml exec db psql -U postgres -d gaze-map
```

#### Port Conflicts
```bash
# Check what's using ports
lsof -i :8000
lsof -i :5434

# Change ports in docker-compose.override.yml
```

#### Memory Issues
```bash
# Check resource usage
docker stats

# Increase Docker memory limit in Docker Desktop settings
```

### Health Checks

All services include health checks. Monitor them with:

```bash
# Check all service health
docker-compose -f docker-compose.yml -f docker-compose.override.yml ps

# Manual health check
curl http://localhost:8000/health
```

## 🔒 Security Considerations

### Development
- Database and Redis exposed on localhost
- Debug logging enabled
- Hot reload enabled

### Production
- Database and Redis internal only
- Docker secrets for sensitive data
- Non-root user for backend
- Resource limits enforced
- Minimal attack surface

## 📊 Monitoring

### Logs
```bash
# Follow all logs
docker-compose logs -f

# Backend logs only
docker-compose logs -f backend
```

### Metrics
- Backend health endpoint: `GET /health`
- Container resource usage: `docker stats`
- Application metrics: Configure Prometheus/Grafana

## 🚀 Scaling

### Development Scaling
```bash
# Scale backend workers
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d --scale backend=3
```

### Production Scaling
```bash
# Use docker-compose with swarm or kubernetes for production scaling
# Configure load balancer (nginx, traefik) for multiple backend instances
```

## 📝 File Structure

```
heatmap-code/
├── Dockerfile                    # Backend container definition
├── docker-compose.yml           # Base services configuration
├── docker-compose.override.yml  # Development overrides
├── docker-compose.prod.yml      # Production configuration
├── dev.sh                       # Development startup script
├── prod.sh                      # Production deployment script
├── .dockerignore               # Files to exclude from build context
├── secrets/                     # Production secrets (gitignored)
│   └── postgres_password.txt
├── api/                         # FastAPI application
├── services/                    # Business logic services
├── database/                    # Database models
├── requirements.txt             # Python dependencies
└── .env                         # Environment configuration
```

## 🤝 Contributing

When making changes to the Docker setup:

1. Test both development and production configurations
2. Update this README if adding new services or ports
3. Ensure health checks are working
4. Test resource limits in production mode
5. Update secrets handling if adding new sensitive data

## 📞 Support

For issues with the Docker setup:

1. Check the troubleshooting section above
2. Review service logs: `docker-compose logs -f [service]`
3. Verify environment configuration
4. Check Docker and Docker Compose versions
5. Ensure sufficient system resources