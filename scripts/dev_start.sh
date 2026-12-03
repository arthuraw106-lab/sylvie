#!/bin/bash
# Development environment startup script

set -e

echo "🚀 Starting Sylvie development environment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📋 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your configuration"
fi

# Start infrastructure
echo "📦 Starting infrastructure (PostgreSQL, Redis, MinIO, Vault)..."
docker-compose -f deploy/docker/docker-compose.yml up -d postgres redis minio vault

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Initialize database
echo "🗄️  Initializing database..."
python scripts/init_db.py

# Run Alembic migrations
echo "🔄 Running database migrations..."
alembic upgrade head

echo "✅ Development environment ready!"
echo ""
echo "Services:"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - MinIO: localhost:9000 (console: localhost:9001)"
echo "  - Vault: localhost:8200"
echo ""
echo "To start Control Plane services:"
echo "  make dev"
echo ""
echo "To run tests:"
echo "  make test"