"""
Main orchestration loop for autonomous network monitoring.
"""
import logging
import time
import sys
from typing import List
from collections import deque

from config import config
from speed_monitor import SpeedMonitor, SpeedMeasurement
from ml_predictor import MLPredictor
from llm_analyzer import LLMAnalyzer
from supervisors import SupervisorSystem, SupervisorDecision
from metrics_exporter import MetricsExporter

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('network_monitor.log')
    ]
)
logger = logging.getLogger(__name__)


class NetworkMonitor:
    """Main autonomous network monitoring system."""
    
    def __init__(self):
        logger.info("Initializing Network Monitor System...")
        
        # Initialize components
        self.speed_monitor = SpeedMonitor()
        self.ml_predictor = MLPredictor(
            high_risk_threshold=config.high_risk_threshold,
            medium_risk_threshold=config.medium_risk_threshold
        )
        self.llm_analyzer = LLMAnalyzer(
            provider=config.llm_provider,
            model=config.llm_model,
            api_key=config.llm_api_key,
            base_url=config.llm_base_url
        )
        self.supervisor = SupervisorSystem(
            poor_performance_threshold=config.poor_performance_count,
            sustained_degradation_threshold=config.sustained_degradation_count
        )
        self.metrics = MetricsExporter(port=config.metrics_port)
        
        # History storage
        self.history: deque[SpeedMeasurement] = deque(maxlen=config.history_size)
        
        logger.info("All components initialized successfully")
    
    def run(self):
        """Run the autonomous monitoring loop forever."""
        logger.info("=" * 80)
        logger.info("STARTING AUTONOMOUS NETWORK MONITORING SYSTEM")
        logger.info("=" * 80)
        logger.info(f"Monitoring interval: {config.monitoring_interval} seconds")
        logger.info(f"History size: {config.history_size} measurements")
        logger.info(f"Metrics endpoint: http://0.0.0.0:{config.metrics_port}/metrics")
        logger.info("=" * 80)
        
        # Start metrics server
        try:
            self.metrics.start()
        except Exception as e:
            logger.error(f"Failed to start metrics server: {e}")
            logger.warning("Continuing without metrics server...")
        
        # Main monitoring loop
        iteration = 0
        while True:
            iteration += 1
            logger.info(f"\n{'='*80}")
            logger.info(f"MONITORING ITERATION #{iteration}")
            logger.info(f"{'='*80}")
            
            try:
                # Step 1: Measure network speed
                logger.info("Step 1: Measuring network speed...")
                measurement = self.speed_monitor.measure()
                
                if measurement is None:
                    logger.error("Speed measurement failed, skipping iteration")
                    time.sleep(config.monitoring_interval)
                    continue
                
                # Store in history
                self.history.append(measurement)
                self.metrics.update_measurement(measurement)
                
                logger.info(
                    f"✓ Measurement: Download={measurement.download_mbps} Mbps, "
                    f"Upload={measurement.upload_mbps} Mbps, Ping={measurement.ping_ms} ms"
                )
                
                # Step 2: Predict slowdowns
                logger.info("Step 2: Predicting network performance...")
                prediction = self.ml_predictor.predict(
                    list(self.history),
                    window_size=config.prediction_window
                )
                self.metrics.update_prediction(prediction)
                
                logger.info(
                    f"✓ Prediction: Next speed={prediction.predicted_download_mbps} Mbps, "
                    f"Risk={prediction.risk_level}, Trend={prediction.trend}"
                )
                
                # Step 3: LLM quality analysis
                logger.info("Step 3: Analyzing network quality with LLM...")
                quality_analysis = self.llm_analyzer.analyze(
                    download_mbps=measurement.download_mbps,
                    upload_mbps=measurement.upload_mbps,
                    ping_ms=measurement.ping_ms,
                    trend=prediction.trend,
                    predicted_speed=prediction.predicted_download_mbps,
                    risk_level=prediction.risk_level
                )
                self.metrics.update_quality(quality_analysis)
                
                logger.info(
                    f"✓ Quality Analysis: Quality={quality_analysis.quality}, "
                    f"Action={quality_analysis.recommended_action}, "
                    f"Reason='{quality_analysis.reason}'"
                )
                
                # Step 4: Supervisor decision making
                logger.info("Step 4: Making autonomous decision...")
                decision = self.supervisor.make_decision(
                    measurement=measurement,
                    prediction=prediction,
                    quality_analysis=quality_analysis,
                    history=list(self.history)
                )
                self.metrics.update_decision(decision)
                
                # Step 5: Execute action
                logger.info("Step 5: Executing autonomous action...")
                self.execute_action(decision, measurement, prediction, quality_analysis)
                
                # Summary
                logger.info(f"\n{'='*80}")
                logger.info("ITERATION SUMMARY")
                logger.info(f"{'='*80}")
                logger.info(f"Current Speed: {measurement.download_mbps} Mbps")
                logger.info(f"Predicted Speed: {prediction.predicted_download_mbps} Mbps")
                logger.info(f"Quality: {quality_analysis.quality}")
                logger.info(f"Decision: {decision.decision} (severity: {decision.severity}/5)")
                logger.info(f"Reason: {decision.reason}")
                logger.info(f"History Size: {len(self.history)}/{config.history_size}")
                logger.info(f"{'='*80}\n")
                
            except KeyboardInterrupt:
                logger.info("\nReceived shutdown signal, stopping monitor...")
                break
            except Exception as e:
                logger.error(f"Error in monitoring iteration: {e}", exc_info=True)
            
            # Wait for next iteration
            logger.info(f"Waiting {config.monitoring_interval} seconds until next check...")
            time.sleep(config.monitoring_interval)
        
        logger.info("Network Monitor stopped")
    
    def execute_action(
        self,
        decision: SupervisorDecision,
        measurement: SpeedMeasurement,
        prediction,
        quality_analysis
    ):
        """
        Execute autonomous action based on decision.
        
        Args:
            decision: Supervisor decision
            measurement: Current measurement
            prediction: ML prediction
            quality_analysis: LLM analysis
        """
        action = decision.decision
        
        if action == "monitor":
            logger.info("✓ Action: MONITOR - Continue normal operation")
            
        elif action == "optimize":
            logger.warning("⚠ Action: OPTIMIZE - Network needs optimization")
            logger.warning(f"   Reason: {decision.reason}")
            logger.warning(f"   Suggested actions:")
            logger.warning(f"   - Check for bandwidth-heavy applications")
            logger.warning(f"   - Verify router placement and settings")
            logger.warning(f"   - Consider restarting network equipment")
            
        elif action == "preemptive_optimize":
            logger.warning("⚠ Action: PREEMPTIVE OPTIMIZE - Predicted degradation")
            logger.warning(f"   Reason: {decision.reason}")
            logger.warning(f"   Predicted speed: {prediction.predicted_download_mbps} Mbps")
            logger.warning(f"   Recommended: Prepare for potential slowdown")
            
        elif action == "alert":
            logger.error("🚨 Action: ALERT - Significant performance issue")
            logger.error(f"   Reason: {decision.reason}")
            logger.error(f"   Current speed: {measurement.download_mbps} Mbps")
            logger.error(f"   Latency: {measurement.ping_ms} ms")
            logger.error(f"   IMMEDIATE ATTENTION NEEDED")
            
        elif action == "preemptive_alert":
            logger.error("🚨 Action: PREEMPTIVE ALERT - High failure risk detected")
            logger.error(f"   Reason: {decision.reason}")
            logger.error(f"   ML Risk Level: {prediction.risk_level}")
            logger.error(f"   Trend: {prediction.trend}")
            logger.error(f"   Prepare for potential service degradation")
            
        elif action == "critical_alert":
            logger.critical("🔥 Action: CRITICAL ALERT - SEVERE NETWORK DEGRADATION")
            logger.critical(f"   Reason: {decision.reason}")
            logger.critical(f"   Current speed: {measurement.download_mbps} Mbps")
            logger.critical(f"   Quality: {quality_analysis.quality}")
            logger.critical(f"   Supervisor: {decision.supervisor}")
            logger.critical(f"   === IMMEDIATE INTERVENTION REQUIRED ===")
        
        else:
            logger.warning(f"Unknown action: {action}")


def main():
    """Main entry point."""
    try:
        monitor = NetworkMonitor()
        monitor.run()
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
