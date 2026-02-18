"""
Configuration management for the WiFi monitoring system.
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """System configuration."""
    
    # Monitoring settings
    monitoring_interval: int = int(os.getenv("MONITORING_INTERVAL", "300"))  # seconds
    history_size: int = int(os.getenv("HISTORY_SIZE", "100"))  # number of measurements
    
    # Speed thresholds (Mbps)
    high_risk_threshold: float = float(os.getenv("HIGH_RISK_THRESHOLD", "10"))
    medium_risk_threshold: float = float(os.getenv("MEDIUM_RISK_THRESHOLD", "30"))
    
    # Ping thresholds (ms)
    good_ping_threshold: float = float(os.getenv("GOOD_PING_THRESHOLD", "50"))
    poor_ping_threshold: float = float(os.getenv("POOR_PING_THRESHOLD", "200"))
    
    # Prediction settings
    prediction_window: int = int(os.getenv("PREDICTION_WINDOW", "10"))  # measurements
    
    # LLM settings
    llm_provider: str = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, groq, ollama
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4")
    llm_api_key: Optional[str] = os.getenv("LLM_API_KEY")
    llm_base_url: Optional[str] = os.getenv("LLM_BASE_URL")  # for ollama or custom endpoints
    
    # Supervisor settings
    poor_performance_count: int = int(os.getenv("POOR_PERFORMANCE_COUNT", "3"))
    sustained_degradation_count: int = int(os.getenv("SUSTAINED_DEGRADATION_COUNT", "5"))
    
    # Metrics settings
    metrics_port: int = int(os.getenv("METRICS_PORT", "8000"))
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        return cls()


# Global config instance
config = Config.from_env()
