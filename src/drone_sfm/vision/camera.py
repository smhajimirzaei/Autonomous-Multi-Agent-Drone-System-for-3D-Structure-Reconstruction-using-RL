"""
Camera controller for image capture.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from loguru import logger


class CameraController:
    """
    Controls drone camera for image capture.
    """

    def __init__(
        self,
        resolution: Tuple[int, int] = (4000, 3000),
        fov: float = 84.0
    ):
        """
        Initialize camera controller.

        Args:
            resolution: Camera resolution (width, height)
            fov: Field of view in degrees
        """
        self.resolution = resolution
        self.fov = fov
        self.camera_matrix = self._calculate_camera_matrix()

        logger.info(f"Camera initialized: {resolution[0]}x{resolution[1]}, FOV={fov}°")

    def _calculate_camera_matrix(self) -> np.ndarray:
        """
        Calculate camera intrinsic matrix.

        Returns:
            3x3 camera matrix
        """
        width, height = self.resolution
        focal_length = width / (2 * np.tan(np.radians(self.fov / 2)))

        camera_matrix = np.array([
            [focal_length, 0, width / 2],
            [0, focal_length, height / 2],
            [0, 0, 1]
        ])

        return camera_matrix

    def capture_image(
        self,
        output_path: Optional[str] = None,
        simulation: bool = True
    ) -> Optional[np.ndarray]:
        """
        Capture an image.

        Args:
            output_path: Path to save the image
            simulation: If True, generates a simulated image

        Returns:
            Image array or None
        """
        if simulation:
            # Generate synthetic image
            image = self._generate_synthetic_image()
        else:
            # Placeholder for real camera capture
            # image = self.camera_device.capture()
            logger.warning("Real camera capture not implemented")
            return None

        if output_path:
            cv2.imwrite(output_path, image)
            logger.info(f"Image saved to {output_path}")

        return image

    def _generate_synthetic_image(self) -> np.ndarray:
        """
        Generate a synthetic image for simulation.

        Returns:
            Synthetic image array
        """
        # Create a simple synthetic image with features
        image = np.random.randint(0, 255, (*self.resolution[::-1], 3), dtype=np.uint8)

        # Add some structure (simplified)
        height, width = self.resolution[::-1]
        cv2.rectangle(image, (width//4, height//4), (3*width//4, 3*height//4), (255, 255, 255), 5)

        return image

    def get_camera_parameters(self) -> dict:
        """
        Get camera parameters for SfM.

        Returns:
            Dictionary with camera parameters
        """
        return {
            'camera_matrix': self.camera_matrix.tolist(),
            'resolution': self.resolution,
            'fov': self.fov,
            'distortion': [0, 0, 0, 0, 0]  # Assume no distortion for simplicity
        }
