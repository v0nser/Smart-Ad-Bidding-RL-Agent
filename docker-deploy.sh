#!/bin/bash

# Smart Ad-Bidding RL System - Docker Deployment Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="smart-ad-bidding"
ENVIRONMENT=${1:-development}

echo -e "${BLUE}🚀 Smart Ad-Bidding RL System - Docker Deployment${NC}"
echo -e "${BLUE}=================================================${NC}"
echo -e "Environment: ${YELLOW}$ENVIRONMENT${NC}"
echo ""

# Function to print status
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_status "Docker and Docker Compose are available"

# Check if trained model exists
if [ ! -f "models/qtable.npy" ]; then
    print_warning "Trained model not found. Training the model first..."
    echo "Running: python training/train_agent.py"
    python training/train_agent.py
    
    if [ ! -f "models/qtable.npy" ]; then
        print_error "Model training failed. Please run training manually."
        exit 1
    fi
    print_status "Model training completed"
else
    print_status "Trained model found"
fi

# Create necessary directories
mkdir -p ssl
mkdir -p monitoring/grafana/dashboards
mkdir -p monitoring/grafana/datasources

# Choose Docker Compose file based on environment
if [ "$ENVIRONMENT" = "production" ]; then
    COMPOSE_FILE="docker-compose.prod.yml"
    print_status "Using production configuration"
else
    COMPOSE_FILE="docker-compose.yml"
    print_status "Using development configuration"
fi

# Stop existing containers
echo ""
echo -e "${BLUE}🛑 Stopping existing containers...${NC}"
docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME down --remove-orphans

# Build and start services
echo ""
echo -e "${BLUE}🔨 Building and starting services...${NC}"
docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME up --build -d

# Wait for services to be healthy
echo ""
echo -e "${BLUE}⏳ Waiting for services to be ready...${NC}"

# Function to wait for service health
wait_for_service() {
    local service_name=$1
    local max_attempts=30
    local attempt=1
    
    echo -n "Waiting for $service_name to be healthy..."
    
    while [ $attempt -le $max_attempts ]; do
        if docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME ps $service_name | grep -q "healthy"; then
            echo -e " ${GREEN}✅${NC}"
            return 0
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo -e " ${RED}❌${NC}"
    print_error "$service_name failed to become healthy"
    return 1
}

# Wait for core services
wait_for_service "rl-api" || exit 1
wait_for_service "express-server" || exit 1

if docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME ps redis &> /dev/null; then
    wait_for_service "redis" || print_warning "Redis not healthy but continuing..."
fi

print_status "All core services are running"

# Test the deployment
echo ""
echo -e "${BLUE}🧪 Testing deployment...${NC}"

# Test RL API
echo -n "Testing RL API..."
if curl -s -f http://localhost:8000/health > /dev/null; then
    echo -e " ${GREEN}✅${NC}"
else
    echo -e " ${RED}❌${NC}"
    print_error "RL API health check failed"
fi

# Test Express server
echo -n "Testing Express server..."
if curl -s -f http://localhost:3000/health > /dev/null; then
    echo -e " ${GREEN}✅${NC}"
else
    echo -e " ${RED}❌${NC}"
    print_error "Express server health check failed"
fi

# Test ad recommendation
echo -n "Testing ad recommendation..."
RESPONSE=$(curl -s -X POST "http://localhost:3000/api/get-ad" \
    -H "Content-Type: application/json" \
    -d '{"userId": "test_user", "age": 25, "location": "New York, NY", "sessionId": "test_session"}')

if echo "$RESPONSE" | grep -q '"success":true'; then
    echo -e " ${GREEN}✅${NC}"
else
    echo -e " ${RED}❌${NC}"
    print_error "Ad recommendation test failed"
fi

# Show deployment status
echo ""
echo -e "${BLUE}📊 Deployment Status${NC}"
echo -e "${BLUE}==================${NC}"
docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME ps

# Show service URLs
echo ""
echo -e "${BLUE}🌐 Service URLs${NC}"
echo -e "${BLUE}==============${NC}"
echo -e "RL API:           ${GREEN}http://localhost:8000${NC}"
echo -e "Express Server:   ${GREEN}http://localhost:3000${NC}"
echo -e "Demo Page:        ${GREEN}http://localhost:3000/demo${NC}"
echo -e "API Docs:         ${GREEN}http://localhost:8000/docs${NC}"

if [ "$ENVIRONMENT" = "production" ]; then
    echo -e "Load Balancer:    ${GREEN}http://localhost:80${NC}"
    if docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME ps prometheus &> /dev/null; then
        echo -e "Prometheus:       ${GREEN}http://localhost:9090${NC}"
    fi
    if docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME ps grafana &> /dev/null; then
        echo -e "Grafana:          ${GREEN}http://localhost:3001${NC} (admin/admin123)"
    fi
fi

# Show logs command
echo ""
echo -e "${BLUE}📝 Useful Commands${NC}"
echo -e "${BLUE}=================${NC}"
echo -e "View logs:        ${YELLOW}docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME logs -f${NC}"
echo -e "Stop services:    ${YELLOW}docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME down${NC}"
echo -e "Restart service:  ${YELLOW}docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME restart <service>${NC}"
echo -e "Scale Express:    ${YELLOW}docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME up -d --scale express-server=3${NC}"

# Performance test
echo ""
echo -e "${BLUE}⚡ Quick Performance Test${NC}"
echo -e "${BLUE}========================${NC}"
echo "Running 10 concurrent requests..."

START_TIME=$(date +%s%N)
for i in {1..10}; do
    curl -s -X POST "http://localhost:3000/api/get-ad" \
        -H "Content-Type: application/json" \
        -d "{\"userId\": \"perf_user_$i\", \"age\": 25, \"location\": \"Test City\", \"sessionId\": \"perf_session_$i\"}" \
        > /dev/null &
done
wait

END_TIME=$(date +%s%N)
DURATION=$(( (END_TIME - START_TIME) / 1000000 ))

echo -e "Total time: ${GREEN}${DURATION}ms${NC}"
echo -e "Average per request: ${GREEN}$((DURATION / 10))ms${NC}"

if [ $((DURATION / 10)) -lt 100 ]; then
    print_status "Excellent performance! Ready for production."
else
    print_warning "Performance is acceptable but could be optimized."
fi

echo ""
print_status "Deployment completed successfully!"
echo -e "${GREEN}🎉 Smart Ad-Bidding RL System is now running in Docker!${NC}"

# Show next steps
echo ""
echo -e "${BLUE}💡 Next Steps${NC}"
echo -e "${BLUE}============${NC}"
echo "1. Visit the demo: http://localhost:3000/demo"
echo "2. Test the API: http://localhost:8000/docs"
echo "3. Monitor logs: docker-compose -f $COMPOSE_FILE -p $PROJECT_NAME logs -f"
echo "4. Scale for production: Use docker-compose.prod.yml"
echo "5. Set up SSL certificates in ./ssl/ directory"
echo "6. Configure monitoring with Prometheus/Grafana"