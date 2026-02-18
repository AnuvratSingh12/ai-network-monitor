# Troubleshooting Guide

## Common Issues and Solutions

### 1. System Won't Start

#### Error: "Cannot connect to Docker daemon"
**Symptom**: Docker commands fail with connection error

**Solution**:
```bash
# Windows
# Make sure Docker Desktop is running

# Linux
sudo systemctl start docker
sudo systemctl enable docker

# Mac
# Open Docker Desktop application
```

#### Error: "Port already in use"
**Symptom**: `docker-compose up` fails with port binding error

**Solution**:
```bash
# Check what's using the port
# Windows
netstat -ano | findstr :8000
netstat -ano | findstr :9090
netstat -ano | findstr :3000

# Linux/Mac
lsof -i :8000
lsof -i :9090
lsof -i :3000

# Stop conflicting services or change ports in docker-compose.yml
```

### 2. Speed Test Issues

#### Error: "Speed measurement failed"
**Symptom**: Logs show repeated speed test failures

**Solution**:
```bash
# Check internet connectivity
ping google.com

# Try manual speed test
docker exec network-monitor python -c "import speedtest; st = speedtest.Speedtest(); print(st.download())"

# Check firewall settings - speedtest needs outbound access

# Increase timeout in code if on slow connection
```

#### Error: "ConfigRetrievalError"
**Symptom**: Cannot retrieve speedtest configuration

**Solution**:
- Check if speedtest.net is accessible
- Verify DNS resolution is working
- Check proxy settings if behind corporate firewall

### 3. LLM Analysis Issues

#### Error: "LLM analysis failed"
**Symptom**: Every iteration shows LLM errors, falls back to rule-based

**Solution**:
```bash
# Check API key in .env
cat .env | grep LLM_API_KEY

# For OpenAI
# Verify key at: https://platform.openai.com/api-keys
# Check quota: https://platform.openai.com/usage

# For Anthropic
# Verify key at: https://console.anthropic.com/

# For Ollama
# Ensure Ollama is running
curl http://localhost:11434/api/tags

# Test API directly
docker exec network-monitor python -c "import openai; openai.api_key='your-key'; print(openai.Model.list())"
```

#### Error: "Rate limit exceeded"
**Symptom**: LLM calls fail with rate limit error

**Solution**:
- Increase `MONITORING_INTERVAL` to reduce API calls
- Check your API tier/limits
- Consider using local Ollama instead

### 4. Metrics Not Showing

#### Problem: Prometheus shows "target down"
**Symptom**: Prometheus UI shows monitor target as down

**Solution**:
```bash
# Check if metrics endpoint is accessible
curl http://localhost:8000/metrics

# Check container logs
docker-compose logs monitor

# Verify network connectivity
docker exec prometheus ping monitor

# Restart services
docker-compose restart
```

#### Problem: Grafana shows "No data"
**Symptom**: Dashboard panels are empty

**Solution**:
1. Check time range in Grafana (top right)
2. Verify Prometheus datasource:
   - Go to Configuration → Data Sources
   - Test the Prometheus connection
   - Should point to `http://prometheus:9090`
3. Check if metrics are in Prometheus:
   - Open Prometheus UI: http://localhost:9090
   - Query: `network_download_speed_mbps`
4. Verify measurements are running:
   ```bash
   docker-compose logs --tail=50 monitor
   ```

### 5. Container Issues

#### Error: "Container keeps restarting"
**Symptom**: `docker-compose ps` shows restart count increasing

**Solution**:
```bash
# Check logs for error
docker-compose logs monitor

# Common causes:
# 1. Invalid .env configuration
# 2. Missing dependencies
# 3. Port conflicts

# Stop and remove containers
docker-compose down

# Rebuild
docker-compose up -d --build

# Check health
docker-compose ps
```

#### Error: "Out of memory"
**Symptom**: Container killed due to memory

**Solution**:
- Reduce `HISTORY_SIZE` in .env
- Increase Docker memory limit in Docker Desktop settings
- Check for memory leaks with `docker stats`

### 6. Data/Dashboard Issues

#### Problem: Dashboard not loading
**Symptom**: Grafana shows empty or error on dashboard

**Solution**:
1. Verify provisioning:
   ```bash
   docker exec grafana ls /etc/grafana/provisioning/dashboards
   docker exec grafana ls /var/lib/grafana/dashboards
   ```
2. Check Grafana logs:
   ```bash
   docker-compose logs grafana
   ```
3. Manually import dashboard:
   - Grafana UI → Dashboards → Import
   - Upload `grafana/dashboards/network-monitor.json`

#### Problem: Historical data lost
**Symptom**: All metrics start from zero after restart

**Cause**: Volumes not persisted

**Solution**:
- Check docker-compose.yml has named volumes
- Data persists in Docker volumes
- To keep long-term data, export from Prometheus periodically

### 7. Performance Issues

#### Problem: System is slow
**Symptom**: High CPU usage or slow responses

**Solution**:
```bash
# Check resource usage
docker stats

# Reduce monitoring frequency
# In .env, increase:
MONITORING_INTERVAL=600  # 10 minutes instead of 5

# Reduce history size
HISTORY_SIZE=50

# Use faster LLM model
LLM_MODEL=gpt-3.5-turbo  # Instead of gpt-4
```

#### Problem: Disk space filling up
**Symptom**: Low disk space warning

**Solution**:
```bash
# Check Docker disk usage
docker system df

# Clean up old containers/images
docker system prune -a

# Limit log file size (already configured in docker-compose.yml)
# Check volume usage
docker volume ls
```

### 8. Network Issues

#### Problem: Cannot access Grafana
**Symptom**: http://localhost:3000 times out

**Solution**:
```bash
# Check if container is running
docker-compose ps grafana

# Check port mapping
docker-compose ps

# Try from inside container
docker exec grafana curl http://localhost:3000

# Check firewall
# Windows: Add firewall rule for port 3000
# Linux: sudo ufw allow 3000
```

#### Problem: Containers can't reach each other
**Symptom**: Prometheus can't scrape monitor

**Solution**:
```bash
# Check network
docker network ls
docker network inspect wifi_monitoring

# Verify containers are on same network
docker inspect network-monitor | grep NetworkMode
docker inspect prometheus | grep NetworkMode

# Recreate network
docker-compose down
docker-compose up -d
```

### 9. Configuration Issues

#### Problem: Changes to .env not taking effect
**Symptom**: Modified settings don't work

**Solution**:
```bash
# Restart is not enough, need to recreate
docker-compose down
docker-compose up -d

# For code changes, rebuild
docker-compose up -d --build
```

#### Problem: Invalid configuration values
**Symptom**: System behaves unexpectedly

**Solution**:
```bash
# Validate .env file
cat .env

# Check for common issues:
# - No spaces around = sign
# - No quotes around values (usually)
# - Valid numeric values
# - Valid enum values (openai/anthropic/ollama)

# Copy from template if corrupted
cp .env.example .env
# Re-edit with correct values
```

### 10. Debug Mode

Enable detailed logging:

```env
# In .env
LOG_LEVEL=DEBUG
```

```bash
# Restart
docker-compose restart monitor

# Watch logs
docker-compose logs -f monitor
```

### 11. Complete Reset

If all else fails, complete reset:

```bash
# Stop everything
docker-compose down -v

# Remove all related containers
docker rm -f network-monitor prometheus grafana 2>/dev/null || true

# Remove volumes
docker volume rm wifianalyser_prometheus-data wifianalyser_grafana-data 2>/dev/null || true

# Clean Docker system
docker system prune -f

# Rebuild from scratch
docker-compose up -d --build

# Check status
docker-compose ps
docker-compose logs
```

## Getting Help

### Collecting Diagnostic Information

```bash
# System info
docker --version
docker-compose --version

# Container status
docker-compose ps

# Recent logs
docker-compose logs --tail=100 > debug.log

# Configuration (remove sensitive data)
cat .env | grep -v API_KEY > config.txt

# Resource usage
docker stats --no-stream

# Network info
docker network inspect wifianalyser_monitoring
```

### Useful Commands

```bash
# Interactive shell in container
docker exec -it network-monitor /bin/bash

# Check Python environment
docker exec network-monitor pip list

# Test speed manually
docker exec network-monitor python -c "import speedtest; st = speedtest.Speedtest(); st.get_best_server(); print(f'Download: {st.download()/1e6:.2f} Mbps')"

# Check metrics endpoint
curl http://localhost:8000/metrics

# Prometheus queries
# Open http://localhost:9090/graph
# Query: network_download_speed_mbps

# Grafana datasource test
# Go to Configuration → Data Sources → Prometheus → Save & Test
```

## Prevention

### Best Practices

1. **Regular Updates**:
   ```bash
   # Weekly or monthly
   docker-compose pull
   docker-compose up -d
   ```

2. **Monitor Logs**:
   ```bash
   # Check periodically
   docker-compose logs --tail=50
   ```

3. **Backup Configuration**:
   ```bash
   # Keep .env backed up
   cp .env .env.backup
   ```

4. **Monitor Resources**:
   ```bash
   # Watch occasionally
   docker stats
   ```

5. **Test After Changes**:
   ```bash
   # After modifying .env or code
   docker-compose down
   docker-compose up -d --build
   docker-compose logs -f
   ```

## FAQ

**Q: How do I change the monitoring interval?**  
A: Edit `MONITORING_INTERVAL` in `.env`, then `docker-compose restart`

**Q: Can I use this without an LLM API key?**  
A: Yes, the system will fall back to rule-based analysis automatically. But we **highly recommend Groq** - it's free and provides excellent AI analysis! Get a key at https://console.groq.com/keys

**Q: How much does this cost in API calls?**  
A: With **Groq (recommended): FREE!** Groq offers generous free tier with fast inference. With OpenAI: ~288 calls/day at 5-minute intervals = ~$0.50-1.00/day for GPT-4, less for GPT-3.5. **Use Groq to run completely free!**

**Q: Can I monitor multiple locations?**  
A: Not currently, but you can run multiple instances with different ports

**Q: How do I export historical data?**  
A: Use Prometheus export: http://localhost:9090/api/v1/query

**Q: Can I get email alerts?**  
A: Not built-in, but you can add Grafana alerting with email notifications

**Q: Is my data private?**  
A: Speed data and metrics stay local. Only network analysis summaries go to LLM APIs

**Q: How do I upgrade?**  
A: `git pull` (if using git), then `docker-compose up -d --build`

**Q: Can I change the Grafana password?**  
A: Yes, change `GRAFANA_PASSWORD` in `.env`, then recreate: `docker-compose up -d --force-recreate grafana`

**Q: The speed test is different from what I expect**  
A: Speed tests can vary. The system shows trends over time, which is more valuable than single measurements
