"""
Main entry point for Agentic AI Network Monitor using LangGraph.
"""
import logging
import sys
import time

from config import config
from agentic_monitor import AgenticNetworkMonitor
from metrics_exporter import MetricsExporter

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('network_monitor_agentic.log')
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for agentic monitor."""
    logger.info("=" * 80)
    logger.info("STARTING AGENTIC AI NETWORK MONITORING SYSTEM")
    logger.info("Powered by LangGraph & LangChain")
    logger.info("=" * 80)
    logger.info(f"LLM Provider: {config.llm_provider}")
    logger.info(f"LLM Model: {config.llm_model}")
    logger.info(f"Monitoring interval: {config.monitoring_interval} seconds")
    logger.info(f"Metrics endpoint: http://0.0.0.0:{config.metrics_port}/metrics")
    logger.info("=" * 80)
    
    try:
        # Initialize the agentic monitor
        monitor = AgenticNetworkMonitor()
        
        # Initialize metrics exporter
        metrics = MetricsExporter(port=config.metrics_port)
        try:
            metrics.start()
        except Exception as e:
            logger.error(f"Failed to start metrics server: {e}")
            logger.warning("Continuing without metrics server...")
        
        # Main monitoring loop
        iteration = 0
        while True:
            iteration += 1
            
            try:
                # Run one iteration through the agent graph
                final_state = monitor.run_iteration(iteration)
                
                # Update metrics if we have valid data
                if final_state.get("current_measurement"):
                    current = final_state["current_measurement"]
                    metrics.update_measurement(current)
                    
                    if final_state.get("predicted_speed"):
                        from ml_predictor import Prediction
                        pred = Prediction(
                            predicted_download_mbps=final_state["predicted_speed"],
                            risk_level=final_state["risk_level"],
                            confidence=0.8,
                            trend=final_state["trend"]
                        )
                        metrics.update_prediction(pred)
                    
                    if final_state.get("quality"):
                        from llm_analyzer import QualityAnalysis
                        qual = QualityAnalysis(
                            quality=final_state["quality"],
                            reason=final_state["quality_reason"],
                            recommended_action=final_state["recommended_action"],
                            confidence=0.8
                        )
                        metrics.update_quality(qual)
                    
                    if final_state.get("final_decision"):
                        from supervisors import SupervisorDecision
                        dec = SupervisorDecision(
                            decision=final_state["final_decision"],
                            reason=final_state["decision_reason"],
                            severity=3,
                            supervisor="agentic"
                        )
                        metrics.update_decision(dec)
                
                # Summary
                logger.info(f"\n{'='*80}")
                logger.info("AGENTIC ITERATION SUMMARY")
                logger.info(f"{'='*80}")
                if final_state.get("current_measurement"):
                    logger.info(f"Speed: {final_state['current_measurement'].download_mbps} Mbps")
                    logger.info(f"Predicted: {final_state.get('predicted_speed', 0):.2f} Mbps")
                    logger.info(f"Quality: {final_state.get('quality', 'unknown')}")
                    logger.info(f"Decision: {final_state.get('final_decision', 'unknown')}")
                    logger.info(f"Reason: {final_state.get('decision_reason', 'N/A')}")
                logger.info(f"{'='*80}\n")
                
            except KeyboardInterrupt:
                logger.info("\nReceived shutdown signal, stopping agentic monitor...")
                break
            except Exception as e:
                logger.error(f"Error in monitoring iteration: {e}", exc_info=True)
            
            # Wait for next iteration
            logger.info(f"💤 Waiting {config.monitoring_interval} seconds until next check...")
            time.sleep(config.monitoring_interval)
        
        logger.info("Agentic Network Monitor stopped")
        
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
