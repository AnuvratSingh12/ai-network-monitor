# 🌐 Autonomous AI Home Network Monitoring System

A fully autonomous AI-powered system that continuously monitors your home internet connection, predicts slowdowns before they happen, evaluates network quality using LLMs, makes automated decisions, and provides real-time visualization through beautiful dashboards.

![System Architecture](https://img.shields.io/badge/AI-Powered-blue) ![Docker](https://img.shields.io/badge/Docker-Ready-green) ![Python](https://img.shields.io/badge/Python-3.11-yellow) ![Groq](https://img.shields.io/badge/Groq-FREE-orange) ![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-purple)

> **🚀 Quick Start with Groq (FREE!)**: If you have a Groq API key, run `.\setup-groq.ps1` for instant setup! See [GROQ_SETUP.md](GROQ_SETUP.md) for details.

> **🤖 NEW: Agentic AI with LangGraph!** This system now uses **LangGraph** for stateful multi-agent workflows. See [AGENTIC_ARCHITECTURE.md](AGENTIC_ARCHITECTURE.md) for details.

## 🎯 What Does It Do?

This system acts as an **autonomous network operations center** for your home:

- 📊 **Continuous Monitoring**: Measures download speed, upload speed, and ping latency at regular intervals
- 🤖 **ML Predictions**: Uses machine learning to predict future network performance and classify risk levels
- 🧠 **LLM Analysis**: Employs AI language models to analyze network quality and recommend actions
- 👁️ **Two-Level Supervision**: Dual supervisor system makes autonomous decisions with override capability
- 📈 **Real-time Metrics**: Exports Prometheus metrics for monitoring
- 📱 **Beautiful Dashboards**: Grafana dashboards for visualization
- 🐳 **Docker Deployment**: Complete containerized setup with one command

## ✨ Key Features

### 1️⃣ Continuous WiFi Monitoring
- Download speed (Mbps)
- Upload speed (Mbps)
- Ping latency (ms)
- Automatic measurement at configurable intervals

### 2️⃣ Historical Memory
- Stores measurement history
- Enables trend detection
- Supports prediction algorithms
- Configurable history size

### 3️⃣ ML-Based Predictions
- Predicts next download speed using linear regression
- Classifies risk levels:
  - **High Risk**: < 10 Mbps
  - **Medium Risk**: 10-30 Mbps
  - **Low Risk**: > 30 Mbps
- Calculates trend direction (improving/stable/degrading)
- Provides confidence scores

### 4️⃣ LLM Quality Analysis
Analyzes network performance using AI and returns:
- **Quality**: good | average | poor
- **Reason**: Detailed explanation
- **Recommended Action**: monitor | optimize | alert

Supports multiple LLM providers:
- **Groq** (Llama 3.1, Mixtral) - Fast & Free! ⚡
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- Ollama (Local LLMs)

### 5️⃣ Two-Level Supervision

**Performance Supervisor** (Level 1):
- Evaluates current conditions
- Makes operational decisions
- Actions: monitor, optimize, preemptive_optimize, alert

**Global Supervisor** (Level 2):
- Pattern detection across history
- Override authority for critical situations
- Actions: preemptive_alert, critical_alert
- Detects:
  - Repeated poor performance
  - Sustained degradation
  - High failure risk patterns

### 🤖 Agentic AI Implementation (LangGraph)

The system uses **LangGraph** to orchestrate autonomous AI agents:

**7 Specialized Agents**:
1. **Speed Measure Agent** - Collects network metrics
2. **Prediction Agent** - ML + LLM forecasting
3. **Quality Analysis Agent** - LLM-powered evaluation
4. **Performance Supervisor Agent** - Tactical decisions
5. **Global Supervisor Agent** - Strategic oversight
6. **Action Execution Agent** - Implements decisions
7. **Metrics Update Agent** - Updates monitoring

**Benefits**:
- 🔄 Stateful workflow management
- 🧩 Modular agent architecture
- 📊 Observable decision chains
- 🔧 Easy to extend with new agents
- 🎯 LangChain ecosystem integration

See [AGENTIC_ARCHITECTURE.md](AGENTIC_ARCHITECTURE.md) for complete details!

### 6️⃣ Autonomous Actions

| Condition | Action | Response |
|-----------|--------|----------|
| Stable performance | Monitor | Continue normal operation |
| Average quality | Optimize | Suggest improvements |
| Predicted drop | Preemptive Optimize | Prepare for degradation |
| Poor quality | Alert | Immediate attention needed |
| Critical degradation | Critical Alert | Emergency intervention |

### 7️⃣ Prometheus Metrics

Exposed metrics include:
- `network_download_speed_mbps` - Current download speed
- `network_upload_speed_mbps` - Current upload speed
- `network_ping_latency_ms` - Current latency
- `network_predicted_download_mbps` - Predicted speed
- `network_risk_level` - Risk classification (0=low, 1=medium, 2=high)
- `network_quality_score` - Quality score (0=poor, 1=average, 2=good)
- `network_decision_severity` - Decision severity (1-5)
- `network_trend_indicator` - Trend direction (-1=degrading, 0=stable, 1=improving)
- `network_measurements_total` - Total measurement count
- `network_alerts_total` - Alert counts by type

### 8️⃣ Grafana Dashboard

Beautiful real-time dashboard with:
- Current speed gauges
- Risk level indicators
- Quality score visualization
- Decision severity meter
- Speed trends over time
- Latency graphs
- Upload speed monitoring
- Alert distribution
- Trend indicators
- Confidence metrics

### 9️⃣ Docker Deployment

Complete containerized stack:
- AI monitoring service
- Prometheus for metrics collection
- Grafana for visualization
- Automated provisioning
- Persistent storage

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- LLM API key (Groq [recommended - free!], OpenAI, Anthropic, or local Ollama)

### Installation

1. **Clone or create the project directory**:
```bash
cd d:\AI\WifiAnalyser
```

2. **Configure environment variables**:
```bash
cp .env.example .env
```

3. **Edit `.env` file** and add your LLM API key:

For Groq (Recommended - Fast & Free):
```env
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=your-groq-api-key-here
```
> Get free Groq API key at: https://console.groq.com/keys

For OpenAI:
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_API_KEY=your-openai-api-key-here
```

For Anthropic:
```env
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-sonnet-20240229
LLM_API_KEY=your-anthropic-api-key
```

For local Ollama:
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama2
LLM_BASE_URL=http://host.docker.internal:11434
```

4. **Start the system**:
```bash
docker-compose up -d
```

That's it! The system will start monitoring immediately.

## 📊 Accessing Dashboards

Once running, access:

- **Grafana Dashboard**: http://localhost:3000
  - Username: `admin`
  - Password: `admin` (change in `.env`)
  - Dashboard: "AI Network Monitor Dashboard"

- **Prometheus**: http://localhost:9090

- **Metrics Endpoint**: http://localhost:8000/metrics

## ⚙️ Configuration

All configuration is done via environment variables in `.env`:

### Monitoring Settings
```env
MONITORING_INTERVAL=300      # Seconds between measurements (default: 5 minutes)
HISTORY_SIZE=100            # Number of measurements to keep in memory
```

### Thresholds
```env
HIGH_RISK_THRESHOLD=10      # Mbps - below this is high risk
MEDIUM_RISK_THRESHOLD=30    # Mbps - below this is medium risk
GOOD_PING_THRESHOLD=50      # ms - below this is good
POOR_PING_THRESHOLD=200     # ms - above this is poor
```

### Prediction
```env
PREDICTION_WINDOW=10        # Number of measurements for ML prediction
```

### LLM Configuration
```env
LLM_PROVIDER=groq          # groq | openai | anthropic | ollama
LLM_MODEL=llama-3.1-70b-versatile  # Model name
LLM_API_KEY=your-key       # API key
LLM_BASE_URL=              # Optional: custom endpoint
```

**Groq Models** (all free):
- `llama-3.1-70b-versatile` - Best quality (recommended)
- `llama-3.1-8b-instant` - Fastest
- `mixtral-8x7b-32768` - Alternative

### Supervisor Settings
```env
POOR_PERFORMANCE_COUNT=3           # Consecutive poor measurements for alert
SUSTAINED_DEGRADATION_COUNT=5      # Consecutive degrading trends for alert
```

### System Settings
```env
METRICS_PORT=8000          # Port for metrics endpoint
LOG_LEVEL=INFO            # DEBUG | INFO | WARNING | ERROR
```

## 📁 Project Structure

```
WifiAnalyser/
├── app/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── speed_monitor.py       # Speed testing
│   ├── ml_predictor.py        # ML predictions
│   ├── llm_analyzer.py        # LLM quality analysis
│   ├── supervisors.py         # Two-level supervisor system
│   ├── metrics_exporter.py    # Prometheus metrics
│   ├── main.py               # Main orchestration loop
│   └── requirements.txt      # Python dependencies
├── grafana/
│   ├── dashboards/
│   │   └── network-monitor.json      # Dashboard configuration
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml        # Prometheus datasource
│       └── dashboards/
│           └── default.yml           # Dashboard provisioning
├── Dockerfile                # Container image
├── docker-compose.yml        # Multi-service orchestration
├── prometheus.yml           # Prometheus configuration
├── .env.example            # Example environment variables
└── README.md              # This file
```

## 🔍 Workflow Architecture

```
Measure Speed
   ↓
Store History
   ↓
Predict Slowdown (ML)
   ↓
LLM Analysis
   ↓
Performance Supervisor
   ↓
Global Supervisor
   ↓
Execute Action
   ↓
Update Metrics
   ↓
Wait (interval)
   ↓
Repeat Forever
```

## 📝 Logging

The system logs all activities:

- Measurement results
- ML predictions
- LLM analysis
- Supervisor decisions
- Executed actions

Logs are available:
- Container stdout: `docker-compose logs -f monitor`
- Log file: `network_monitor.log` (inside container)

View logs:
```bash
# All services
docker-compose logs -f

# Monitor service only
docker-compose logs -f monitor

# Last 100 lines
docker-compose logs --tail=100 monitor
```

## 🛠️ Management Commands

### Start the system
```bash
docker-compose up -d
```

### Stop the system
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f
```

### Restart services
```bash
docker-compose restart
```

### Rebuild after code changes
```bash
docker-compose up -d --build
```

### Check status
```bash
docker-compose ps
```

## 🧪 Testing Without LLM

If you want to test without an LLM API key, the system includes a fallback rule-based analyzer that will automatically activate if the LLM fails:

```env
# Leave LLM_API_KEY empty or invalid
LLM_API_KEY=
```

The system will continue to work using rule-based quality analysis.

## 🎨 Dashboard Features

The Grafana dashboard includes:

1. **Top Row Gauges**:
   - Current download speed with thresholds
   - Risk level indicator
   - Network quality score
   - Decision severity meter

2. **Time Series Graphs**:
   - Download speed trend (current vs predicted)
   - Ping latency over time
   - Upload speed monitoring

3. **Analytics**:
   - Alert distribution pie chart
   - Total measurements counter
   - Network trend indicator
   - Prediction confidence
   - Quality analysis confidence

4. **Auto-refresh**: Updates every 30 seconds

## 🔒 Security Notes

- Change default Grafana password in `.env`
- Keep LLM API keys secure in `.env` file
- Add `.env` to `.gitignore` (already included)
- Consider using Docker secrets for production

## 🐛 Troubleshooting

### System not measuring
- Check internet connectivity
- Verify container is running: `docker-compose ps`
- Check logs: `docker-compose logs monitor`

### LLM analysis failing
- Verify API key is correct
- Check API quota/limits
- Review logs for specific errors
- System will fallback to rule-based analysis

### Metrics not updating
- Verify metrics endpoint: http://localhost:8000/metrics
- Check Prometheus targets: http://localhost:9090/targets
- Restart services: `docker-compose restart`

### Dashboard not showing data
- Verify Prometheus datasource in Grafana
- Check time range in dashboard
- Ensure measurements are running

## 🔄 Updating

To update the system:

```bash
# Pull latest changes
git pull

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

## 📦 Requirements

### System Requirements
- Docker 20.10+
- Docker Compose 2.0+
- 512MB RAM minimum
- Internet connection for testing

### LLM Requirements
- **Groq API key** (Recommended - FREE with generous limits!) OR
- OpenAI API key OR
- Anthropic API key OR
- Local Ollama installation

## 🎯 Success Criteria

✅ Runs continuously without intervention  
✅ Monitors home network automatically  
✅ Predicts slowdowns before they happen  
✅ Classifies network quality intelligently  
✅ Makes autonomous decisions  
✅ Exports comprehensive metrics  
✅ Displays real-time dashboards  
✅ Runs completely in Docker  
✅ Requires no manual interaction  

## 📈 Future Enhancements

Potential improvements:
- Email/SMS alerts
- Integration with home automation
- Multiple location monitoring
- Advanced ML models (LSTM, Prophet)
- Historical data persistence
- Mobile app
- ISP outage detection
- Speed test scheduling optimization

## 📄 License

MIT License - feel free to use and modify as needed.

## 🤝 Contributing

Contributions welcome! Feel free to submit issues or pull requests.

## 💡 Tips

- Start with a 5-minute interval for testing, then adjust
- Monitor the first few cycles to ensure everything works
- Adjust thresholds based on your internet plan
- Check Grafana dashboard for insights
- Review logs periodically for system health

## 📞 Support

If you encounter issues:
1. Check the logs: `docker-compose logs -f`
2. Verify configuration in `.env`
3. Review the troubleshooting section
4. Check Docker container status

---

**Built with ❤️ for autonomous home network monitoring**
