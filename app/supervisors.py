"""
Two-level supervisor system for autonomous decision making.
"""
import logging
from dataclasses import dataclass
from typing import Literal, List
from speed_monitor import SpeedMeasurement
from ml_predictor import Prediction
from llm_analyzer import QualityAnalysis

logger = logging.getLogger(__name__)

Decision = Literal["monitor", "optimize", "preemptive_optimize", "alert", "preemptive_alert", "critical_alert"]


@dataclass
class SupervisorDecision:
    """Final supervisor decision."""
    decision: Decision
    reason: str
    severity: int  # 1-5, where 5 is most critical
    supervisor: str  # "performance" or "global"


class PerformanceSupervisor:
    """First-level supervisor that decides operational response."""
    
    def __init__(self):
        logger.info("Performance Supervisor initialized")
    
    def decide(
        self,
        measurement: SpeedMeasurement,
        prediction: Prediction,
        quality_analysis: QualityAnalysis
    ) -> SupervisorDecision:
        """
        Make operational decision based on current state.
        
        Args:
            measurement: Current speed measurement
            prediction: ML prediction result
            quality_analysis: LLM quality analysis
            
        Returns:
            SupervisorDecision with action to take
        """
        logger.info("Performance Supervisor evaluating...")
        
        # Priority 1: Check if prediction indicates high risk
        if prediction.risk_level == "high" and prediction.trend == "degrading":
            return SupervisorDecision(
                decision="preemptive_optimize",
                reason=f"ML predicts high risk ({prediction.predicted_download_mbps:.2f} Mbps) with degrading trend",
                severity=4,
                supervisor="performance"
            )
        
        # Priority 2: Check current quality from LLM
        if quality_analysis.quality == "poor":
            if quality_analysis.recommended_action == "alert":
                return SupervisorDecision(
                    decision="alert",
                    reason=f"Poor quality detected: {quality_analysis.reason}",
                    severity=4,
                    supervisor="performance"
                )
            else:
                return SupervisorDecision(
                    decision="optimize",
                    reason=f"Poor quality needs optimization: {quality_analysis.reason}",
                    severity=3,
                    supervisor="performance"
                )
        
        # Priority 3: Check medium risk with bad trend
        if prediction.risk_level == "medium" and prediction.trend == "degrading":
            return SupervisorDecision(
                decision="preemptive_optimize",
                reason=f"Medium risk with degrading trend (predicted: {prediction.predicted_download_mbps:.2f} Mbps)",
                severity=3,
                supervisor="performance"
            )
        
        # Priority 4: Average quality
        if quality_analysis.quality == "average":
            if quality_analysis.recommended_action == "optimize":
                return SupervisorDecision(
                    decision="optimize",
                    reason=f"Average quality suggests optimization: {quality_analysis.reason}",
                    severity=2,
                    supervisor="performance"
                )
            else:
                return SupervisorDecision(
                    decision="monitor",
                    reason=f"Average quality, continue monitoring: {quality_analysis.reason}",
                    severity=1,
                    supervisor="performance"
                )
        
        # Default: All good
        return SupervisorDecision(
            decision="monitor",
            reason="Performance stable, all metrics within acceptable range",
            severity=1,
            supervisor="performance"
        )


class GlobalSupervisor:
    """Second-level supervisor with override authority."""
    
    def __init__(
        self,
        poor_performance_threshold: int = 3,
        sustained_degradation_threshold: int = 5
    ):
        self.poor_performance_threshold = poor_performance_threshold
        self.sustained_degradation_threshold = sustained_degradation_threshold
        self.poor_quality_count = 0
        self.degradation_count = 0
        self.high_risk_count = 0
        logger.info(
            f"Global Supervisor initialized "
            f"(poor_threshold={poor_performance_threshold}, "
            f"degradation_threshold={sustained_degradation_threshold})"
        )
    
    def override(
        self,
        performance_decision: SupervisorDecision,
        measurement: SpeedMeasurement,
        prediction: Prediction,
        quality_analysis: QualityAnalysis,
        history: List[SpeedMeasurement]
    ) -> SupervisorDecision:
        """
        Evaluate if override is needed based on patterns.
        
        Args:
            performance_decision: Decision from performance supervisor
            measurement: Current measurement
            prediction: ML prediction
            quality_analysis: LLM analysis
            history: Historical measurements
            
        Returns:
            Final decision (original or overridden)
        """
        logger.info("Global Supervisor evaluating for override...")
        
        # Track patterns
        self._update_counters(quality_analysis, prediction)
        
        # Check for critical patterns
        
        # Pattern 1: Repeated poor performance
        if self.poor_quality_count >= self.poor_performance_threshold:
            logger.warning(
                f"OVERRIDE: Repeated poor performance detected "
                f"({self.poor_quality_count} consecutive poor quality)"
            )
            return SupervisorDecision(
                decision="critical_alert",
                reason=f"Critical: {self.poor_quality_count} consecutive poor quality measurements",
                severity=5,
                supervisor="global"
            )
        
        # Pattern 2: Sustained degradation
        if self.degradation_count >= self.sustained_degradation_threshold:
            logger.warning(
                f"OVERRIDE: Sustained degradation detected "
                f"({self.degradation_count} consecutive degrading measurements)"
            )
            return SupervisorDecision(
                decision="critical_alert",
                reason=f"Critical: Sustained degradation over {self.degradation_count} measurements",
                severity=5,
                supervisor="global"
            )
        
        # Pattern 3: Repeated high risk predictions
        if self.high_risk_count >= self.poor_performance_threshold:
            logger.warning(
                f"OVERRIDE: Repeated high risk predictions "
                f"({self.high_risk_count} consecutive high risk)"
            )
            return SupervisorDecision(
                decision="preemptive_alert",
                reason=f"Preemptive: {self.high_risk_count} consecutive high risk predictions",
                severity=4,
                supervisor="global"
            )
        
        # Pattern 4: Extremely low speed (emergency)
        if measurement.download_mbps < 1.0:
            logger.warning(f"OVERRIDE: Critical speed detected ({measurement.download_mbps} Mbps)")
            return SupervisorDecision(
                decision="critical_alert",
                reason=f"Emergency: Download speed critically low ({measurement.download_mbps} Mbps)",
                severity=5,
                supervisor="global"
            )
        
        # Pattern 5: Extremely high latency
        if measurement.ping_ms > 500:
            logger.warning(f"OVERRIDE: Critical latency detected ({measurement.ping_ms} ms)")
            return SupervisorDecision(
                decision="alert",
                reason=f"Critical latency: {measurement.ping_ms} ms",
                severity=4,
                supervisor="global"
            )
        
        # No override needed
        logger.info("No override needed, accepting performance supervisor decision")
        return performance_decision
    
    def _update_counters(self, quality_analysis: QualityAnalysis, prediction: Prediction):
        """Update internal counters for pattern detection."""
        # Track poor quality
        if quality_analysis.quality == "poor":
            self.poor_quality_count += 1
        else:
            self.poor_quality_count = 0
        
        # Track degradation
        if prediction.trend == "degrading":
            self.degradation_count += 1
        else:
            self.degradation_count = 0
        
        # Track high risk
        if prediction.risk_level == "high":
            self.high_risk_count += 1
        else:
            self.high_risk_count = 0
        
        logger.debug(
            f"Counters: poor={self.poor_quality_count}, "
            f"degradation={self.degradation_count}, "
            f"high_risk={self.high_risk_count}"
        )


class SupervisorSystem:
    """Orchestrates both supervisor levels."""
    
    def __init__(
        self,
        poor_performance_threshold: int = 3,
        sustained_degradation_threshold: int = 5
    ):
        self.performance_supervisor = PerformanceSupervisor()
        self.global_supervisor = GlobalSupervisor(
            poor_performance_threshold,
            sustained_degradation_threshold
        )
        logger.info("Supervisor System initialized")
    
    def make_decision(
        self,
        measurement: SpeedMeasurement,
        prediction: Prediction,
        quality_analysis: QualityAnalysis,
        history: List[SpeedMeasurement]
    ) -> SupervisorDecision:
        """
        Make final autonomous decision.
        
        Args:
            measurement: Current measurement
            prediction: ML prediction
            quality_analysis: LLM analysis
            history: Historical measurements
            
        Returns:
            Final decision
        """
        logger.info("=" * 60)
        logger.info("SUPERVISOR SYSTEM DECISION MAKING")
        logger.info("=" * 60)
        
        # Level 1: Performance Supervisor
        perf_decision = self.performance_supervisor.decide(
            measurement, prediction, quality_analysis
        )
        logger.info(f"Performance decision: {perf_decision.decision} - {perf_decision.reason}")
        
        # Level 2: Global Supervisor (with override capability)
        final_decision = self.global_supervisor.override(
            perf_decision, measurement, prediction, quality_analysis, history
        )
        logger.info(f"Final decision: {final_decision.decision} - {final_decision.reason}")
        logger.info("=" * 60)
        
        return final_decision
