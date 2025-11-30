#!/usr/bin/env python3
"""
Run a real drone mission.

This script executes a mission with real drones.
Requires compatible drone hardware and SDK.
"""

import argparse
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from drone_sfm.agents import MissionController
from loguru import logger


def main():
    parser = argparse.ArgumentParser(description="Run drone mission with real drones")
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to mission configuration file"
    )
    parser.add_argument(
        "--drones",
        type=int,
        default=1,
        help="Number of drones to use"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Output directory"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Plan mission but don't execute"
    )

    args = parser.parse_args()

    logger.warning("=" * 60)
    logger.warning("REAL DRONE MISSION MODE")
    logger.warning("Ensure all safety protocols are followed!")
    logger.warning("=" * 60)

    # Load mission configuration
    logger.info(f"Loading configuration from {args.config}")
    controller = MissionController.from_config(args.config)
    controller.simulation_mode = False  # REAL MODE

    # Initialize drones
    logger.info(f"Initializing {args.drones} drones...")
    controller.num_drones = args.drones
    controller.initialize_drones()

    # Connect to drones
    logger.info("Connecting to drones...")
    if not controller.connect_drones():
        logger.error("Failed to connect to all drones. Aborting.")
        return 1

    # Plan mission
    logger.info("Planning mission...")
    controller.plan_mission()

    # Display mission summary
    status = controller.get_mission_status()
    logger.info(f"Mission Summary:")
    logger.info(f"  - Drones: {status['num_drones']}")
    logger.info(f"  - Total waypoints: {status['total_waypoints']}")

    if args.dry_run:
        logger.info("Dry run complete. Mission not executed.")
        return 0

    # Execute mission
    input("Press ENTER to start mission or Ctrl+C to cancel...")

    logger.info("Starting mission...")
    success = controller.execute()

    if success:
        logger.info("Mission completed successfully!")

        # Generate 3D model
        logger.info("Generating 3D model...")
        controller.generate_3d_model(output_dir=args.output)

        logger.info(f"Results saved to {args.output}")
    else:
        logger.error("Mission failed!")
        return 1

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        logger.warning("Mission interrupted by user")
        sys.exit(1)
