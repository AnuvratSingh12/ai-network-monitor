# 🚀 Quick Setup with Groq (Recommended!)

Groq provides **FREE, FAST** LLM inference - perfect for this monitoring system!

## Why Groq?

✅ **Completely FREE** - Generous free tier  
✅ **Lightning Fast** - Up to 750 tokens/second  
✅ **High Quality** - Llama 3.1 70B model  
✅ **No Credit Card** - Sign up instantly  
✅ **Great for monitoring** - Perfect for continuous operation  

## Setup Steps

### 1. Get Your Free Groq API Key

1. Go to: **https://console.groq.com/keys**
2. Sign up (takes 30 seconds)
3. Create a new API key
4. Copy the key (starts with `gsk_...`)

### 2. Configure Your System

Create/edit your `.env` file:

```env
# Groq Configuration (FREE & FAST!)
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=gsk_your_key_here

# Other settings (keep defaults)
MONITORING_INTERVAL=300
HIGH_RISK_THRESHOLD=10
MEDIUM_RISK_THRESHOLD=30
```

### 3. Start the System

```powershell
# Windows
.\start.ps1
```

```bash
# Linux/Mac
./start.sh
```

Or manually:
```bash
docker-compose up -d --build
```

### 4. Verify It's Working

Check the logs:
```bash
docker-compose logs -f monitor
```

You should see:
```
LLM Analyzer initialized (provider: groq, model: llama-3.1-70b-versatile)
✓ Quality Analysis: Quality=good, Action=monitor, Reason='...'
```

## Available Groq Models

All models are **FREE**:

### Recommended: Llama 3.1 70B Versatile
```env
LLM_MODEL=llama-3.1-70b-versatile
```
- **Best Quality** - Most accurate analysis
- **Speed**: ~280 tokens/sec
- **Context**: 128K tokens
- **Use for**: Production monitoring

### Fastest: Llama 3.1 8B Instant
```env
LLM_MODEL=llama-3.1-8b-instant
```
- **Ultra Fast** - ~750 tokens/sec
- **Speed**: Fastest available
- **Context**: 128K tokens
- **Use for**: Testing, high-frequency monitoring

### Alternative: Mixtral 8x7B
```env
LLM_MODEL=mixtral-8x7b-32768
```
- **Balanced** - Good speed and quality
- **Speed**: ~480 tokens/sec
- **Context**: 32K tokens
- **Use for**: Alternative option

## Complete .env Example

```env
# ===========================================
# Network Monitor - Groq Configuration
# ===========================================

# Groq Settings (FREE!)
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=gsk_your_actual_key_here

# Monitoring Settings
MONITORING_INTERVAL=300
HISTORY_SIZE=100

# Speed Thresholds (adjust for your connection)
HIGH_RISK_THRESHOLD=10
MEDIUM_RISK_THRESHOLD=30

# Ping Thresholds
GOOD_PING_THRESHOLD=50
POOR_PING_THRESHOLD=200

# Prediction Settings
PREDICTION_WINDOW=10

# Supervisor Settings
POOR_PERFORMANCE_COUNT=3
SUSTAINED_DEGRADATION_COUNT=5

# System Settings
METRICS_PORT=8000
LOG_LEVEL=INFO

# Grafana Settings
GRAFANA_USER=admin
GRAFANA_PASSWORD=admin
```

## Troubleshooting

### Error: "Groq API error: Authentication failed"
**Solution**: Check your API key in `.env`. Make sure it starts with `gsk_` and has no extra spaces.

### Error: "module 'groq' has no attribute..."
**Solution**: Rebuild the container:
```bash
docker-compose down
docker-compose up -d --build
```

### Rate Limiting
Groq free tier limits:
- **30 requests/minute**
- **14,400 requests/day**

With 5-minute intervals (288 requests/day), you're well within limits! 🎉

If you hit limits, increase the interval:
```env
MONITORING_INTERVAL=600  # 10 minutes = 144 requests/day
```

## Performance Comparison

| Provider | Cost/Day* | Speed | Quality |
|----------|-----------|-------|---------|
| **Groq** | **FREE** ⭐ | **Ultra Fast** ⚡ | Excellent |
| OpenAI GPT-4 | $0.50-1.00 | Moderate | Excellent |
| OpenAI GPT-3.5 | $0.10-0.20 | Fast | Good |
| Anthropic | $0.30-0.60 | Moderate | Excellent |
| Ollama | FREE* | Varies | Varies |

*Based on 288 requests/day (5-minute intervals)  
*Ollama requires local hardware

## Why Groq is Perfect for This Project

1. **Always-On Monitoring**: Free tier is generous enough for 24/7 operation
2. **Fast Analysis**: Get quality assessments in < 1 second
3. **No Cost Barrier**: Anyone can run this system
4. **Production Ready**: Reliable and well-maintained API
5. **Great Models**: Access to latest Llama 3.1 models

## Next Steps

Once running:

1. **Monitor Performance**
   - Check Grafana dashboard: http://localhost:3000
   - Watch logs: `docker-compose logs -f monitor`

2. **Verify LLM Analysis**
   - Look for "Quality Analysis" logs
   - Check that decisions make sense

3. **Adjust if Needed**
   - Try different models if desired
   - Tune thresholds for your network
   - Adjust monitoring interval

## Getting Help

- **Groq Console**: https://console.groq.com/
- **Groq Docs**: https://console.groq.com/docs
- **Project Troubleshooting**: See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 🎉 Congratulations!

You're now running a **FREE, AI-powered network monitor** with:
- Continuous monitoring
- ML predictions
- AI quality analysis (via Groq!)
- Beautiful dashboards
- Zero API costs

Enjoy your autonomous network operations center! 🌐✨
