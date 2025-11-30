"""
Telemetry logging for mission data collection.
"""

import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from loguru import logger


class TelemetryLogger:
    """
    Logs telemetry data from drones during missions.
    """

    def __init__(self, output_dir: str = "telemetry"):
        """
        Initialize telemetry logger.

        Args:
            output_dir: Directory to store telemetry logs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_data: List[Dict] = []

        logger.info(f"Telemetry logger initialized: {output_dir}")

    def log_telemetry(self, data: Dict):
        """
        Log telemetry data point.

        Args:
            data: Telemetry data dictionary
        """
        timestamp = datetime.now().isoformat()
        data['timestamp'] = timestamp
        self.log_data.append(data)

    def save(self, filename: str = None):
        """
        Save telemetry data to file.

        Args:
            filename: Output filename (optional)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"telemetry_{timestamp}.json"

        output_path = self.output_dir / filename

        with open(output_path, 'w') as f:
            json.dump(self.log_data, f, indent=2)

        logger.info(f"Telemetry saved to {output_path}")

    def clear(self):
        """Clear logged data."""
        self.log_data.clear()
