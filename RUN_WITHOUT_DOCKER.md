# Running Without Docker

## Prerequisites
- Python 3.11+ installed
- PowerShell

## Quick Start

### 1. Set up Python environment

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r app/requirements.txt
```

### 2. Configure environment

```powershell
# Copy example config
copy .env.example .env

# Edit .env and add your Groq API key
notepad .env
```

Set your API key:
```env
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=gsk_your_actual_key_here
MONITOR_INTERVAL=300
LOG_LEVEL=INFO
```

### 3. Run the agentic monitor

```powershell
cd app
python main_agentic.py
```

**OR** run the standard version:
```powershell
cd app
python main.py
```

## What You'll See

The monitor will:
- Run speed tests every 5 minutes
- Use 7 AI agents to analyze your network
- Log decisions and actions to console
- Export Prometheus metrics on http://localhost:8000/metrics

## Viewing Metrics

Without Docker, you won't have Grafana/Prometheus automatically, but you can:

1. **View metrics in browser:**
   - Open http://localhost:8000/metrics
   - See raw Prometheus metrics

2. **Install Prometheus/Grafana separately** (optional):
   - Download from their official sites
   - Configure manually using provided configs

## Stopping

Press `Ctrl+C` in the terminal running the monitor.

## Troubleshooting

### Python not found
```powershell
# Install Python 3.11+
winget install Python.Python.3.11
```

### Permission errors on activation
```powershell
# Allow scripts to run
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Module not found
```powershell
# Reinstall dependencies
pip install -r app/requirements.txt --upgrade
```

### Can't install speedtest-cli
```powershell
# Alternative installation
pip install speedtest-cli --force-reinstall
```

## Advantages of This Method
✅ No Docker required
✅ Direct Python execution
✅ Easier debugging
✅ See logs immediately

## Disadvantages
❌ No automatic Grafana dashboard
❌ No Prometheus time-series storage
❌ Manual environment setup
❌ Have to manage Python environment

## Recommendation

For **learning/testing**: Run without Docker (this method)
For **production/monitoring**: Install Docker and use docker-compose
