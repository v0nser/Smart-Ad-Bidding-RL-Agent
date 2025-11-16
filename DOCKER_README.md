# 🐳 Docker Deployment Guide
## Smart Ad-Bidding RL System

Complete Docker deployment setup for the Smart Ad-Bidding RL system with production-ready configurations.

## 🚀 Quick Start (1 Command)

```bash
# Deploy everything with one command
./docker-deploy.sh

# Or for production
./docker-deploy.sh production
```

## 📦 What Gets Deployed

### Core Services
- **RL API** (Python/FastAPI) - Port 8000
- **Express Server** (Node.js) - Port 3000  
- **Redis Cache** - Port 6379
- **Nginx Load Balancer** - Port 80/443

### Optional Services (Production)
- **Prometheus** (Monitoring) - Port 9090
- **Grafana** (Dashboards) - Port 3001

## 🔧 Manual Deployment

### 1. Development Environment

```bash
# Build and start all services
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Production Environment

```bash
# Use production configuration
docker-compose -f docker-compose.prod.yml up --build -d

# Scale Express servers
docker-compose -f docker-compose.prod.yml up -d --scale express-server=3
```

## 🌐 Service URLs

After deployment, access these URLs:

| Service | URL | Description |
|---------|-----|-------------|
| **Demo Page** | http://localhost:3000/demo | Interactive demo |
| **API Docs** | http://localhost:8000/docs | FastAPI documentation |
| **Express API** | http://localhost:3000/api | Node.js endpoints |
| **RL API** | http://localhost:8000 | Python ML API |
| **Health Check** | http://localhost:3000/health | System status |
| **Nginx** | http://localhost | Load balancer |
| **Prometheus** | http://localhost:9090 | Monitoring |
| **Grafana** | http://localhost:3001 | Dashboards (admin/admin123) |

## 🧪 Testing the Deployment

### Automated Testing
```bash
# The deployment script automatically tests:
# ✅ RL API health check
# ✅ Express server health check  
# ✅ Ad recommendation functionality
# ✅ Performance test (10 concurrent requests)
```

### Manual Testing
```bash
# Test ad recommendation
curl -X POST "http://localhost:3000/api/get-ad" \
     -H "Content-Type: application/json" \
     -d '{"userId": "test_user", "age": 25, "location": "New York, NY"}'

# Expected response:
{
  "success": true,
  "ad": {
    "title": "Premium Product Sale",
    "recommendation": {
      "type": "show_ad_A",
      "confidence": 0.338
    }
  }
}
```

## 📊 Performance Benchmarks

### Expected Performance (Docker)
- **Response Time**: 5-15ms (vs 2-8ms native)
- **Throughput**: 800+ requests/second
- **Memory Usage**: 
  - RL API: ~200MB
  - Express: ~100MB per instance
  - Redis: ~50MB
  - Nginx: ~20MB

### Load Testing
```bash
# Test with Apache Bench
ab -n 1000 -c 10 -p test-payload.json -T application/json \
   http://localhost:3000/api/get-ad

# Test with curl (simple)
for i in {1..100}; do
  curl -s -X POST "http://localhost:3000/api/get-ad" \
       -H "Content-Type: application/json" \
       -d '{"userId": "user_'$i'", "age": 25, "location": "Test City"}' &
done
wait
```

## 🔧 Configuration Options

### Environment Variables

#### RL API Container
```bash
PYTHONPATH=/app
PYTHONUNBUFFERED=1
WORKERS=4  # Number of Uvicorn workers
```

#### Express Container
```bash
NODE_ENV=production
RL_API_URL=http://rl-api:8000
PORT=3000
REDIS_URL=redis://redis:6379
```

### Volume Mounts
```yaml
volumes:
  - ./models:/app/models:ro          # Trained models (read-only)
  - ./ssl:/etc/nginx/ssl:ro          # SSL certificates
  - redis-data:/data                 # Redis persistence
  - nginx-logs:/var/log/nginx        # Nginx logs
```

## 🚀 Production Deployment

### 1. Cloud Deployment (AWS/GCP/Azure)

```bash
# Build and push to registry
docker build -t your-registry/smart-ad-rl-api .
docker push your-registry/smart-ad-rl-api

docker build -t your-registry/smart-ad-express ./examples/nodejs-integration
docker push your-registry/smart-ad-express

# Deploy with cloud-specific orchestration
# - AWS ECS/Fargate
# - Google Cloud Run
# - Azure Container Instances
```

### 2. Kubernetes Deployment

```yaml
# k8s-deployment.yaml (example)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: smart-ad-rl-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: smart-ad-rl-api
  template:
    metadata:
      labels:
        app: smart-ad-rl-api
    spec:
      containers:
      - name: rl-api
        image: your-registry/smart-ad-rl-api:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

### 3. Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.prod.yml smart-ad-bidding

# Scale services
docker service scale smart-ad-bidding_express-server=5
```

## 🔍 Monitoring & Logging

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f rl-api
docker-compose logs -f express-server

# Follow logs with timestamps
docker-compose logs -f -t --tail=100
```

### Health Checks
```bash
# Check container health
docker-compose ps

# Manual health checks
curl http://localhost:8000/health  # RL API
curl http://localhost:3000/health  # Express server
```

### Prometheus Metrics
```bash
# Access Prometheus
open http://localhost:9090

# Example queries:
# - http_requests_total
# - http_request_duration_seconds
# - container_memory_usage_bytes
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. Model Not Found
```bash
# Error: Trained model not found
# Solution: Train the model first
python training/train_agent.py

# Or copy existing model
cp backup/qtable.npy models/
```

#### 2. Port Conflicts
```bash
# Error: Port already in use
# Solution: Stop conflicting services
docker-compose down
sudo lsof -i :8000  # Find process using port
sudo kill -9 <PID>
```

#### 3. Memory Issues
```bash
# Error: Out of memory
# Solution: Increase Docker memory limits
# Docker Desktop > Settings > Resources > Memory > 4GB+

# Or reduce container limits in docker-compose.yml
```

#### 4. Network Issues
```bash
# Error: Services can't communicate
# Solution: Check network configuration
docker network ls
docker network inspect smart-ad-bidding_ad-bidding-network
```

### Debug Commands
```bash
# Enter container shell
docker-compose exec rl-api bash
docker-compose exec express-server sh

# Check container resources
docker stats

# Inspect container
docker inspect smart-ad-rl-api

# View container processes
docker-compose top
```

## 📈 Scaling Strategies

### Horizontal Scaling
```bash
# Scale Express servers
docker-compose up -d --scale express-server=5

# Scale with different resource limits
docker-compose -f docker-compose.prod.yml up -d --scale express-server=3
```

### Vertical Scaling
```yaml
# Increase container resources
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 2G
    reservations:
      cpus: '1.0'
      memory: 1G
```

### Load Balancing
```nginx
# Nginx upstream configuration
upstream express_backend {
    server express-server-1:3000;
    server express-server-2:3000;
    server express-server-3:3000;
}
```

## 🔒 Security Considerations

### Production Security
```bash
# 1. Use non-root users in containers ✅
# 2. Scan images for vulnerabilities
docker scan smart-ad-rl-api

# 3. Use secrets management
docker secret create ssl_cert ./ssl/cert.pem
docker secret create ssl_key ./ssl/key.pem

# 4. Enable firewall rules
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw deny 8000/tcp  # Block direct API access
```

### SSL/TLS Setup
```bash
# Generate self-signed certificates (development)
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout ssl/key.pem -out ssl/cert.pem

# For production, use Let's Encrypt or commercial certificates
```

## 💾 Backup & Recovery

### Backup Strategy
```bash
# Backup trained models
docker cp smart-ad-rl-api:/app/models ./backup/models-$(date +%Y%m%d)

# Backup Redis data
docker-compose exec redis redis-cli BGSAVE
docker cp smart-ad-redis:/data/dump.rdb ./backup/redis-$(date +%Y%m%d).rdb

# Backup configuration
tar -czf backup/config-$(date +%Y%m%d).tar.gz \
    docker-compose*.yml nginx.conf monitoring/
```

### Recovery
```bash
# Restore models
docker cp ./backup/models-20241116 smart-ad-rl-api:/app/models

# Restore Redis
docker cp ./backup/redis-20241116.rdb smart-ad-redis:/data/dump.rdb
docker-compose restart redis
```

## 🎯 Performance Optimization

### Docker Optimizations
```dockerfile
# Multi-stage builds
FROM python:3.9-slim as builder
# ... build dependencies
FROM python:3.9-slim as runtime
COPY --from=builder /app /app

# Use .dockerignore
# Minimize layers
# Use specific base images
```

### Runtime Optimizations
```yaml
# Resource limits
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 1G

# Health check intervals
healthcheck:
  interval: 30s
  timeout: 10s
  retries: 3
```

## 🎉 Success Metrics

After successful deployment, you should see:

- ✅ **All containers healthy** (docker-compose ps)
- ✅ **API responding** (< 50ms response time)
- ✅ **Demo working** (http://localhost:3000/demo)
- ✅ **Load balancer active** (Nginx serving traffic)
- ✅ **Monitoring enabled** (Prometheus collecting metrics)

**Your Smart Ad-Bidding RL system is now production-ready in Docker!** 🚀