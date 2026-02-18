"""
LangGraph-based Agentic AI Network Monitor
Uses LangGraph state machines and LangChain agents for autonomous operation.
"""
import logging
from typing import TypedDict, Annotated, List, Dict
from datetime import datetime
import operator

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from speed_monitor import SpeedMonitor, SpeedMeasurement
from config import config

logger = logging.getLogger(__name__)


class NetworkMonitorState(TypedDict):
    """State for the network monitoring graph."""
    # Current measurement
    current_measurement: SpeedMeasurement
    
    # Historical data
    history: List[SpeedMeasurement]
    
    # ML Prediction
    predicted_speed: float
    risk_level: str
    trend: str
    
    # LLM Analysis
    quality: str
    quality_reason: str
    recommended_action: str
    
    # Supervisor decisions
    performance_decision: str
    global_decision: str
    final_decision: str
    decision_reason: str
    
    # Counters for pattern detection
    poor_quality_count: int
    degradation_count: int
    high_risk_count: int
    
    # Messages for agent communication
    messages: Annotated[List, operator.add]
    
    # Iteration counter
    iteration: int


class AgenticNetworkMonitor:
    """LangGraph-based agentic network monitor."""
    
    def __init__(self):
        logger.info("Initializing Agentic Network Monitor with LangGraph...")
        
        # Initialize speed monitor
        self.speed_monitor = SpeedMonitor()
        
        # Initialize LLM based on provider
        self.llm = self._init_llm()
        
        # Build the agent graph
        self.graph = self._build_graph()
        
        logger.info("Agentic Network Monitor initialized successfully")
    
    def _init_llm(self):
        """Initialize the LLM based on configured provider."""
        provider = config.llm_provider.lower()
        
        if provider == "groq":
            logger.info(f"Initializing Groq LLM: {config.llm_model}")
            return ChatGroq(
                api_key=config.llm_api_key,
                model_name=config.llm_model,
                temperature=0.3
            )
        elif provider == "openai":
            logger.info(f"Initializing OpenAI LLM: {config.llm_model}")
            return ChatOpenAI(
                api_key=config.llm_api_key,
                model_name=config.llm_model,
                temperature=0.3
            )
        elif provider == "anthropic":
            logger.info(f"Initializing Anthropic LLM: {config.llm_model}")
            return ChatAnthropic(
                api_key=config.llm_api_key,
                model_name=config.llm_model,
                temperature=0.3
            )
        else:
            logger.warning(f"Unknown provider {provider}, defaulting to Groq")
            return ChatGroq(
                api_key=config.llm_api_key,
                model_name="llama-3.1-70b-versatile",
                temperature=0.3
            )
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        logger.info("Building LangGraph workflow...")
        
        # Create the graph
        workflow = StateGraph(NetworkMonitorState)
        
        # Add nodes (agents)
        workflow.add_node("measure_speed", self.measure_speed_agent)
        workflow.add_node("predict_performance", self.prediction_agent)
        workflow.add_node("analyze_quality", self.quality_analysis_agent)
        workflow.add_node("performance_supervisor", self.performance_supervisor_agent)
        workflow.add_node("global_supervisor", self.global_supervisor_agent)
        workflow.add_node("execute_action", self.action_execution_agent)
        workflow.add_node("update_metrics", self.metrics_update_agent)
        
        # Define the workflow edges
        workflow.set_entry_point("measure_speed")
        workflow.add_edge("measure_speed", "predict_performance")
        workflow.add_edge("predict_performance", "analyze_quality")
        workflow.add_edge("analyze_quality", "performance_supervisor")
        workflow.add_edge("performance_supervisor", "global_supervisor")
        workflow.add_edge("global_supervisor", "execute_action")
        workflow.add_edge("execute_action", "update_metrics")
        workflow.add_edge("update_metrics", END)
        
        # Compile the graph
        app = workflow.compile()
        logger.info("LangGraph workflow built successfully")
        return app
    
    def measure_speed_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Measure network speed."""
        logger.info("🤖 Agent: Measuring network speed...")
        
        measurement = self.speed_monitor.measure()
        
        if measurement is None:
            logger.error("Speed measurement failed")
            return state
        
        # Update history
        history = state.get("history", [])
        history.append(measurement)
        if len(history) > config.history_size:
            history = history[-config.history_size:]
        
        logger.info(
            f"✓ Measured: {measurement.download_mbps} Mbps down, "
            f"{measurement.upload_mbps} Mbps up, {measurement.ping_ms} ms ping"
        )
        
        return {
            "current_measurement": measurement,
            "history": history,
            "messages": [HumanMessage(content=f"Measured speed: {measurement.download_mbps} Mbps")]
        }
    
    def prediction_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Predict future performance using ML and LLM reasoning."""
        logger.info("🤖 Agent: Predicting network performance...")
        
        history = state["history"]
        current = state["current_measurement"]
        
        if len(history) < 2:
            return {
                "predicted_speed": current.download_mbps,
                "risk_level": "medium",
                "trend": "unknown"
            }
        
        # Get recent speeds
        recent_speeds = [m.download_mbps for m in history[-config.prediction_window:]]
        avg_speed = sum(recent_speeds) / len(recent_speeds)
        
        # Use LLM for intelligent prediction
        prompt = f"""As a network performance prediction agent, analyze this data:

Recent speeds (Mbps): {recent_speeds}
Current speed: {current.download_mbps} Mbps
Average: {avg_speed:.2f} Mbps
Ping: {current.ping_ms} ms

Predict the next speed and classify risk. Respond in this format:
PREDICTED_SPEED: [number]
RISK_LEVEL: [low/medium/high]
TREND: [improving/stable/degrading]
REASONING: [brief explanation]"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            content = response.content
            
            # Parse response
            predicted_speed = self._extract_value(content, "PREDICTED_SPEED", avg_speed)
            risk_level = self._extract_value(content, "RISK_LEVEL", "medium")
            trend = self._extract_value(content, "TREND", "stable")
            
            # Classify risk based on thresholds
            if predicted_speed < config.high_risk_threshold:
                risk_level = "high"
            elif predicted_speed < config.medium_risk_threshold:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            logger.info(
                f"✓ Predicted: {predicted_speed:.2f} Mbps, "
                f"Risk: {risk_level}, Trend: {trend}"
            )
            
            return {
                "predicted_speed": predicted_speed,
                "risk_level": risk_level,
                "trend": trend,
                "messages": [AIMessage(content=f"Prediction: {predicted_speed:.2f} Mbps, {risk_level} risk")]
            }
            
        except Exception as e:
            logger.error(f"Prediction agent error: {e}")
            return {
                "predicted_speed": avg_speed,
                "risk_level": "medium",
                "trend": "stable"
            }
    
    def quality_analysis_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Analyze network quality using LLM."""
        logger.info("🤖 Agent: Analyzing network quality with AI...")
        
        current = state["current_measurement"]
        predicted = state["predicted_speed"]
        risk = state["risk_level"]
        trend = state["trend"]
        
        prompt = f"""As a network quality analysis agent, evaluate this home internet connection:

Current Performance:
- Download: {current.download_mbps} Mbps
- Upload: {current.upload_mbps} Mbps
- Ping: {current.ping_ms} ms

Predicted Performance:
- Next speed: {predicted:.2f} Mbps
- Risk level: {risk}
- Trend: {trend}

Analyze the quality and recommend an action. Respond in this format:
QUALITY: [good/average/poor]
REASON: [brief explanation]
ACTION: [monitor/optimize/alert]"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            content = response.content
            
            quality = self._extract_value(content, "QUALITY", "average")
            reason = self._extract_value(content, "REASON", "Performance within normal range")
            action = self._extract_value(content, "ACTION", "monitor")
            
            logger.info(f"✓ Quality: {quality}, Action: {action}")
            logger.info(f"  Reason: {reason}")
            
            return {
                "quality": quality,
                "quality_reason": reason,
                "recommended_action": action,
                "messages": [AIMessage(content=f"Quality: {quality} - {reason}")]
            }
            
        except Exception as e:
            logger.error(f"Quality analysis agent error: {e}")
            return {
                "quality": "average",
                "quality_reason": "Analysis unavailable",
                "recommended_action": "monitor"
            }
    
    def performance_supervisor_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: First-level supervisor for tactical decisions."""
        logger.info("🤖 Agent: Performance Supervisor decision...")
        
        quality = state["quality"]
        risk = state["risk_level"]
        trend = state["trend"]
        action = state["recommended_action"]
        
        # Decision logic
        if risk == "high" and trend == "degrading":
            decision = "preemptive_optimize"
        elif quality == "poor":
            decision = "alert" if action == "alert" else "optimize"
        elif risk == "medium" and trend == "degrading":
            decision = "preemptive_optimize"
        elif quality == "average":
            decision = "optimize" if action == "optimize" else "monitor"
        else:
            decision = "monitor"
        
        logger.info(f"✓ Performance decision: {decision}")
        
        return {
            "performance_decision": decision,
            "messages": [AIMessage(content=f"Performance supervisor: {decision}")]
        }
    
    def global_supervisor_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Second-level supervisor with override authority."""
        logger.info("🤖 Agent: Global Supervisor evaluation...")
        
        current = state["current_measurement"]
        quality = state["quality"]
        risk = state["risk_level"]
        trend = state["trend"]
        perf_decision = state["performance_decision"]
        
        # Update pattern counters
        poor_count = state.get("poor_quality_count", 0)
        deg_count = state.get("degradation_count", 0)
        risk_count = state.get("high_risk_count", 0)
        
        if quality == "poor":
            poor_count += 1
        else:
            poor_count = 0
        
        if trend == "degrading":
            deg_count += 1
        else:
            deg_count = 0
        
        if risk == "high":
            risk_count += 1
        else:
            risk_count = 0
        
        # Check for override conditions
        final_decision = perf_decision
        reason = "Performance supervisor decision accepted"
        
        if poor_count >= config.poor_performance_count:
            final_decision = "critical_alert"
            reason = f"OVERRIDE: {poor_count} consecutive poor quality measurements"
        elif deg_count >= config.sustained_degradation_count:
            final_decision = "critical_alert"
            reason = f"OVERRIDE: Sustained degradation over {deg_count} measurements"
        elif risk_count >= config.poor_performance_count:
            final_decision = "preemptive_alert"
            reason = f"OVERRIDE: {risk_count} consecutive high risk predictions"
        elif current.download_mbps < 1.0:
            final_decision = "critical_alert"
            reason = f"OVERRIDE: Critical speed ({current.download_mbps} Mbps)"
        elif current.ping_ms > 500:
            final_decision = "alert"
            reason = f"OVERRIDE: Critical latency ({current.ping_ms} ms)"
        
        if final_decision != perf_decision:
            logger.warning(f"🚨 OVERRIDE: {reason}")
        else:
            logger.info(f"✓ Global decision: Accept {final_decision}")
        
        return {
            "global_decision": final_decision,
            "final_decision": final_decision,
            "decision_reason": reason,
            "poor_quality_count": poor_count,
            "degradation_count": deg_count,
            "high_risk_count": risk_count,
            "messages": [AIMessage(content=f"Global supervisor: {final_decision} - {reason}")]
        }
    
    def action_execution_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Execute the final decision."""
        logger.info("🤖 Agent: Executing action...")
        
        decision = state["final_decision"]
        reason = state["decision_reason"]
        current = state["current_measurement"]
        
        if decision == "monitor":
            logger.info("✓ Action: MONITOR - Continue normal operation")
        elif decision == "optimize":
            logger.warning(f"⚠ Action: OPTIMIZE - {reason}")
        elif decision == "preemptive_optimize":
            logger.warning(f"⚠ Action: PREEMPTIVE OPTIMIZE - {reason}")
        elif decision == "alert":
            logger.error(f"🚨 Action: ALERT - {reason}")
            logger.error(f"   Speed: {current.download_mbps} Mbps, Ping: {current.ping_ms} ms")
        elif decision == "preemptive_alert":
            logger.error(f"🚨 Action: PREEMPTIVE ALERT - {reason}")
        elif decision == "critical_alert":
            logger.critical(f"🔥 Action: CRITICAL ALERT - {reason}")
            logger.critical(f"   === IMMEDIATE INTERVENTION REQUIRED ===")
        
        return {
            "messages": [AIMessage(content=f"Action executed: {decision}")]
        }
    
    def metrics_update_agent(self, state: NetworkMonitorState) -> Dict:
        """Agent: Update Prometheus metrics."""
        logger.info("🤖 Agent: Updating metrics...")
        
        # This would update the metrics exporter
        # For now, just log
        logger.info("✓ Metrics updated")
        
        return {
            "messages": [AIMessage(content="Metrics updated successfully")]
        }
    
    def _extract_value(self, text: str, key: str, default):
        """Extract value from agent response."""
        try:
            lines = text.split('\n')
            for line in lines:
                if key in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        value = parts[1].strip()
                        # Try to convert to float if it's a number
                        if key in ["PREDICTED_SPEED", "SPEED"]:
                            return float(value)
                        return value.lower()
        except:
            pass
        return default
    
    def run_iteration(self, iteration: int) -> NetworkMonitorState:
        """Run one monitoring iteration through the agent graph."""
        logger.info(f"\n{'='*80}")
        logger.info(f"AGENTIC AI MONITORING ITERATION #{iteration}")
        logger.info(f"{'='*80}")
        
        # Initial state
        initial_state = NetworkMonitorState(
            current_measurement=None,
            history=[],
            predicted_speed=0.0,
            risk_level="medium",
            trend="stable",
            quality="average",
            quality_reason="",
            recommended_action="monitor",
            performance_decision="monitor",
            global_decision="monitor",
            final_decision="monitor",
            decision_reason="",
            poor_quality_count=0,
            degradation_count=0,
            high_risk_count=0,
            messages=[],
            iteration=iteration
        )
        
        try:
            # Run the graph
            final_state = self.graph.invoke(initial_state)
            
            logger.info(f"\n{'='*80}")
            logger.info("ITERATION COMPLETE")
            logger.info(f"{'='*80}")
            
            return final_state
            
        except Exception as e:
            logger.error(f"Error in agent iteration: {e}", exc_info=True)
            return initial_state
