"""
Visualization utilities for mission planning and results.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from typing import List, Dict
from loguru import logger


class Visualizer:
    """Visualization tools for drone missions and 3D reconstructions."""

    @staticmethod
    def plot_waypoints_3d(
        waypoints_per_drone: List[List[np.ndarray]],
        structure: Dict = None,
        save_path: str = None
    ):
        """
        Plot waypoints for all drones in 3D.

        Args:
            waypoints_per_drone: List of waypoint lists for each drone
            structure: Optional structure definition to plot
            save_path: Optional path to save the plot
        """
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')

        colors = plt.cm.rainbow(np.linspace(0, 1, len(waypoints_per_drone)))

        # Plot waypoints for each drone
        for drone_idx, waypoints in enumerate(waypoints_per_drone):
            if not waypoints:
                continue

            waypoints_array = np.array(waypoints)
            ax.plot(
                waypoints_array[:, 0],
                waypoints_array[:, 1],
                waypoints_array[:, 2],
                'o-',
                color=colors[drone_idx],
                label=f'Drone {drone_idx}',
                markersize=4,
                linewidth=1.5
            )

        # Plot structure if provided
        if structure:
            Visualizer._plot_structure(ax, structure)

        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_zlabel('Z (m)')
        ax.set_title('Drone Mission Waypoints')
        ax.legend()
        ax.grid(True)

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Waypoint plot saved to {save_path}")
        else:
            plt.show()

        plt.close()

    @staticmethod
    def _plot_structure(ax, structure: Dict):
        """
        Plot structure outline on 3D axes.

        Args:
            ax: Matplotlib 3D axes
            structure: Structure definition
        """
        dimensions = structure.get('dimensions', {})
        center = np.array(structure.get('center', [0, 0, 0]))
        structure_type = structure.get('type', 'building')

        length = dimensions.get('length', 50)
        width = dimensions.get('width', 30)
        height = dimensions.get('height', 20)

        if structure_type == 'building':
            # Draw building as wireframe box
            vertices = [
                [-length/2, -width/2, 0],
                [length/2, -width/2, 0],
                [length/2, width/2, 0],
                [-length/2, width/2, 0],
                [-length/2, -width/2, height],
                [length/2, -width/2, height],
                [length/2, width/2, height],
                [-length/2, width/2, height],
            ]
            vertices = [center + np.array(v) for v in vertices]

            edges = [
                [0, 1], [1, 2], [2, 3], [3, 0],  # Bottom
                [4, 5], [5, 6], [6, 7], [7, 4],  # Top
                [0, 4], [1, 5], [2, 6], [3, 7],  # Vertical
            ]

            for edge in edges:
                points = [vertices[edge[0]], vertices[edge[1]]]
                ax.plot(
                    [p[0] for p in points],
                    [p[1] for p in points],
                    [p[2] for p in points],
                    'k-', linewidth=2, alpha=0.6
                )

    @staticmethod
    def plot_mission_progress(
        telemetry_data: List[Dict],
        save_path: str = None
    ):
        """
        Plot mission progress over time.

        Args:
            telemetry_data: List of telemetry dictionaries
            save_path: Optional path to save the plot
        """
        if not telemetry_data:
            logger.warning("No telemetry data to plot")
            return

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # Extract data by drone
        drone_ids = set(d['drone_id'] for d in telemetry_data)
        colors = plt.cm.rainbow(np.linspace(0, 1, len(drone_ids)))

        for drone_id, color in zip(drone_ids, colors):
            drone_data = [d for d in telemetry_data if d['drone_id'] == drone_id]

            timestamps = [d.get('timestamp', i) for i, d in enumerate(drone_data)]
            positions = [d.get('position', [0, 0, 0]) for d in drone_data]
            batteries = [d.get('battery', 100) for d in drone_data]

            positions_array = np.array(positions)

            # Plot altitude
            axes[0, 0].plot(timestamps, positions_array[:, 2], label=f'Drone {drone_id}', color=color)

            # Plot battery
            axes[0, 1].plot(timestamps, batteries, label=f'Drone {drone_id}', color=color)

            # Plot 2D trajectory
            axes[1, 0].plot(positions_array[:, 0], positions_array[:, 1], label=f'Drone {drone_id}', color=color)

            # Plot images captured
            images = [d.get('images_captured', 0) for d in drone_data]
            axes[1, 1].plot(timestamps, images, label=f'Drone {drone_id}', color=color)

        axes[0, 0].set_xlabel('Time')
        axes[0, 0].set_ylabel('Altitude (m)')
        axes[0, 0].set_title('Altitude Over Time')
        axes[0, 0].legend()
        axes[0, 0].grid(True)

        axes[0, 1].set_xlabel('Time')
        axes[0, 1].set_ylabel('Battery (%)')
        axes[0, 1].set_title('Battery Level Over Time')
        axes[0, 1].legend()
        axes[0, 1].grid(True)

        axes[1, 0].set_xlabel('X (m)')
        axes[1, 0].set_ylabel('Y (m)')
        axes[1, 0].set_title('2D Trajectory')
        axes[1, 0].legend()
        axes[1, 0].grid(True)

        axes[1, 1].set_xlabel('Time')
        axes[1, 1].set_ylabel('Images Captured')
        axes[1, 1].set_title('Image Capture Progress')
        axes[1, 1].legend()
        axes[1, 1].grid(True)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Progress plot saved to {save_path}")
        else:
            plt.show()

        plt.close()
