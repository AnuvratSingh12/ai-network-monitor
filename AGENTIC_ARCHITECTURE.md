# 🤖 Agentic AI Architecture with LangGraph

## Overview

This system now includes a **LangGraph-based agentic implementation** that uses autonomous AI agents to monitor, analyze, and make decisions about your network performance.

## Why LangGraph?

LangGraph provides a powerful framework for building **stateful, multi-agent systems**:

✅ **State Management** - Clean state transitions between agents  
✅ **Agent Orchestration** - Coordinated multi-agent workflows  
✅ **LangChain Integration** - Direct access to LLM reasoning  
✅ **Debugging** - Visual graph inspection and tracing  
✅ **Flexibility** - Easy to add new agents or modify flow  

## Agent Architecture

### 🎯 Agent Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENTIC AI MONITOR                       │
│                   (LangGraph StateGraph)                    │
└─────────────────────────────────────────────────────────────┘

         [START]
            │
            ▼
┌──────────────────────┐
│  🔍 Speed Measure    │  Agent 1: Measures network performance
│      Agent           │  - Runs speedtest
│                      │  - Updates history
│                      │  - Records metrics
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  📊 Prediction       │  Agent 2: ML + LLM prediction
│      Agent           │  - Analyzes trends
│                      │  - Predicts future speed
│                      │  - Classifies risk level
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  🧠 Quality Analysis │  Agent 3: LLM quality evaluation
│      Agent           │  - Evaluates performance
│                      │  - Determines quality score
│                      │  - Recommends action
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  👨‍💼 Performance      │  Agent 4: First-level supervisor
│   Supervisor Agent   │  - Tactical decisions
│                      │  - Evaluates current state
│                      │  - Makes initial decision
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  🏢 Global           │  Agent 5: Strategic supervisor
│   Supervisor Agent   │  - Pattern detection
│                      │  - Override authority
│                      │  - Final decision making
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  ⚡ Action           │  Agent 6: Executes decisions
│   Execution Agent    │  - Logs actions
│                      │  - Triggers alerts
│                      │  - Implements responses
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  📈 Metrics          │  Agent 7: Updates monitoring
│   Update Agent       │  - Updates Prometheus
│                      │  - Records state
│                      │  - Prepares for next cycle
└──────────┬───────────┘
           │
           ▼
         [END]
           │
           │ (wait interval)
           │
           └──────────> [START] (next iteration)
```

## Agent Details

### 1️⃣ Speed Measure Agent
**Purpose**: Collect network performance data

**Input**: Previous state  
**Output**: Current measurement + updated history  
**Tools**: speedtest-cli library  
**Decision**: Pass measurement to next agent  

**LangChain Components**:
- No direct LLM call (hardware measurement)
- Updates state for downstream agents

---

### 2️⃣ Prediction Agent
**Purpose**: Predict future network performance

**Input**: Historical measurements  
**Output**: Predicted speed, risk level, trend  
**Tools**: LLM reasoning + statistical analysis  
**Decision**: Risk classification  

**LangChain Components**:
```python
ChatGroq/ChatOpenAI/ChatAnthropic
↓
HumanMessage: "Analyze trends and predict..."
↓
AIMessage: "PREDICTED_SPEED: 45.2, RISK_LEVEL: low..."
```

**Agent Reasoning**:
- Analyzes speed patterns
- Considers historical context
- Makes informed prediction
- Explains reasoning

---

### 3️⃣ Quality Analysis Agent
**Purpose**: Evaluate network quality holistically

**Input**: Current + predicted performance  
**Output**: Quality score, reason, recommendation  
**Tools**: LLM reasoning  
**Decision**: Quality classification  

**LangChain Components**:
```python
ChatGroq/ChatOpenAI/ChatAnthropic
↓
HumanMessage: "Evaluate quality given metrics..."
↓
AIMessage: "QUALITY: good, REASON: Stable performance..."
```

**Agent Reasoning**:
- Holistic quality evaluation
- Context-aware analysis
- Human-readable explanations
- Actionable recommendations

---

### 4️⃣ Performance Supervisor Agent
**Purpose**: Make tactical operational decisions

**Input**: Quality analysis + predictions  
**Output**: Performance decision  
**Tools**: Rule-based + LLM context  
**Decision**: Tactical action  

**Agent Logic**:
- High risk + degrading → preemptive_optimize
- Poor quality → alert/optimize
- Average quality → optimize/monitor
- Good quality → monitor

---

### 5️⃣ Global Supervisor Agent
**Purpose**: Strategic oversight with override authority

**Input**: All previous agent outputs  
**Output**: Final decision with override if needed  
**Tools**: Pattern detection + state memory  
**Decision**: Strategic action  

**Override Conditions**:
- 3+ consecutive poor measurements → critical_alert
- 5+ consecutive degrading → critical_alert
- 3+ consecutive high risk → preemptive_alert
- Speed < 1 Mbps → critical_alert
- Ping > 500ms → alert

**State Management**:
- Tracks `poor_quality_count`
- Tracks `degradation_count`
- Tracks `high_risk_count`
- Persists across iterations

---

### 6️⃣ Action Execution Agent
**Purpose**: Execute the final decision

**Input**: Final decision + reason  
**Output**: Logged action  
**Tools**: Logging system  
**Decision**: None (executes)  

**Actions**:
- `monitor` → INFO log
- `optimize` → WARNING log
- `preemptive_optimize` → WARNING log
- `alert` → ERROR log
- `preemptive_alert` → ERROR log
- `critical_alert` → CRITICAL log

---

### 7️⃣ Metrics Update Agent
**Purpose**: Update monitoring systems

**Input**: All state data  
**Output**: Updated metrics  
**Tools**: Prometheus client  
**Decision**: None (updates)  

**Updates**:
- Current speed metrics
- Prediction metrics
- Quality scores
- Decision severity
- State counters

## State Schema

```python
class NetworkMonitorState(TypedDict):
    # Measurements
    current_measurement: SpeedMeasurement
    history: List[SpeedMeasurement]
    
    # Predictions (Agent 2)
    predicted_speed: float
    risk_level: str
    trend: str
    
    # Quality Analysis (Agent 3)
    quality: str
    quality_reason: str
    recommended_action: str
    
    # Decisions (Agents 4 & 5)
    performance_decision: str
    global_decision: str
    final_decision: str
    decision_reason: str
    
    # Pattern Detection (Agent 5)
    poor_quality_count: int
    degradation_count: int
    high_risk_count: int
    
    # Agent Communication
    messages: List[Message]
    iteration: int
```

## LangChain Integration

### LLM Providers Supported

```python
# Groq (Recommended - Free & Fast)
ChatGroq(
    api_key=config.llm_api_key,
    model_name="llama-3.1-70b-versatile",
    temperature=0.3
)

# OpenAI
ChatOpenAI(
    api_key=config.llm_api_key,
    model_name="gpt-4",
    temperature=0.3
)

# Anthropic
ChatAnthropic(
    api_key=config.llm_api_key,
    model_name="claude-3-sonnet-20240229",
    temperature=0.3
)
```

### Message Flow

```
User Input (Measurement data)
    ↓
HumanMessage → LLM Agent
    ↓
AIMessage (Analysis/Decision)
    ↓
State Update
    ↓
Next Agent
```

## Advantages of Agentic Approach

### 1. **Modularity**
Each agent has a single responsibility, making the system:
- Easy to understand
- Simple to test
- Straightforward to modify

### 2. **Intelligent Reasoning**
LLMs provide:
- Context-aware analysis
- Natural language explanations
- Adaptive decision making
- Pattern recognition

### 3. **State Persistence**
LangGraph manages:
- Historical context
- Pattern counters
- Agent communication
- Decision chain

### 4. **Observability**
You can:
- Trace agent decisions
- Debug state transitions
- Understand reasoning
- Monitor agent performance

### 5. **Extensibility**
Easy to add:
- New agents (e.g., notification agent)
- New tools (e.g., network diagnostics)
- New decision types
- New metrics

## Running the Agentic Version

The system is now **configured to use the agentic LangGraph version** by default.

### Check Logs

```bash
docker-compose logs -f monitor
```

You'll see agent-style logging:
```
🤖 Agent: Measuring network speed...
✓ Measured: 45.3 Mbps down, 12.1 Mbps up, 23 ms ping

🤖 Agent: Predicting network performance...
✓ Predicted: 44.8 Mbps, Risk: low, Trend: stable

🤖 Agent: Analyzing network quality with AI...
✓ Quality: good, Action: monitor
  Reason: Performance stable, all metrics within acceptable range

🤖 Agent: Performance Supervisor decision...
✓ Performance decision: monitor

🤖 Agent: Global Supervisor evaluation...
✓ Global decision: Accept monitor

🤖 Agent: Executing action...
✓ Action: MONITOR - Continue normal operation

🤖 Agent: Updating metrics...
✓ Metrics updated
```

## Comparing Approaches

### Standard Implementation
```python
# Direct, procedural flow
measurement = speed_monitor.measure()
prediction = ml_predictor.predict(history)
quality = llm_analyzer.analyze(...)
decision = supervisor.decide(...)
```

**Pros**:
- Simple and direct
- Less overhead
- Fast execution

**Cons**:
- Less flexible
- Harder to extend
- Less observable

### Agentic Implementation (LangGraph)
```python
# Agent-based flow
workflow.add_node("measure", agent_1)
workflow.add_node("predict", agent_2)
workflow.add_node("analyze", agent_3)
workflow.add_edge("measure", "predict")
# ... etc
final_state = workflow.invoke(initial_state)
```

**Pros**:
- Highly modular
- Easy to extend
- Observable & debuggable
- LangChain ecosystem
- Natural for agentic AI

**Cons**:
- Slightly more overhead
- More dependencies

## Configuration

No configuration changes needed! The `.env` file works for both versions:

```env
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-70b-versatile
LLM_API_KEY=your_key_here
```

## Monitoring Agent Performance

### View Agent Messages

Each agent adds messages to the state:
```python
state["messages"] # List of all agent communications
```

### Track Decision Chain

```python
state["performance_decision"]  # First-level decision
state["global_decision"]       # Second-level decision
state["final_decision"]        # Final action
state["decision_reason"]       # Explanation
```

### Pattern Detection

```python
state["poor_quality_count"]    # Consecutive poor measurements
state["degradation_count"]     # Consecutive degrading trends
state["high_risk_count"]       # Consecutive high risk predictions
```

## Extending the System

### Adding a New Agent

```python
def new_agent(state: NetworkMonitorState) -> Dict:
    """Your new agent logic."""
    # Do something
    return {"new_field": value}

# Add to workflow
workflow.add_node("new_agent", new_agent)
workflow.add_edge("existing_agent", "new_agent")
```

### Adding Tools

```python
from langchain.tools import tool

@tool
def check_router_status():
    """Check if router is responding."""
    # Tool logic
    return status

# Use in agent
tools = [check_router_status]
agent_with_tools = create_agent(llm, tools)
```

## Best Practices

1. **Keep Agents Focused**: Each agent should do one thing well
2. **Use State Wisely**: Only add what's needed to state
3. **Log Clearly**: Agent actions should be observable
4. **Handle Errors**: Agents should fail gracefully
5. **Test Independently**: Each agent can be tested in isolation

## Future Enhancements

Possible additions to the agentic system:

- **Notification Agent**: Send emails/SMS
- **Diagnostic Agent**: Run network diagnostics
- **Remediation Agent**: Auto-restart router
- **Learning Agent**: Improve predictions over time
- **Report Agent**: Generate daily summaries
- **Multi-Network Agent**: Monitor multiple locations

## Conclusion

The agentic LangGraph implementation provides:

✅ Powerful agent-based architecture  
✅ LangChain ecosystem benefits  
✅ Modular, extensible design  
✅ Clear agent responsibilities  
✅ Observable decision making  
✅ Easy to understand and modify  

Perfect for learning and working with **agentic AI patterns**! 🚀
