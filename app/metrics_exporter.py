"""
Prometheus metrics exporter for network monitoring.
Exposes metrics via HTTP endpoint.
"""
import logging
from typing import Optional
from prometheus_client import Gauge, Counter, Histogram, Info, generate_latest, REGISTRY
from prometheus_client import start_http_server
from speed_monitor import SpeedMeasurement
from ml_predictor import Prediction
from llm_analyzer import QualityAnalysis
from supervisors import SupervisorDecision

logger = logging.getLogger(__name__)


class MetricsExporter:
    """Exports metrics for Prometheus scraping."""
    
    def __init__(self, port: int = 8000):
        self.port = port
        
        # Network performance metrics
        self.download_speed = Gauge(
            'network_download_speed_mbps',
            'Current download speed in Mbps'
        )
        self.upload_speed = Gauge(
            'network_upload_speed_mbps',
            'Current upload speed in Mbps'
        )
        self.ping_latency = Gauge(
            'network_ping_latency_ms',
            'Current ping latency in milliseconds'
        )
        
        # Prediction metrics
        self.predicted_speed = Gauge(
            'network_predicted_download_mbps',
            'Predicted download speed in Mbps'
        )
        self.prediction_confidence = Gauge(
            'network_prediction_confidence',
            'Confidence of the prediction (0-1)'
        )
        self.risk_level = Gauge(
            'network_risk_level',
            'Risk level (0=low, 1=medium, 2=high)'
        )
        
        # Quality metrics
        self.quality_score = Gauge(
            'network_quality_score',
            'Quality score (0=poor, 1=average, 2=good)'
        )
        self.quality_confidence = Gauge(
            'network_quality_confidence',
            'LLM analysis confidence (0-1)'
        )
        
        # Decision metrics
        self.decision_severity = Gauge(
            'network_decision_severity',
            'Current decision severity (1-5)'
        )
        
        # Trend indicator
        self.trend_indicator = Gauge(
            'network_trend_indicator',
            'Trend direction (-1=degrading, 0=stable, 1=improving)'
        )
        
        # Counters
        self.measurements_total = Counter(
            'network_measurements_total',
            'Total number of speed measurements'
        )
        self.alerts_total = Counter(
            'network_alerts_total',
            'Total number of alerts raised',
            ['type']  # monitor, optimize, alert, critical_alert
        )
        
        # Info metrics
        self.system_info = Info(
            'network_monitor_system',
            'System information'
        )
        self.system_info.info({
            'version': '1.0.0',
            'description': 'Autonomous AI Home Network Monitor'
        })
        
        # Histogram for speed distribution
        self.speed_histogram = Histogram(
            'network_download_speed_distribution_mbps',
            'Distribution of download speeds',
            buckets=[1, 5, 10, 20, 30, 50, 100, 200, 500, 1000]
        )
        
        logger.info(f"Metrics Exporter initialized on port {port}")
    
    def start(self):
        """Start HTTP server for metrics."""
        try:
            start_http_server(self.port)
            logger.info(f"Metrics server started on http://0.0.0.0:{self.port}/metrics")
        except OSError as e:
            logger.error(f"Failed to start metrics server: {e}")
            raise
    
    def update_measurement(self, measurement: SpeedMeasurement):
        """Update metrics from speed measurement."""
        self.download_speed.set(measurement.download_mbps)
        self.upload_speed.set(measurement.upload_mbps)
        self.ping_latency.set(measurement.ping_ms)
        self.measurements_total.inc()
        self.speed_histogram.observe(measurement.download_mbps)
        
        logger.debug(f"Updated measurement metrics: {measurement.download_mbps} Mbps")
    
    def update_prediction(self, prediction: Prediction):
        """Update metrics from ML prediction."""
        self.predicted_speed.set(prediction.predicted_download_mbps)
        self.prediction_confidence.set(prediction.confidence)
        
        # Convert risk level to numeric
        risk_map = {"low": 0, "medium": 1, "high": 2}
        self.risk_level.set(risk_map.get(prediction.risk_level, 1))
        
        # Convert trend to numeric
        trend_map = {"degrading": -1, "stable": 0, "improving": 1}
        self.trend_indicator.set(trend_map.get(prediction.trend, 0))
        
        logger.debug(f"Updated prediction metrics: risk={prediction.risk_level}")
    
    def update_quality(self, quality_analysis: QualityAnalysis):
        """Update metrics from LLM quality analysis."""
        # Convert quality to numeric
        quality_map = {"poor": 0, "average": 1, "good": 2}
        self.quality_score.set(quality_map.get(quality_analysis.quality, 1))
        self.quality_confidence.set(quality_analysis.confidence)
        
        logger.debug(f"Updated quality metrics: quality={quality_analysis.quality}")
    
    def update_decision(self, decision: SupervisorDecision):
        """Update metrics from supervisor decision."""
        self.decision_severity.set(decision.severity)
        
        # Increment alert counter
        self.alerts_total.labels(type=decision.decision).inc()
        
        logger.debug(f"Updated decision metrics: {decision.decision} (severity={decision.severity})")
    
    def get_metrics(self) -> bytes:
        """Get current metrics in Prometheus format."""
        return generate_latest(REGISTRY)
