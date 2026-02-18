"""
WiFi speed monitoring module.
Measures download speed, upload speed, and ping latency.
"""
import logging
import speedtest
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Optional

logger = logging.getLogger(__name__)


@dataclass
class SpeedMeasurement:
    """Single speed measurement result."""
    timestamp: str
    download_mbps: float
    upload_mbps: float
    ping_ms: float
    server_name: Optional[str] = None
    server_location: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class SpeedMonitor:
    """Monitors internet connection speed."""
    
    def __init__(self):
        self.st = None
        logger.info("Speed monitor initialized")
    
    def measure(self) -> Optional[SpeedMeasurement]:
        """
        Perform a speed test and return measurements.
        
        Returns:
            SpeedMeasurement if successful, None if failed
        """
        try:
            logger.info("Starting speed test...")
            
            # Initialize speedtest client
            self.st = speedtest.Speedtest(secure=True)
            
            # Get best server
            logger.info("Finding best server...")
            self.st.get_best_server()
            
            # Perform download test
            logger.info("Testing download speed...")
            download_speed = self.st.download()
            download_mbps = download_speed / 1_000_000  # Convert to Mbps
            
            # Perform upload test
            logger.info("Testing upload speed...")
            upload_speed = self.st.upload()
            upload_mbps = upload_speed / 1_000_000  # Convert to Mbps
            
            # Get ping
            ping_ms = self.st.results.ping
            
            # Server info
            server = self.st.results.server
            server_name = server.get("sponsor", "Unknown") if server else None
            server_location = f"{server.get('name', '')}, {server.get('country', '')}" if server else None
            
            measurement = SpeedMeasurement(
                timestamp=datetime.utcnow().isoformat(),
                download_mbps=round(download_mbps, 2),
                upload_mbps=round(upload_mbps, 2),
                ping_ms=round(ping_ms, 2),
                server_name=server_name,
                server_location=server_location
            )
            
            logger.info(
                f"Speed test completed: Download: {measurement.download_mbps} Mbps, "
                f"Upload: {measurement.upload_mbps} Mbps, Ping: {measurement.ping_ms} ms"
            )
            
            return measurement
            
        except speedtest.ConfigRetrievalError as e:
            logger.error(f"Failed to retrieve speedtest configuration: {e}")
            return None
        except speedtest.SpeedtestException as e:
            logger.error(f"Speedtest error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during speed test: {e}", exc_info=True)
            return None
