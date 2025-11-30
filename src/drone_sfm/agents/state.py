"""
State management for drone agents and missions.
"""

import numpy as np
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class MissionStatus(Enum):
    """Mission status enumeration."""

    IDLE = "idle"
    PLANNING = "planning"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    ABORTED = "aborted"


@dataclass
class AgentState:
    """
    State of a single drone agent.

    Attributes:
        drone_id: Unique identifier for the drone
        position: Current 3D position [x, y, z] in meters
        orientation: Euler angles [roll, pitch, yaw] in radians
        velocity: Current velocity [vx, vy, vz] in m/s
        battery: Battery level (0-100%)
        connected: Whether drone is connected
        airborne: Whether drone is in the air
    """

    drone_id: int
    position: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0]))
    orientation: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0]))
    velocity: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0]))
    battery: float = 100.0
    connected: bool = False
    airborne: bool = False
    timestamp: Optional[float] = None

    def __post_init__(self):
        """Ensure numpy arrays are properly initialized."""
        if not isinstance(self.position, np.ndarray):
            self.position = np.array(self.position, dtype=np.float64)
        if not isinstance(self.orientation, np.ndarray):
            self.orientation = np.array(self.orientation, dtype=np.float64)
        if not isinstance(self.velocity, np.ndarray):
            self.velocity = np.array(self.velocity, dtype=np.float64)


@dataclass
class MissionState:
    """
    Overall mission state tracking.

    Attributes:
        mission_id: Unique mission identifier
        status: Current mission status
        num_drones: Number of drones in the mission
        structure_name: Name of the structure being scanned
        total_waypoints: Total number of waypoints across all drones
        completed_waypoints: Number of completed waypoints
        images_captured: Total images captured
        start_time: Mission start timestamp
        end_time: Mission end timestamp
    """

    mission_id: str
    status: MissionStatus = MissionStatus.IDLE
    num_drones: int = 1
    structure_name: str = "unknown"
    total_waypoints: int = 0
    completed_waypoints: int = 0
    images_captured: int = 0
    start_time: Optional[float] = None
    end_time: Optional[float] = None

    @property
    def progress(self) -> float:
        """Calculate mission progress percentage."""
        if self.total_waypoints == 0:
            return 0.0
        return (self.completed_waypoints / self.total_waypoints) * 100.0

    @property
    def duration(self) -> Optional[float]:
        """Calculate mission duration in seconds."""
        if self.start_time is None:
            return None
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time


import time  # Import moved here to avoid issues with forward reference
