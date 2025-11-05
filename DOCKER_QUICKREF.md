# 🐳 Docker Quick Reference Card

Essential Docker commands for the Trading Bot Dashboard.

---

## 🚀 Quick Start

```bash
# 1. Setup
cp config.py.template config.py    # Add your API keys

# 2. Start
./docker-start.sh                  # Automated start

# 3. Access
# http://localhost:5000
```

---

## 📋 Essential Commands

### Start/Stop

```bash
# Start (detached)
docker-compose up -d

# Start (with logs)
docker-compose up

# Stop
docker-compose stop

# Stop and remove
docker-compose down

# Restart
docker-compose restart
```

### Logs

```bash
# View logs
docker-compose logs

# Follow logs
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail=100

# Specific service
docker-compose logs -f trading-bot
```

### Status

```bash
# Check status
docker-compose ps

# Container details
docker ps

# Resource usage
docker stats trading-bot-dashboard
```

---

## 🔧 Management

### Build

```bash
# Build image
docker-compose build

# Build without cache
docker-compose build --no-cache

# Build and start
docker-compose up -d --build
```

### Updates

```bash
# Update code
git pull

# Rebuild and restart
docker-compose build
docker-compose up -d
```

### Cleanup

```bash
# Remove containers
docker-compose down

# Remove with volumes
docker-compose down -v

# Clean unused images
docker image prune

# Clean everything
docker system prune -a
```

---

## 🐛 Debugging

### Shell Access

```bash
# Interactive shell
docker-compose exec trading-bot /bin/bash

# Run command
docker-compose exec trading-bot python --version
```

### Copy Files

```bash
# From container
docker cp trading-bot-dashboard:/app/logs/bot.log ./

# To container
docker cp ./config.py trading-bot-dashboard:/app/
```

### Inspect

```bash
# Container details
docker inspect trading-bot-dashboard

# Network details
docker network inspect axm_bot-network

# Volume details
docker volume inspect axm_postgres-data
```

---

## 🔍 Health Checks

```bash
# Container health
docker-compose ps

# API health
curl http://localhost:5000/api/health

# WebSocket test
curl -i -N \
  -H "Connection: Upgrade" \
  -H "Upgrade: websocket" \
  http://localhost:5000/socket.io/
```

---

## 🚨 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs

# Check config
cat config.py

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

### Port Conflict

```bash
# Check what's using port
lsof -i :5000

# Or change port in docker-compose.yml
ports:
  - "5001:5000"
```

### Permission Errors

```bash
# Fix config permissions
chmod 600 config.py

# Fix logs directory
mkdir -p logs
chmod 755 logs
```

---

## 📊 Monitoring

```bash
# Real-time stats
docker stats

# Container logs
./docker-logs.sh

# API status
watch -n 2 'curl -s http://localhost:5000/api/health'
```

---

## 🎯 Helper Scripts

```bash
# Start bot
./docker-start.sh

# View logs
./docker-logs.sh

# Stop bot
./docker-stop.sh
```

---

## 🔐 Security

```bash
# Check running containers
docker-compose ps

# Verify config not in git
git ls-files | grep config.py

# Set config permissions
chmod 600 config.py
```

---

## 📦 Profiles

```bash
# Production with nginx
docker-compose --profile production up -d

# With Redis cache
docker-compose --profile cache up -d

# With PostgreSQL
docker-compose --profile database up -d

# All services
docker-compose --profile production --profile cache --profile database up -d
```

---

## 🌐 Access Points

```bash
# Dashboard
http://localhost:5000

# API Status
http://localhost:5000/api/status

# Health Check
http://localhost:5000/api/health

# Positions
http://localhost:5000/api/positions
```

---

## 💡 Pro Tips

1. **View live logs**: `./docker-logs.sh`
2. **Check health**: `curl localhost:5000/api/health`
3. **Quick restart**: `docker-compose restart`
4. **Force rebuild**: `docker-compose build --no-cache`
5. **Clean start**: `docker-compose down && docker-compose up -d`

---

## 🆘 Emergency

```bash
# Stop immediately
docker-compose stop

# Force stop
docker-compose kill

# Remove everything
docker-compose down -v

# Emergency rebuild
docker-compose build --no-cache && docker-compose up -d
```

---

## 📱 Remote Access

```bash
# SSH tunnel
ssh -L 5000:localhost:5000 user@server

# Docker on remote
docker-compose -H ssh://user@server up -d

# Check remote status
docker-compose -H ssh://user@server ps
```

---

## 🎓 Learning More

- Full guide: **DOCKER_GUIDE.md**
- Dashboard docs: **DASHBOARD_README.md**
- API reference: **API_REFERENCE.md**

---

## ✅ Checklist

Before starting:
- [ ] Docker installed and running
- [ ] config.py created with API keys
- [ ] Port 5000 available
- [ ] Sufficient disk space

After starting:
- [ ] Container running: `docker-compose ps`
- [ ] Dashboard accessible: http://localhost:5000
- [ ] API responding: http://localhost:5000/api/health
- [ ] No errors in logs: `docker-compose logs`

---

## 🎉 Common Workflows

### Development

```bash
# Start
docker-compose up

# Make changes to code
# ...

# Restart to apply
docker-compose restart
```

### Production

```bash
# Initial deploy
docker-compose --profile production up -d

# Update
git pull
docker-compose build
docker-compose up -d

# Monitor
./docker-logs.sh
```

### Backup

```bash
# Backup config
cp config.py config.py.backup

# Backup logs
tar -czf logs-$(date +%Y%m%d).tar.gz logs/
```

---

**Quick Commands Summary:**

| Action | Command |
|--------|---------|
| Start | `./docker-start.sh` |
| Stop | `./docker-stop.sh` |
| Logs | `./docker-logs.sh` |
| Status | `docker-compose ps` |
| Restart | `docker-compose restart` |
| Health | `curl localhost:5000/api/health` |

---

*Keep this card handy for quick Docker operations!*
