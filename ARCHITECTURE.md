# System Architecture Documentation

## Overview
The Autonomous AI Home Network Monitoring System is a multi-component architecture designed to continuously monitor, predict, analyze, and respond to network performance issues autonomously.

## Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     MONITORING LOOP                         │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐ │
│  │              │    │              │    │              │ │
│  │  Speed Test  │───▶│   Storage    │───▶│ Historical   │ │
│  │  (speedtest) │    │   (deque)    │    │   Memory     │ │
│  │              │    │              │    │              │ │
│  └──────────────┘    └──────────────┘    └──────────────┘ │
│         │                                        │         │
│         │                                        │         │
│         ▼                                        ▼         │
│  ┌──────────────┐                       ┌──────────────┐  │
│  │              │                       │              │  │
│  │  ML Predictor│◀──────────────────────│  Prediction  │  │
│  │  (sklearn)   │                       │   Model      │  │
│  │              │                       │              │  │
│  └──────────────┘                       └──────────────┘  │
│         │                                                  │
│         │ Risk Classification                             │
│         │ (High/Medium/Low)                               │
│         │                                                  │
│         ▼                                                  │
│  ┌──────────────┐                       ┌──────────────┐  │
│  │              │                       │              │  │
│  │ LLM Analyzer │◀──────────────────────│  Quality     │  │
│  │ (GPT/Claude) │                       │  Assessment  │  │
│  │              │                       │              │  │
│  └──────────────┘                       └──────────────┘  │
│         │                                                  │
│         │ Quality Score                                   │
│         │ (Good/Average/Poor)                            │
│         │                                                  │
│         ▼                                                  │
│  ┌──────────────────────────────────────────────┐        │
│  │        SUPERVISOR SYSTEM                     │        │
│  │                                              │        │
│  │  ┌────────────────────────────────────────┐ │        │
│  │  │  Performance Supervisor (Level 1)      │ │        │
│  │  │  - Evaluates current conditions        │ │        │
│  │  │  - Makes tactical decisions            │ │        │
│  │  └────────────────────────────────────────┘ │        │
│  │                    │                         │        │
│  │                    ▼                         │        │
│  │  ┌────────────────────────────────────────┐ │        │
│  │  │  Global Supervisor (Level 2)           │ │        │
│  │  │  - Pattern detection                   │ │        │
│  │  │  - Override authority                  │ │        │
│  │  │  - Strategic decisions                 │ │        │
│  │  └────────────────────────────────────────┘ │        │
│  │                                              │        │
│  └──────────────────────────────────────────────┘        │
│         │                                                  │
│         │ Final Decision                                  │
│         │                                                  │
│         ▼                                                  │
│  ┌──────────────┐                       ┌──────────────┐  │
│  │              │                       │              │  │
│  │    Action    │                       │   Logging    │  │
│  │  Execution   │──────────────────────▶│   System     │  │
│  │              │                       │              │  │
│  └──────────────┘                       └──────────────┘  │
│         │                                                  │
│         │                                                  │
│         ▼                                                  │
│  ┌──────────────┐                                         │
│  │              │                                         │
│  │   Metrics    │                                         │
│  │  Exporter    │                                         │
│  │ (Prometheus) │                                         │
│  │              │                                         │
│  └──────────────┘                                         │
│         │                                                  │
└─────────┼──────────────────────────────────────────────────┘
          │
          │ HTTP /metrics
          │
          ▼
┌─────────────────────────────────────────────────────────────┐
│                   VISUALIZATION LAYER                       │
│                                                             │
│  ┌──────────────┐         ┌──────────────┐                │
│  │              │         │              │                │
│  │ Prometheus   │────────▶│   Grafana    │                │
│  │              │         │  Dashboard   │                │
│  │              │         │              │                │
│  └──────────────┘         └──────────────┘                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Measurement Phase
```
Internet Connection
       │
       ▼
speedtest-cli library
       │
       ▼
SpeedMeasurement Object
  - timestamp
  - download_mbps
  - upload_mbps
  - ping_ms
  - server_info
       │
       ▼
History Storage (deque)
```

### 2. Analysis Phase
```
Historical Data
       │
       ├──────────────────┬─────────────────┐
       │                  │                 │
       ▼                  ▼                 ▼
  ML Predictor      Current Data      LLM Analyzer
       │                  │                 │
       ▼                  │                 ▼
  Prediction             │           Quality Analysis
  - predicted_speed      │           - quality
  - risk_level          │           - reason
  - trend               │           - action
  - confidence          │           - confidence
       │                  │                 │
       └──────────────────┴─────────────────┘
                          │
                          ▼
                  Supervisor System
```

### 3. Decision Phase
```
All Analysis Data
       │
       ▼
Performance Supervisor
  - Evaluates conditions
  - Generates decision
       │
       ▼
Global Supervisor
  - Checks patterns
  - May override
       │
       ▼
Final Decision
  - decision type
  - reason
  - severity (1-5)
```

### 4. Action Phase
```
Decision
       │
       ├────────────┬────────────┐
       │            │            │
       ▼            ▼            ▼
   Logging    Metrics       Action
               Export      Execution
```

## Component Details

### SpeedMonitor
**Purpose**: Measure network performance  
**Technology**: speedtest-cli  
**Output**: SpeedMeasurement  
**Frequency**: Configurable interval  

### MLPredictor
**Purpose**: Predict future speeds  
**Technology**: scikit-learn LinearRegression  
**Input**: Historical measurements  
**Output**: Prediction with risk classification  

### LLMAnalyzer
**Purpose**: Intelligent quality assessment  
**Technology**: OpenAI/Anthropic/Ollama  
**Input**: Current + predicted metrics  
**Output**: Quality analysis with recommendations  

### PerformanceSupervisor
**Purpose**: First-level decision making  
**Logic**: Rule-based + ML-informed  
**Actions**: monitor, optimize, preemptive_optimize, alert  

### GlobalSupervisor
**Purpose**: Pattern detection and override  
**Logic**: Time-series pattern analysis  
**Actions**: preemptive_alert, critical_alert  
**Override triggers**:
- Repeated poor performance (3+ consecutive)
- Sustained degradation (5+ consecutive)
- Critical thresholds (< 1 Mbps or > 500ms ping)

### MetricsExporter
**Purpose**: Export metrics for monitoring  
**Technology**: Prometheus client  
**Port**: 8000  
**Format**: Prometheus text format  

## Decision Matrix

| Condition | Performance Supervisor | Global Supervisor |
|-----------|----------------------|-------------------|
| Stable, good quality | monitor | - |
| Average quality | optimize | - |
| Predicted high risk + degrading | preemptive_optimize | - |
| Poor quality | alert | - |
| 3+ consecutive poor | alert | **Override**: critical_alert |
| 5+ consecutive degrading | alert | **Override**: critical_alert |
| 3+ consecutive high risk | alert | **Override**: preemptive_alert |
| Speed < 1 Mbps | alert | **Override**: critical_alert |
| Ping > 500 ms | alert | **Override**: alert |

## Metrics Mapping

| Metric Name | Type | Values | Description |
|------------|------|--------|-------------|
| network_download_speed_mbps | Gauge | 0-∞ | Current download speed |
| network_upload_speed_mbps | Gauge | 0-∞ | Current upload speed |
| network_ping_latency_ms | Gauge | 0-∞ | Current ping latency |
| network_predicted_download_mbps | Gauge | 0-∞ | ML predicted speed |
| network_prediction_confidence | Gauge | 0-1 | ML confidence |
| network_risk_level | Gauge | 0,1,2 | Risk (low/med/high) |
| network_quality_score | Gauge | 0,1,2 | Quality (poor/avg/good) |
| network_quality_confidence | Gauge | 0-1 | LLM confidence |
| network_decision_severity | Gauge | 1-5 | Decision severity |
| network_trend_indicator | Gauge | -1,0,1 | Trend direction |
| network_measurements_total | Counter | 0-∞ | Total measurements |
| network_alerts_total{type} | Counter | 0-∞ | Alerts by type |

## Configuration Parameters

### Timing
- `MONITORING_INTERVAL`: Seconds between measurements (default: 300)
- `HISTORY_SIZE`: Number of measurements to retain (default: 100)

### Thresholds
- `HIGH_RISK_THRESHOLD`: Speed threshold for high risk in Mbps (default: 10)
- `MEDIUM_RISK_THRESHOLD`: Speed threshold for medium risk in Mbps (default: 30)
- `GOOD_PING_THRESHOLD`: Ping threshold for good quality in ms (default: 50)
- `POOR_PING_THRESHOLD`: Ping threshold for poor quality in ms (default: 200)

### Intelligence
- `PREDICTION_WINDOW`: Number of measurements for ML (default: 10)
- `LLM_PROVIDER`: openai | anthropic | ollama
- `LLM_MODEL`: Model name

### Supervision
- `POOR_PERFORMANCE_COUNT`: Consecutive poor for escalation (default: 3)
- `SUSTAINED_DEGRADATION_COUNT`: Consecutive degrading for escalation (default: 5)

## Error Handling

### Speed Test Failures
- Logged as error
- Iteration skipped
- System continues

### LLM Failures
- Automatic fallback to rule-based analysis
- System continues without interruption
- Logged as warning

### Metrics Export Failures
- Logged as error
- System continues monitoring
- Metrics unavailable until restart

## Deployment Architecture

```
Docker Host
│
├── Container: network-monitor
│   ├── Python 3.11
│   ├── Application code
│   ├── Port 8000 (metrics)
│   └── Volume: logs
│
├── Container: prometheus
│   ├── Prometheus server
│   ├── Port 9090 (UI)
│   ├── Volume: prometheus-data
│   └── Scrapes: monitor:8000
│
├── Container: grafana
│   ├── Grafana server
│   ├── Port 3000 (UI)
│   ├── Volume: grafana-data
│   ├── Datasource: prometheus:9090
│   └── Dashboard: network-monitor.json
│
└── Network: monitoring (bridge)
```

## Performance Characteristics

### Resource Usage (Typical)
- CPU: < 5% average
- Memory: ~200-300 MB
- Disk: < 100MB (excluding logs)
- Network: ~50-100 MB per measurement

### Timing
- Speed test: 10-30 seconds
- ML prediction: < 1 second
- LLM analysis: 1-5 seconds
- Total iteration: 15-45 seconds
- Rest period: Configurable (default: 5 minutes)

## Security Considerations

1. **API Keys**: Stored in .env (not in git)
2. **Network Access**: Local network only by default
3. **Grafana Auth**: Username/password protected
4. **Container Isolation**: Each service in separate container
5. **No Privileged Mode**: No elevated permissions required

## Scalability

### Current Limitations
- Single network location
- In-memory history storage
- No historical persistence

### Potential Extensions
- Multiple locations
- Database storage (PostgreSQL, InfluxDB)
- Distributed monitoring
- API for external integrations

## Monitoring the Monitor

Self-monitoring capabilities:
- Health check endpoint (Docker)
- Prometheus metrics about metrics
- Grafana alerts on system metrics
- Log file rotation
- Container restart policies
