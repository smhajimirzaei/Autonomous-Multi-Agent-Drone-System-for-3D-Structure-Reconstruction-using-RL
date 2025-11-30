"""
Collision avoidance for multi-drone coordination.

Implements potential field method for real-time collision avoidance.
"""

import numpy as np
from typing import List
from loguru import logger


class CollisionAvoidance:
    """
    Collision avoidance system using potential field method.
    """

    def __init__(self, safety_radius: float = 2.0):
        """
        Initialize collision avoidance system.

        Args:
            safety_radius: Minimum safe distance between drones (meters)
        """
        self.safety_radius = safety_radius
        self.repulsion_gain = 5.0
        logger.info(f"Collision avoidance initialized with safety radius {safety_radius}m")

    def adjust_waypoint(
        self,
        target_waypoint: np.ndarray,
        current_position: np.ndarray,
        other_positions: List[np.ndarray]
    ) -> np.ndarray:
        """
        Adjust waypoint to avoid collisions with other drones.

        Args:
            target_waypoint: Desired waypoint
            current_position: Current drone position
            other_positions: Positions of other drones

        Returns:
            Adjusted waypoint that avoids collisions
        """
        if not other_positions:
            return target_waypoint

        # Calculate repulsive forces from other drones
        repulsive_force = np.zeros(3)

        for other_pos in other_positions:
            distance = np.linalg.norm(target_waypoint - other_pos)

            if distance < self.safety_radius * 2:
                # Calculate repulsive force (inverse square law)
                direction = target_waypoint - other_pos
                if np.linalg.norm(direction) > 0:
                    direction = direction / np.linalg.norm(direction)

                force_magnitude = self.repulsion_gain * (
                    1.0 / (distance + 0.1) - 1.0 / (self.safety_radius * 2)
                )
                repulsive_force += direction * max(force_magnitude, 0)

        # Adjust waypoint
        adjusted_waypoint = target_waypoint + repulsive_force

        # Ensure adjusted waypoint maintains minimum altitude
        adjusted_waypoint[2] = max(adjusted_waypoint[2], 2.0)

        return adjusted_waypoint

    def check_collision_risk(
        self,
        position: np.ndarray,
        other_positions: List[np.ndarray]
    ) -> bool:
        """
        Check if position has collision risk with other drones.

        Args:
            position: Position to check
            other_positions: Positions of other drones

        Returns:
            True if collision risk detected
        """
        for other_pos in other_positions:
            distance = np.linalg.norm(position - other_pos)
            if distance < self.safety_radius:
                return True

        return False

    def find_safe_altitude(
        self,
        target_position: np.ndarray,
        other_positions: List[np.ndarray],
        min_altitude: float = 2.0,
        max_altitude: float = 30.0
    ) -> float:
        """
        Find safe altitude that avoids other drones.

        Args:
            target_position: Target horizontal position (x, y)
            other_positions: Positions of other drones
            min_altitude: Minimum allowed altitude
            max_altitude: Maximum allowed altitude

        Returns:
            Safe altitude
        """
        # Check altitudes from min to max
        for altitude in np.arange(min_altitude, max_altitude, 1.0):
            test_position = np.array([target_position[0], target_position[1], altitude])

            if not self.check_collision_risk(test_position, other_positions):
                return altitude

        # If no safe altitude found, return max altitude
        logger.warning("No safe altitude found, using maximum altitude")
        return max_altitude
