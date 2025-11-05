# 🐳 Docker Deployment Guide

Complete guide for running the Trading Bot Status Dashboard using Docker and docker-compose.

---

## 🚀 Quick Start

```bash
# 1. Create config file
cp config.py.template config.py
# Edit config.py with your Binance API credentials

# 2. Start with Docker
./docker-start.sh

# 3. Access dashboard
# Open browser: http://localhost:5000
```

---

## 📋 Prerequisites

### Required
- **Docker Desktop** 20.10 or higher
- **docker-compose** 1.29 or higher (included with Docker Desktop)
- **Binance API credentials** with Futures permission

### Installation

#### macOS
```bash
# Download from Docker website
# https://www.docker.com/products/docker-desktop

# Or install with Homebrew
brew install --cask docker
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose

# Start Docker service
sudo systemctl start docker
sudo systemctl enable docker

# Add your user to docker group (optional, for non-root)
sudo usermod -aG docker $USER
```

#### Windows
```bash
# Download Docker Desktop from:
# https://www.docker.com/products/docker-desktop
```

### Verify Installation
```bash
docker --version
docker-compose --version
```

---

## 🏗️ Project Structure

```
AXM/
├── Dockerfile                  # Docker image definition
├── docker-compose.yml          # Multi-container orchestration
├── .dockerignore              # Files to exclude from build
├── .env.example               # Environment variables template
├── docker-start.sh            # Start script
├── docker-stop.sh             # Stop script
├── docker-logs.sh             # View logs script
├── config.py                  # API credentials (create this!)
├── logs/                      # Container logs (auto-created)
└── ... (other project files)
```

---

## 🔧 Configuration

### 1. API Credentials

Create `config.py` with your Binance credentials:

```bash
cp config.py.template config.py
```

Edit `config.py`:
```python
api_key = "your_binance_api_key"
api_secret = "your_binance_api_secret"
```

**IMPORTANT:**
- Never commit `config.py` to git
- Ensure it has correct Binance Futures permissions
- Consider using IP whitelist on Binance

### 2. Environment Variables (Optional)

Create `.env` file for optional settings:

```bash
cp .env.example .env
```

Edit `.env`:
```bash
TZ=UTC
DB_PASSWORD=strong_password_here
# Add other variables as needed
```

---

## 🚀 Running with Docker

### Method 1: Using Helper Scripts (Recommended)

```bash
# Start the bot
./docker-start.sh

# View logs
./docker-logs.sh

# Stop the bot
./docker-stop.sh
```

### Method 2: Using docker-compose Directly

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose stop

# Stop and remove
docker-compose down
```

### Method 3: Using Docker CLI

```bash
# Build image
docker build -t trading-bot-dashboard .

# Run container
docker run -d \
  --name trading-bot \
  -p 5000:5000 \
  -v $(pwd)/config.py:/app/config.py:ro \
  -v $(pwd)/logs:/app/logs \
  trading-bot-dashboard

# View logs
docker logs -f trading-bot

# Stop
docker stop trading-bot

# Remove
docker rm trading-bot
```

---

## 📊 Accessing the Dashboard

### Local Access
```
http://localhost:5000
```

### Network Access
```
http://YOUR_SERVER_IP:5000
```

### API Endpoints
```
http://localhost:5000/api/status
http://localhost:5000/api/positions
http://localhost:5000/api/health
```

---

## 📋 Docker Commands Reference

### Container Management

```bash
# Start containers
docker-compose up -d

# Stop containers
docker-compose stop

# Restart containers
docker-compose restart

# Stop and remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v
```

### Logs and Debugging

```bash
# View all logs
docker-compose logs

# Follow logs (real-time)
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100

# View specific service logs
docker-compose logs -f trading-bot
```

### Container Status

```bash
# Check running containers
docker-compose ps

# Check container health
docker-compose ps

# Get container details
docker inspect trading-bot-dashboard
```

### Build and Images

```bash
# Build image
docker-compose build

# Build without cache
docker-compose build --no-cache

# Pull latest base images
docker-compose pull

# List images
docker images
```

### Cleanup

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a
```

---

## 🔍 Health Checks

### Check Container Health

```bash
# Via docker-compose
docker-compose ps

# Via Docker
docker ps

# Health check endpoint
curl http://localhost:5000/api/health
```

### Expected Response
```json
{
  "status": "ok",
  "running": true,
  "timestamp": "2025-01-04T10:30:45.123456"
}
```

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs

# Check config file
cat config.py

# Rebuild image
docker-compose build --no-cache
docker-compose up -d
```

### Port Already in Use

```bash
# Find process using port 5000
lsof -i :5000  # Mac/Linux
netstat -ano | findstr :5000  # Windows

# Change port in docker-compose.yml
ports:
  - "5001:5000"  # Use port 5001 instead
```

### Permission Denied

```bash
# Linux: Add user to docker group
sudo usermod -aG docker $USER

# Log out and back in
```

### Config File Not Found

```bash
# Ensure config.py exists
ls -la config.py

# Check volume mount
docker-compose config
```

### Container Keeps Restarting

```bash
# Check logs for errors
docker-compose logs --tail=50

# Common issues:
# - Missing config.py
# - Invalid API credentials
# - Network connectivity issues
```

---

## 🔒 Security Best Practices

### 1. Protect Credentials
```bash
# Ensure config.py is not in git
echo "config.py" >> .gitignore

# Set proper permissions
chmod 600 config.py
```

### 2. Use Non-Root User
The Dockerfile already creates a non-root user (`botuser`) for security.

### 3. Resource Limits
Configured in `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 1G
```

### 4. Network Security
```bash
# Use Docker networks (already configured)
# Restrict external access with firewall
# Consider using nginx reverse proxy
```

### 5. Secrets Management
For production, use Docker secrets:
```bash
# Create secret
echo "api_key_value" | docker secret create binance_api_key -

# Use in docker-compose
secrets:
  binance_api_key:
    external: true
```

---

## 🚀 Production Deployment

### With Nginx Reverse Proxy

```bash
# Start with nginx profile
docker-compose --profile production up -d
```

Create `nginx/nginx.conf`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://trading-bot:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### With SSL/TLS

```bash
# Add certificates to nginx/ssl/
# Update nginx.conf for SSL
# Restart nginx
docker-compose restart nginx
```

### With Redis Cache

```bash
# Start with cache profile
docker-compose --profile cache up -d
```

### With PostgreSQL Database

```bash
# Start with database profile
docker-compose --profile database up -d
```

---

## 📊 Monitoring

### Container Stats

```bash
# Real-time stats
docker stats trading-bot-dashboard

# Container resource usage
docker-compose top
```

### Logs Rotation

Configured in `docker-compose.yml`:
```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

### External Monitoring

```bash
# Prometheus metrics (future enhancement)
# Grafana dashboards
# Log aggregation (ELK stack)
```

---

## 🔄 Updates and Maintenance

### Update Application

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose build
docker-compose up -d
```

### Update Base Image

```bash
# Pull latest Python image
docker-compose build --pull

# Restart
docker-compose up -d
```

### Backup

```bash
# Backup config
cp config.py config.py.backup

# Backup logs
tar -czf logs-backup-$(date +%Y%m%d).tar.gz logs/

# Backup volumes (if using database)
docker run --rm \
  -v axm_postgres-data:/data \
  -v $(pwd):/backup \
  alpine tar -czf /backup/postgres-backup.tar.gz /data
```

---

## 🎯 Common Use Cases

### Development

```bash
# Start with auto-rebuild
docker-compose up --build

# Mount source for live reload (add to docker-compose.yml)
volumes:
  - ./bot.py:/app/bot.py
  - ./api_server.py:/app/api_server.py
```

### Testing

```bash
# Run with test environment
docker-compose -f docker-compose.test.yml up

# Run tests in container
docker-compose exec trading-bot python -m pytest
```

### Staging

```bash
# Use staging configuration
docker-compose -f docker-compose.staging.yml up -d
```

### Production

```bash
# Use production configuration with all profiles
docker-compose --profile production --profile cache up -d
```

---

## 📱 Remote Access

### Via SSH Tunnel

```bash
# On your local machine
ssh -L 5000:localhost:5000 user@server

# Access at http://localhost:5000
```

### Via VPN

```bash
# Set up VPN to server network
# Access at http://SERVER_IP:5000
```

### Via Reverse Proxy

```bash
# Use Cloudflare Tunnel, ngrok, or similar
# For secure remote access
```

---

## 🆘 Support Commands

### Get Container Shell

```bash
# Interactive shell
docker-compose exec trading-bot /bin/bash

# Run command
docker-compose exec trading-bot python -c "import ccxt; print(ccxt.__version__)"
```

### Copy Files

```bash
# From container to host
docker cp trading-bot-dashboard:/app/logs/error.log ./

# From host to container
docker cp ./config.py trading-bot-dashboard:/app/
```

### Network Inspection

```bash
# List networks
docker network ls

# Inspect network
docker network inspect axm_bot-network

# Test connectivity
docker-compose exec trading-bot ping google.com
```

---

## 🎓 Advanced Topics

### Multi-Stage Builds

For smaller images:
```dockerfile
FROM python:3.11-slim as builder
# ... build dependencies

FROM python:3.11-slim
COPY --from=builder /app /app
```

### Custom Networks

```yaml
networks:
  frontend:
  backend:
    internal: true
```

### Docker Swarm

For clustering:
```bash
docker swarm init
docker stack deploy -c docker-compose.yml bot-stack
```

### Kubernetes

Convert to Kubernetes:
```bash
kompose convert -f docker-compose.yml
kubectl apply -f .
```

---

## ✅ Checklist

### Before First Run
- [ ] Docker installed and running
- [ ] config.py created with API keys
- [ ] .env file configured (optional)
- [ ] Ports 5000 available
- [ ] Binance API permissions verified

### After Starting
- [ ] Container running: `docker-compose ps`
- [ ] Dashboard accessible: http://localhost:5000
- [ ] API responding: http://localhost:5000/api/health
- [ ] Logs showing activity: `docker-compose logs`
- [ ] No errors in logs

---

## 📚 Additional Resources

- **Docker Documentation**: https://docs.docker.com
- **docker-compose Reference**: https://docs.docker.com/compose
- **Best Practices**: https://docs.docker.com/develop/dev-best-practices
- **Security**: https://docs.docker.com/engine/security

---

## 🎉 Summary

Docker deployment provides:
- ✅ Easy setup and deployment
- ✅ Consistent environment
- ✅ Isolated dependencies
- ✅ Simple updates and rollbacks
- ✅ Resource management
- ✅ Production-ready configuration

**Start trading with Docker in 3 commands:**
```bash
cp config.py.template config.py  # Add your API keys
./docker-start.sh                # Start everything
# Open http://localhost:5000
```

---

*Last Updated: January 2025*
*Docker Version: 24.0+*
*docker-compose Version: 2.0+*
