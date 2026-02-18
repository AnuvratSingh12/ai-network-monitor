#!/bin/bash
# Quick Start Script for Linux/Mac

echo "========================================"
echo "AI Network Monitor - Quick Start"
echo "========================================"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ Created .env file"
    echo ""
    echo "IMPORTANT: Please edit .env and add your LLM API key!"
    echo "Opening .env in default editor..."
    ${EDITOR:-nano} .env
    echo ""
fi

# Check Docker
echo "Checking Docker..."
if command -v docker &> /dev/null; then
    echo "✓ Docker is installed"
else
    echo "✗ Docker is not installed"
    echo "Please install Docker and try again"
    exit 1
fi

echo ""
echo "Checking Docker Compose..."
if command -v docker-compose &> /dev/null; then
    echo "✓ Docker Compose is installed"
else
    echo "✗ Docker Compose is not installed"
    exit 1
fi

echo ""
echo "========================================"
echo "Starting services..."
echo "========================================"
echo ""

docker-compose up -d --build

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "✓ System started successfully!"
    echo "========================================"
    echo ""
    echo "Access points:"
    echo "  - Grafana Dashboard: http://localhost:3000"
    echo "    (Username: admin, Password: admin)"
    echo "  - Prometheus: http://localhost:9090"
    echo "  - Metrics: http://localhost:8000/metrics"
    echo ""
    echo "Useful commands:"
    echo "  - View logs: docker-compose logs -f"
    echo "  - Stop system: docker-compose down"
    echo "  - Restart: docker-compose restart"
    echo ""
else
    echo ""
    echo "✗ Failed to start services"
    echo "Check the error messages above"
    exit 1
fi
