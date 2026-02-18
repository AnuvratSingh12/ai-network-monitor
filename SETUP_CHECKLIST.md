# Setup Checklist

## Prerequisites ✓

- [ ] Docker installed (version 20.10+)
- [ ] Docker Compose installed (version 2.0+)
- [ ] Internet connection available
- [ ] One of the following:
  - [ ] Groq API key (recommended - fast & free!)
  - [ ] OpenAI API key
  - [ ] Anthropic API key
  - [ ] Local Ollama installation
  - [ ] Willing to use fallback mode (no LLM)

## Installation Steps

### 1. Prepare Configuration
- [ ] Copy `.env.example` to `.env`
  ```bash
  cp .env.example .env
  ```
- [ ] Open `.env` in editor
- [ ] Choose LLM provider:
  - [ ] **Groq** (Recommended): Set `LLM_PROVIDER=groq`, `LLM_MODEL=llama-3.1-70b-versatile`, and `LLM_API_KEY=gsk_...`
  - [ ] **OpenAI**: Set `LLM_PROVIDER=openai` and `LLM_API_KEY=sk-...`
  - [ ] **Anthropic**: Set `LLM_PROVIDER=anthropic` and `LLM_API_KEY=sk-ant-...`
  - [ ] **Ollama**: Set `LLM_PROVIDER=ollama` and `LLM_BASE_URL=http://host.docker.internal:11434`
  - [ ] **No LLM**: Leave `LLM_API_KEY` empty (uses fallback)

### 2. Optional Configuration
- [ ] Adjust `MONITORING_INTERVAL` if desired (default: 300 seconds)
- [ ] Adjust thresholds based on your internet plan:
  - [ ] `HIGH_RISK_THRESHOLD` (default: 10 Mbps)
  - [ ] `MEDIUM_RISK_THRESHOLD` (default: 30 Mbps)
- [ ] Change Grafana password:
  - [ ] `GRAFANA_PASSWORD` (default: admin)

### 3. Start the System

**Option A: Quick Start Script (Recommended)**
```bash
# Windows
.\start.ps1

# Linux/Mac
chmod +x start.sh
./start.sh
```

**Option B: Manual Start**
```bash
docker-compose up -d --build
```

### 4. Verify Installation
- [ ] Check container status:
  ```bash
  docker-compose ps
  ```
  All services should show "Up" status

- [ ] Check logs:
  ```bash
  docker-compose logs --tail=50 monitor
  ```
  Should show "Starting speed test..." messages

- [ ] Test metrics endpoint:
  ```bash
  curl http://localhost:8000/metrics
  ```
  Should return Prometheus metrics

- [ ] Open Grafana:
  - [ ] Navigate to http://localhost:3000
  - [ ] Login with admin/admin (or your password)
  - [ ] Should see "AI Network Monitor Dashboard"

### 5. First Measurement
- [ ] Wait 30-60 seconds for first speed test to complete
- [ ] Check logs for "Speed test completed" message:
  ```bash
  docker-compose logs -f monitor
  ```
- [ ] Verify Grafana dashboard shows data

## Verification Checklist

### System Health
- [ ] All 3 containers running (monitor, prometheus, grafana)
- [ ] No error logs in last 10 minutes
- [ ] Metrics endpoint responding
- [ ] First speed measurement completed successfully

### Dashboard
- [ ] Grafana loads at http://localhost:3000
- [ ] Dashboard shows gauges with values
- [ ] Time series graphs showing data points
- [ ] No "No data" messages (after first measurement)
- [ ] Prometheus datasource shows "Working" status

### Monitoring
- [ ] Speed test logs show download, upload, ping values
- [ ] ML prediction logs appear
- [ ] Quality analysis logs appear (or fallback message if no LLM)
- [ ] Supervisor decision logs appear
- [ ] Metrics export logs appear

## Configuration Validation

### Good Configuration Example

**With Groq (Recommended - Free & Fast)**:
```env
MONITORING_INTERVAL=300
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=gsk_xxxxxxxxxxxxx
HIGH_RISK_THRESHOLD=10
MEDIUM_RISK_THRESHOLD=30
```

**With OpenAI**:
```env
MONITORING_INTERVAL=300
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_API_KEY=sk-proj-xxxxxxxxxxxxx
HIGH_RISK_THRESHOLD=10
MEDIUM_RISK_THRESHOLD=30
```

### Common Mistakes
- ❌ Spaces around equals: `KEY = value` → ✅ `KEY=value`
- ❌ Quotes around API key: `LLM_API_KEY="sk-..."` → ✅ `LLM_API_KEY=sk-...`
- ❌ Invalid provider: `LLM_PROVIDER=chatgpt` → ✅ `LLM_PROVIDER=groq` or `openai`
- ❌ Wrong port format: `METRICS_PORT="8000"` → ✅ `METRICS_PORT=8000`
- ❌ Wrong Groq model: `LLM_MODEL=gpt-4` → ✅ `LLM_MODEL=llama-3.1-70b-versatile`

## Customize Settings

### Slower Network (< 10 Mbps normal speed)
```env
HIGH_RISK_THRESHOLD=2
MEDIUM_RISK_THRESHOLD=10
MONITORING_INTERVAL=600  # Less frequent tests
```

### Faster Network (> 100 Mbps normal speed)
```env
HIGH_RISK_THRESHOLD=50
MEDIUM_RISK_THRESHOLD=100
```

### High Latency Connection
```env
GOOD_PING_THRESHOLD=100
POOR_PING_THRESHOLD=500
```

### Development/Testing
```env
MONITORING_INTERVAL=60   # Every minute
LOG_LEVEL=DEBUG          # Detailed logs
```

### Production
```env
MONITORING_INTERVAL=300
LOG_LEVEL=INFO
```

## Post-Installation

### Recommended Actions
- [ ] Bookmark Grafana dashboard: http://localhost:3000
- [ ] Set up automatic startup:
  - Windows: Add to Task Scheduler
  - Linux: Add to systemd
  - Mac: Add to Launch Agents
- [ ] Document your .env settings
- [ ] Test alert behavior by disconnecting internet briefly
- [ ] Monitor first 24 hours to ensure stability

### Optional Enhancements
- [ ] Configure Grafana alerts for critical conditions
- [ ] Set up email notifications (requires SMTP configuration)
- [ ] Create additional custom dashboard panels
- [ ] Export historical data periodically
- [ ] Set up remote access (with proper security)

## Maintenance Schedule

### Daily
- [ ] Check Grafana dashboard for anomalies
- [ ] No action needed (system is autonomous)

### Weekly
- [ ] Review logs for errors: `docker-compose logs --tail=100`
- [ ] Check disk space: `docker system df`
- [ ] Verify all containers running: `docker-compose ps`

### Monthly
- [ ] Update Docker images: `docker-compose pull`
- [ ] Rebuild containers: `docker-compose up -d --build`
- [ ] Review and adjust thresholds if needed
- [ ] Check LLM API usage/costs

### As Needed
- [ ] Adjust `MONITORING_INTERVAL` based on needs
- [ ] Export data before disk cleanup
- [ ] Backup `.env` configuration

## Success Criteria

You know the system is working correctly when:

✅ **Dashboard Shows**:
- Current download speed gauge with color
- Risk level indicator
- Quality score
- Trend graphs with data points

✅ **Logs Show** (every interval):
- "Starting speed test..."
- "Speed test completed: Download=... Mbps"
- "Prediction: Next speed=... Mbps"
- "Quality Analysis: Quality=..."
- "Final decision: ..."

✅ **Metrics Endpoint Returns** (http://localhost:8000/metrics):
- `network_download_speed_mbps` with value
- `network_risk_level` with value
- Multiple metric types (gauges, counters)

✅ **System Behavior**:
- Continuous operation without crashes
- Regular measurements (check timestamps)
- Appropriate decisions based on quality
- No repeated errors in logs

## Troubleshooting

If something isn't working, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for detailed solutions.

Quick fixes:
```bash
# Restart everything
docker-compose restart

# Full reset
docker-compose down
docker-compose up -d --build

# Check what's wrong
docker-compose logs --tail=100

# Verify configuration
cat .env | grep -v API_KEY
```

## Getting Help

If you're stuck:

1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Review logs: `docker-compose logs`
3. Verify configuration: `cat .env`
4. Check system requirements
5. Try complete reset (see Troubleshooting)

## Next Steps

Once everything is running:

1. **Explore the Dashboard**
   - Try different time ranges
   - Hover over graphs for details
   - Watch data update in real-time

2. **Understand Your Network**
   - Observe speed patterns throughout the day
   - Note when degradation typically occurs
   - Compare predicted vs actual speeds

3. **Fine-tune Settings**
   - Adjust thresholds to match your needs
   - Modify monitoring frequency
   - Customize alert sensitivity

4. **Learn from Decisions**
   - Review supervisor decisions in logs
   - Understand why certain actions were taken
   - Adjust configuration if needed

5. **Plan Actions**
   - Note recurring issues
   - Identify times of poor performance
   - Use insights to improve your network

---

**Congratulations! Your autonomous network monitor is now running! 🎉**
