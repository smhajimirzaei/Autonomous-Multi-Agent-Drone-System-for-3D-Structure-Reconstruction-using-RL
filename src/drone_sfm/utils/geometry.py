"""
Geometry utilities for 3D computations.
"""

import numpy as np
from typing import Tuple


class GeometryUtils:
    """Utility functions for geometric calculations."""

    @staticmethod
    def euler_to_rotation_matrix(roll: float, pitch: float, yaw: float) -> np.ndarray:
        """
        Convert Euler angles to rotation matrix.

        Args:
            roll: Roll angle in radians
            pitch: Pitch angle in radians
            yaw: Yaw angle in radians

        Returns:
            3x3 rotation matrix
        """
        R_x = np.array([
            [1, 0, 0],
            [0, np.cos(roll), -np.sin(roll)],
            [0, np.sin(roll), np.cos(roll)]
        ])

        R_y = np.array([
            [np.cos(pitch), 0, np.sin(pitch)],
            [0, 1, 0],
            [-np.sin(pitch), 0, np.cos(pitch)]
        ])

        R_z = np.array([
            [np.cos(yaw), -np.sin(yaw), 0],
            [np.sin(yaw), np.cos(yaw), 0],
            [0, 0, 1]
        ])

        return R_z @ R_y @ R_x

    @staticmethod
    def rotation_matrix_to_euler(R: np.ndarray) -> Tuple[float, float, float]:
        """
        Convert rotation matrix to Euler angles.

        Args:
            R: 3x3 rotation matrix

        Returns:
            Tuple of (roll, pitch, yaw) in radians
        """
        sy = np.sqrt(R[0, 0]**2 + R[1, 0]**2)

        singular = sy < 1e-6

        if not singular:
            roll = np.arctan2(R[2, 1], R[2, 2])
            pitch = np.arctan2(-R[2, 0], sy)
            yaw = np.arctan2(R[1, 0], R[0, 0])
        else:
            roll = np.arctan2(-R[1, 2], R[1, 1])
            pitch = np.arctan2(-R[2, 0], sy)
            yaw = 0

        return roll, pitch, yaw

    @staticmethod
    def calculate_viewing_angle(
        camera_position: np.ndarray,
        target_position: np.ndarray
    ) -> Tuple[float, float]:
        """
        Calculate viewing angles (azimuth, elevation) to target.

        Args:
            camera_position: Camera position [x, y, z]
            target_position: Target position [x, y, z]

        Returns:
            Tuple of (azimuth, elevation) in radians
        """
        direction = target_position - camera_position
        horizontal_distance = np.sqrt(direction[0]**2 + direction[1]**2)

        azimuth = np.arctan2(direction[1], direction[0])
        elevation = np.arctan2(direction[2], horizontal_distance)

        return azimuth, elevation

    @staticmethod
    def project_point_to_image(
        point_3d: np.ndarray,
        camera_matrix: np.ndarray,
        camera_position: np.ndarray,
        camera_orientation: np.ndarray
    ) -> np.ndarray:
        """
        Project 3D point to image coordinates.

        Args:
            point_3d: 3D point in world coordinates
            camera_matrix: Camera intrinsic matrix
            camera_position: Camera position
            camera_orientation: Camera orientation (roll, pitch, yaw)

        Returns:
            2D image coordinates [u, v]
        """
        # Transform point to camera frame
        R = GeometryUtils.euler_to_rotation_matrix(*camera_orientation)
        point_camera = R.T @ (point_3d - camera_position)

        # Project to image plane
        point_homogeneous = camera_matrix @ point_camera
        u = point_homogeneous[0] / point_homogeneous[2]
        v = point_homogeneous[1] / point_homogeneous[2]

        return np.array([u, v])

    @staticmethod
    def calculate_baseline(pos1: np.ndarray, pos2: np.ndarray) -> float:
        """
        Calculate baseline distance between two camera positions.

        Args:
            pos1: First camera position
            pos2: Second camera position

        Returns:
            Baseline distance
        """
        return np.linalg.norm(pos2 - pos1)
