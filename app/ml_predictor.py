"""
ML-based prediction module for network slowdowns.
Uses simple linear regression to predict future speeds.
"""
import logging
import numpy as np
from dataclasses import dataclass
from typing import List, Literal
from sklearn.linear_model import LinearRegression
from speed_monitor import SpeedMeasurement

logger = logging.getLogger(__name__)

RiskLevel = Literal["low", "medium", "high"]


@dataclass
class Prediction:
    """Prediction result."""
    predicted_download_mbps: float
    risk_level: RiskLevel
    confidence: float  # 0-1
    trend: str  # "improving", "stable", "degrading"


class MLPredictor:
    """Predicts network slowdowns using ML."""
    
    def __init__(self, high_risk_threshold: float = 10, medium_risk_threshold: float = 30):
        self.high_risk_threshold = high_risk_threshold
        self.medium_risk_threshold = medium_risk_threshold
        self.model = LinearRegression()
        logger.info(f"ML Predictor initialized (thresholds: high<{high_risk_threshold}, medium<{medium_risk_threshold})")
    
    def predict(self, history: List[SpeedMeasurement], window_size: int = 10) -> Prediction:
        """
        Predict next download speed and classify risk.
        
        Args:
            history: List of past measurements
            window_size: Number of recent measurements to use
            
        Returns:
            Prediction with speed, risk level, and trend
        """
        if len(history) < 2:
            logger.warning("Insufficient history for prediction, returning neutral prediction")
            return Prediction(
                predicted_download_mbps=0.0,
                risk_level="medium",
                confidence=0.0,
                trend="unknown"
            )
        
        # Use last N measurements
        recent = history[-window_size:]
        
        # Extract download speeds
        speeds = np.array([m.download_mbps for m in recent])
        
        # Prepare data for regression
        X = np.arange(len(speeds)).reshape(-1, 1)
        y = speeds
        
        # Fit model
        self.model.fit(X, y)
        
        # Predict next value
        next_X = np.array([[len(speeds)]])
        predicted_speed = self.model.predict(next_X)[0]
        
        # Ensure non-negative
        predicted_speed = max(0, predicted_speed)
        
        # Calculate trend
        trend = self._calculate_trend(speeds)
        
        # Classify risk
        risk_level = self._classify_risk(predicted_speed)
        
        # Calculate confidence based on variance
        confidence = self._calculate_confidence(speeds)
        
        logger.info(
            f"Prediction: {predicted_speed:.2f} Mbps (risk: {risk_level}, "
            f"trend: {trend}, confidence: {confidence:.2f})"
        )
        
        return Prediction(
            predicted_download_mbps=round(predicted_speed, 2),
            risk_level=risk_level,
            confidence=round(confidence, 2),
            trend=trend
        )
    
    def _classify_risk(self, predicted_speed: float) -> RiskLevel:
        """Classify risk level based on predicted speed."""
        if predicted_speed < self.high_risk_threshold:
            return "high"
        elif predicted_speed < self.medium_risk_threshold:
            return "medium"
        else:
            return "low"
    
    def _calculate_trend(self, speeds: np.ndarray) -> str:
        """Calculate trend direction."""
        if len(speeds) < 2:
            return "stable"
        
        # Compare recent average to older average
        mid = len(speeds) // 2
        old_avg = np.mean(speeds[:mid])
        recent_avg = np.mean(speeds[mid:])
        
        diff_pct = ((recent_avg - old_avg) / old_avg) * 100 if old_avg > 0 else 0
        
        if diff_pct > 10:
            return "improving"
        elif diff_pct < -10:
            return "degrading"
        else:
            return "stable"
    
    def _calculate_confidence(self, speeds: np.ndarray) -> float:
        """Calculate prediction confidence based on variance."""
        if len(speeds) < 2:
            return 0.0
        
        # Lower variance = higher confidence
        variance = np.var(speeds)
        mean_speed = np.mean(speeds)
        
        if mean_speed == 0:
            return 0.0
        
        # Coefficient of variation
        cv = np.sqrt(variance) / mean_speed
        
        # Convert to confidence (inverse relationship)
        # CV of 0 = confidence 1.0, CV of 1 = confidence ~0.2
        confidence = 1.0 / (1.0 + cv)
        
        return min(1.0, max(0.0, confidence))
