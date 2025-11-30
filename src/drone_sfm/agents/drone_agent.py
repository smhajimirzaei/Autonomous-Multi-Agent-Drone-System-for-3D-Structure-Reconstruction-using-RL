"""
Individual drone agent controller.

This module handles the control of a single drone, including navigation,
image capture, and communication with other agents.
"""

import time
import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from loguru import logger

from drone_sfm.agents.state import AgentState
from drone_sfm.communication.message_broker import MessageBroker
from drone_sfm.planning.collision_avoidance import CollisionAvoidance


@dataclass
class DroneConfig:
    """Configuration for a drone agent."""

    drone_id: int
    max_speed: float = 5.0  # m/s
    max_altitude: float = 30.0  # meters
    min_altitude: float = 2.0  # meters
    safety_radius: float = 2.0  # meters
    camera_fov: float = 84.0  # degrees
    camera_resolution: Tuple[int, int] = (4000, 3000)
    battery_capacity: float = 100.0  # percentage


class DroneAgent:
    """
    Individual drone agent for autonomous navigation and image capture.

    Attributes:
        config: Drone configuration
        state: Current agent state
        waypoints: List of waypoints to visit
        message_broker: Communication with other agents
    """

    def __init__(
        self,
        config: DroneConfig,
        message_broker: Optional[MessageBroker] = None,
        simulation_mode: bool = True
    ):
        """
        Initialize drone agent.

        Args:
            config: Drone configuration
            message_broker: Message broker for inter-agent communication
            simulation_mode: If True, runs in simulation without real drone
        """
        self.config = config
        self.state = AgentState(drone_id=config.drone_id)
        self.message_broker = message_broker
        self.simulation_mode = simulation_mode

        self.waypoints: List[np.ndarray] = []
        self.current_waypoint_idx = 0
        self.images_captured = []

        self.collision_avoidance = CollisionAvoidance(
            safety_radius=config.safety_radius
        )

        # Drone connection (placeholder for real drone SDK)
        self.vehicle = None

        logger.info(f"Drone {config.drone_id} initialized in {'simulation' if simulation_mode else 'real'} mode")

    def connect(self) -> bool:
        """
        Connect to the drone.

        Returns:
            True if connection successful
        """
        if self.simulation_mode:
            logger.info(f"Drone {self.config.drone_id}: Simulated connection established")
            self.state.connected = True
            return True

        try:
            # Placeholder for real drone connection
            # Example: self.vehicle = connect('udp:127.0.0.1:14550', wait_ready=True)
            logger.info(f"Drone {self.config.drone_id}: Connected to vehicle")
            self.state.connected = True
            return True
        except Exception as e:
            logger.error(f"Drone {self.config.drone_id}: Connection failed - {e}")
            return False

    def set_waypoints(self, waypoints: List[np.ndarray]):
        """
        Set waypoints for the drone to follow.

        Args:
            waypoints: List of 3D waypoint coordinates [x, y, z]
        """
        self.waypoints = waypoints
        self.current_waypoint_idx = 0
        logger.info(f"Drone {self.config.drone_id}: Loaded {len(waypoints)} waypoints")

    def takeoff(self, altitude: float = 5.0) -> bool:
        """
        Takeoff to specified altitude.

        Args:
            altitude: Target altitude in meters

        Returns:
            True if takeoff successful
        """
        if not self.state.connected:
            logger.error(f"Drone {self.config.drone_id}: Cannot takeoff - not connected")
            return False

        logger.info(f"Drone {self.config.drone_id}: Taking off to {altitude}m")

        if self.simulation_mode:
            time.sleep(2)  # Simulate takeoff time
            self.state.position = np.array([0.0, 0.0, altitude])
            self.state.airborne = True
            logger.info(f"Drone {self.config.drone_id}: Takeoff complete")
            return True

        # Placeholder for real drone takeoff
        # Example: self.vehicle.simple_takeoff(altitude)
        return True

    def goto_waypoint(self, waypoint: np.ndarray) -> bool:
        """
        Navigate to a specific waypoint.

        Args:
            waypoint: Target position [x, y, z]

        Returns:
            True if waypoint reached
        """
        logger.info(f"Drone {self.config.drone_id}: Going to waypoint {waypoint}")

        # Check for potential collisions with other drones
        if self.message_broker:
            other_positions = self._get_other_drone_positions()
            safe_waypoint = self.collision_avoidance.adjust_waypoint(
                waypoint, self.state.position, other_positions
            )
            if not np.allclose(waypoint, safe_waypoint):
                logger.warning(f"Drone {self.config.drone_id}: Waypoint adjusted for collision avoidance")
                waypoint = safe_waypoint

        if self.simulation_mode:
            # Simulate movement
            distance = np.linalg.norm(waypoint - self.state.position)
            travel_time = distance / self.config.max_speed
            time.sleep(min(travel_time, 0.5))  # Cap simulation time
            self.state.position = waypoint.copy()
            return True

        # Placeholder for real drone navigation
        # Example: self.vehicle.simple_goto(waypoint)
        return True

    def capture_image(self) -> Optional[Dict]:
        """
        Capture an image at current position.

        Returns:
            Image metadata dictionary
        """
        logger.info(f"Drone {self.config.drone_id}: Capturing image at {self.state.position}")

        image_data = {
            'drone_id': self.config.drone_id,
            'position': self.state.position.copy(),
            'orientation': self.state.orientation.copy(),
            'timestamp': time.time(),
            'image_id': len(self.images_captured)
        }

        if self.simulation_mode:
            # Simulate image capture
            image_data['filename'] = f"drone_{self.config.drone_id}_img_{len(self.images_captured):04d}.jpg"
        else:
            # Placeholder for real image capture
            pass

        self.images_captured.append(image_data)
        return image_data

    def execute_mission(self) -> bool:
        """
        Execute the mission by following all waypoints.

        Returns:
            True if mission completed successfully
        """
        if not self.waypoints:
            logger.error(f"Drone {self.config.drone_id}: No waypoints loaded")
            return False

        logger.info(f"Drone {self.config.drone_id}: Starting mission with {len(self.waypoints)} waypoints")

        for idx, waypoint in enumerate(self.waypoints):
            logger.info(f"Drone {self.config.drone_id}: Waypoint {idx + 1}/{len(self.waypoints)}")

            # Navigate to waypoint
            if not self.goto_waypoint(waypoint):
                logger.error(f"Drone {self.config.drone_id}: Failed to reach waypoint {idx}")
                return False

            # Capture image
            self.capture_image()

            # Share state with other drones
            if self.message_broker:
                self._broadcast_state()

            # Check battery
            if self.state.battery < 20.0:
                logger.warning(f"Drone {self.config.drone_id}: Low battery, returning to home")
                return self.return_to_home()

        logger.info(f"Drone {self.config.drone_id}: Mission completed")
        return True

    def return_to_home(self) -> bool:
        """
        Return to home position and land.

        Returns:
            True if successful
        """
        logger.info(f"Drone {self.config.drone_id}: Returning to home")
        home_position = np.array([0.0, 0.0, self.state.position[2]])
        self.goto_waypoint(home_position)
        return self.land()

    def land(self) -> bool:
        """
        Land the drone.

        Returns:
            True if landing successful
        """
        logger.info(f"Drone {self.config.drone_id}: Landing")

        if self.simulation_mode:
            time.sleep(2)  # Simulate landing time
            self.state.position[2] = 0.0
            self.state.airborne = False
            logger.info(f"Drone {self.config.drone_id}: Landed")
            return True

        # Placeholder for real drone landing
        # Example: self.vehicle.mode = VehicleMode("LAND")
        return True

    def _get_other_drone_positions(self) -> List[np.ndarray]:
        """Get positions of other drones from message broker."""
        if not self.message_broker:
            return []

        other_states = self.message_broker.get_all_states()
        return [
            state.position for state in other_states.values()
            if state.drone_id != self.config.drone_id
        ]

    def _broadcast_state(self):
        """Broadcast current state to other drones."""
        if self.message_broker:
            self.message_broker.publish_state(self.state)

    def get_telemetry(self) -> Dict:
        """
        Get current telemetry data.

        Returns:
            Dictionary with telemetry information
        """
        return {
            'drone_id': self.config.drone_id,
            'position': self.state.position.tolist(),
            'orientation': self.state.orientation.tolist(),
            'battery': self.state.battery,
            'airborne': self.state.airborne,
            'images_captured': len(self.images_captured),
            'current_waypoint': self.current_waypoint_idx
        }
