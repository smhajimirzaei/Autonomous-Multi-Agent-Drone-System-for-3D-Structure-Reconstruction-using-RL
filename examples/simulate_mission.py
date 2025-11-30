#!/usr/bin/env python3
"""
Simulate a drone mission without real drones.

This script demonstrates the complete workflow in simulation mode.
"""

import argparse
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from drone_sfm.agents import MissionController
from drone_sfm.utils.visualization import Visualizer
from loguru import logger


def main():
    parser = argparse.ArgumentParser(description="Simulate drone mission")
    parser.add_argument(
        "--config",
        type=str,
        default="config/structure_building.yaml",
        help="Path to mission configuration file"
    )
    parser.add_argument(
        "--visualize",
        action="store_true",
        help="Visualize waypoints before execution"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Output directory"
    )

    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("Drone SfM Reconstruction - Simulation Mode")
    logger.info("=" * 60)

    # Load mission configuration
    logger.info(f"Loading configuration from {args.config}")
    controller = MissionController.from_config(args.config)

    # Initialize drones
    controller.initialize_drones()

    # Plan mission
    logger.info("Planning mission...")
    controller.plan_mission()

    # Visualize waypoints if requested
    if args.visualize:
        logger.info("Visualizing waypoints...")
        waypoints_per_drone = [drone.waypoints for drone in controller.drones]
        structure = controller.config.get('structure', {})

        Visualizer.plot_waypoints_3d(
            waypoints_per_drone,
            structure=structure,
            save_path=f"{args.output}/waypoints_preview.png"
        )

    # Execute mission
    logger.info("Executing mission...")
    success = controller.execute()

    if success:
        logger.info("Mission completed successfully!")

        # Get mission status
        status = controller.get_mission_status()
        logger.info(f"Total images captured: {status['images_captured']}")
        logger.info(f"Mission duration: {status['duration']:.2f} seconds")

        # Generate 3D model
        if controller.config.get('output', {}).get('generate_3d_model', True):
            logger.info("Generating 3D model...")
            controller.generate_3d_model(output_dir=args.output)

        logger.info(f"Results saved to {args.output}")
    else:
        logger.error("Mission failed!")
        return 1

    logger.info("=" * 60)
    logger.info("Simulation complete")
    logger.info("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
