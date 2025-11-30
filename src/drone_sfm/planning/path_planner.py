"""
Path planning for drone navigation.

Generates optimal trajectories for drones to follow.
"""

import numpy as np
from typing import List
from scipy.spatial.distance import cdist
from loguru import logger


class PathPlanner:
    """
    Plans optimal paths for drone navigation.

    Uses TSP-based optimization to minimize travel distance.
    """

    def __init__(self):
        """Initialize path planner."""
        logger.info("Path planner initialized")

    def optimize_path(self, waypoints: List[np.ndarray]) -> List[np.ndarray]:
        """
        Optimize waypoint order using nearest neighbor TSP approximation.

        Args:
            waypoints: List of waypoint coordinates

        Returns:
            Optimized list of waypoints
        """
        if len(waypoints) <= 2:
            return waypoints

        # Convert to numpy array
        points = np.array(waypoints)

        # Use nearest neighbor algorithm for TSP
        optimized_indices = self._nearest_neighbor_tsp(points)
        optimized_waypoints = [waypoints[i] for i in optimized_indices]

        total_distance_before = self._calculate_path_length(waypoints)
        total_distance_after = self._calculate_path_length(optimized_waypoints)

        logger.info(
            f"Path optimized: {total_distance_before:.2f}m -> "
            f"{total_distance_after:.2f}m ({(1 - total_distance_after/total_distance_before)*100:.1f}% reduction)"
        )

        return optimized_waypoints

    def _nearest_neighbor_tsp(self, points: np.ndarray) -> List[int]:
        """
        Solve TSP using nearest neighbor algorithm.

        Args:
            points: Array of waypoint coordinates

        Returns:
            List of indices representing optimal order
        """
        n = len(points)
        unvisited = set(range(n))
        current = 0
        path = [current]
        unvisited.remove(current)

        while unvisited:
            # Find nearest unvisited point
            distances = [
                np.linalg.norm(points[current] - points[i])
                for i in unvisited
            ]
            nearest_idx = list(unvisited)[np.argmin(distances)]

            path.append(nearest_idx)
            unvisited.remove(nearest_idx)
            current = nearest_idx

        return path

    def _calculate_path_length(self, waypoints: List[np.ndarray]) -> float:
        """
        Calculate total path length.

        Args:
            waypoints: List of waypoint coordinates

        Returns:
            Total path length in meters
        """
        total_distance = 0.0
        for i in range(len(waypoints) - 1):
            total_distance += np.linalg.norm(waypoints[i+1] - waypoints[i])
        return total_distance

    def generate_smooth_trajectory(
        self,
        waypoints: List[np.ndarray],
        num_points: int = 100
    ) -> np.ndarray:
        """
        Generate smooth trajectory through waypoints using spline interpolation.

        Args:
            waypoints: List of waypoint coordinates
            num_points: Number of points in smooth trajectory

        Returns:
            Array of smooth trajectory points
        """
        from scipy.interpolate import CubicSpline

        waypoints_array = np.array(waypoints)
        t = np.arange(len(waypoints))
        t_smooth = np.linspace(0, len(waypoints) - 1, num_points)

        # Interpolate each dimension separately
        smooth_trajectory = np.zeros((num_points, 3))
        for dim in range(3):
            cs = CubicSpline(t, waypoints_array[:, dim])
            smooth_trajectory[:, dim] = cs(t_smooth)

        return smooth_trajectory

    def check_collision(
        self,
        position: np.ndarray,
        obstacle_positions: List[np.ndarray],
        safety_radius: float = 2.0
    ) -> bool:
        """
        Check if position collides with obstacles.

        Args:
            position: Position to check
            obstacle_positions: List of obstacle positions
            safety_radius: Minimum safe distance

        Returns:
            True if collision detected
        """
        for obstacle in obstacle_positions:
            distance = np.linalg.norm(position - obstacle)
            if distance < safety_radius:
                return True
        return False
