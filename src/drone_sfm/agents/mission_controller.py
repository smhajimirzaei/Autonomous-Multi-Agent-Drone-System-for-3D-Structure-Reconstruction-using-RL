"""
Mission controller for coordinating multiple drone agents.

This module manages the overall mission, coordinates multiple drones,
and ensures they work together efficiently.
"""

import time
import yaml
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from loguru import logger

from drone_sfm.agents.drone_agent import DroneAgent, DroneConfig
from drone_sfm.agents.state import MissionState, MissionStatus
from drone_sfm.planning.path_planner import PathPlanner
from drone_sfm.planning.coverage import CoveragePlanner
from drone_sfm.communication.message_broker import MessageBroker
from drone_sfm.vision.sfm_pipeline import SfMPipeline


class MissionController:
    """
    Coordinates multiple drone agents for structure reconstruction.

    Attributes:
        mission_state: Overall mission state
        drones: List of drone agents
        message_broker: Communication hub for agents
        path_planner: Path planning system
    """

    def __init__(
        self,
        num_drones: int = 1,
        mission_id: Optional[str] = None,
        simulation_mode: bool = True
    ):
        """
        Initialize mission controller.

        Args:
            num_drones: Number of drones to coordinate
            mission_id: Unique mission identifier
            simulation_mode: If True, runs in simulation mode
        """
        self.mission_id = mission_id or f"mission_{int(time.time())}"
        self.num_drones = num_drones
        self.simulation_mode = simulation_mode

        self.mission_state = MissionState(
            mission_id=self.mission_id,
            num_drones=num_drones
        )

        self.message_broker = MessageBroker()
        self.drones: List[DroneAgent] = []
        self.path_planner = PathPlanner()
        self.coverage_planner = CoveragePlanner()
        self.sfm_pipeline: Optional[SfMPipeline] = None

        logger.info(f"Mission Controller initialized: {self.mission_id}")

    @classmethod
    def from_config(cls, config_path: str) -> 'MissionController':
        """
        Create mission controller from configuration file.

        Args:
            config_path: Path to YAML configuration file

        Returns:
            Configured MissionController instance
        """
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        num_drones = config.get('mission', {}).get('num_drones', 1)
        controller = cls(num_drones=num_drones)

        # Store configuration
        controller.config = config
        controller.mission_state.structure_name = config.get('structure', {}).get('name', 'unknown')

        logger.info(f"Mission loaded from config: {config_path}")
        return controller

    def initialize_drones(self):
        """Initialize all drone agents."""
        logger.info(f"Initializing {self.num_drones} drones")

        for i in range(self.num_drones):
            drone_config = DroneConfig(drone_id=i)
            drone = DroneAgent(
                config=drone_config,
                message_broker=self.message_broker,
                simulation_mode=self.simulation_mode
            )
            self.drones.append(drone)

        logger.info(f"All {self.num_drones} drones initialized")

    def connect_drones(self) -> bool:
        """
        Connect to all drones.

        Returns:
            True if all drones connected successfully
        """
        logger.info("Connecting to drones...")
        all_connected = True

        for drone in self.drones:
            if not drone.connect():
                logger.error(f"Failed to connect to drone {drone.config.drone_id}")
                all_connected = False

        if all_connected:
            logger.info("All drones connected successfully")
        else:
            logger.warning("Some drones failed to connect")

        return all_connected

    def plan_mission(self, structure: Optional[Dict] = None):
        """
        Plan the mission waypoints for all drones.

        Args:
            structure: Structure definition dictionary
        """
        logger.info("Planning mission...")
        self.mission_state.status = MissionStatus.PLANNING

        # Use structure from config if not provided
        if structure is None and hasattr(self, 'config'):
            structure = self.config.get('structure', {})

        # Generate coverage waypoints
        all_waypoints = self.coverage_planner.plan_coverage(
            structure=structure,
            num_drones=self.num_drones,
            overlap_percentage=70
        )

        # Optimize paths for each drone
        for drone_id, waypoints in enumerate(all_waypoints):
            if drone_id < len(self.drones):
                optimized_waypoints = self.path_planner.optimize_path(waypoints)
                self.drones[drone_id].set_waypoints(optimized_waypoints)

        self.mission_state.total_waypoints = sum(len(wp) for wp in all_waypoints)
        self.mission_state.status = MissionStatus.READY

        logger.info(f"Mission planned: {self.mission_state.total_waypoints} total waypoints")

    def execute(self) -> bool:
        """
        Execute the mission with all drones.

        Returns:
            True if mission completed successfully
        """
        if not self.drones:
            self.initialize_drones()

        if not self.connect_drones():
            logger.error("Cannot execute mission: drone connection failed")
            self.mission_state.status = MissionStatus.FAILED
            return False

        logger.info(f"Starting mission: {self.mission_id}")
        self.mission_state.status = MissionStatus.IN_PROGRESS
        self.mission_state.start_time = time.time()

        # Takeoff all drones
        logger.info("Taking off all drones...")
        for i, drone in enumerate(self.drones):
            altitude = 5.0 + i * 2.0  # Stagger altitudes
            if not drone.takeoff(altitude):
                logger.error(f"Drone {drone.config.drone_id} failed to takeoff")
                return False

        # Execute missions in parallel
        logger.info("Executing missions in parallel...")
        success = self._execute_parallel_missions()

        # Land all drones
        logger.info("Landing all drones...")
        for drone in self.drones:
            drone.land()

        self.mission_state.end_time = time.time()

        if success:
            self.mission_state.status = MissionStatus.COMPLETED
            logger.info(f"Mission completed successfully in {self.mission_state.duration:.2f}s")
        else:
            self.mission_state.status = MissionStatus.FAILED
            logger.error("Mission failed")

        return success

    def _execute_parallel_missions(self) -> bool:
        """
        Execute drone missions in parallel using thread pool.

        Returns:
            True if all missions completed successfully
        """
        with ThreadPoolExecutor(max_workers=self.num_drones) as executor:
            futures = {
                executor.submit(drone.execute_mission): drone
                for drone in self.drones
            }

            all_success = True
            for future in as_completed(futures):
                drone = futures[future]
                try:
                    success = future.result()
                    if not success:
                        logger.error(f"Drone {drone.config.drone_id} mission failed")
                        all_success = False
                    else:
                        logger.info(f"Drone {drone.config.drone_id} mission completed")
                except Exception as e:
                    logger.error(f"Drone {drone.config.drone_id} raised exception: {e}")
                    all_success = False

        return all_success

    def generate_3d_model(self, output_dir: str = "output"):
        """
        Generate 3D model from captured images.

        Args:
            output_dir: Output directory for the 3D model
        """
        logger.info("Generating 3D model from captured images...")

        # Collect all images from all drones
        all_images = []
        for drone in self.drones:
            all_images.extend(drone.images_captured)

        logger.info(f"Processing {len(all_images)} images")

        # Initialize SfM pipeline
        if self.sfm_pipeline is None:
            self.sfm_pipeline = SfMPipeline()

        # Run reconstruction
        output_path = Path(output_dir) / self.mission_id
        output_path.mkdir(parents=True, exist_ok=True)

        self.sfm_pipeline.run_reconstruction(
            images=all_images,
            output_dir=str(output_path)
        )

        logger.info(f"3D model saved to {output_path}")

    def get_mission_status(self) -> Dict:
        """
        Get current mission status.

        Returns:
            Dictionary with mission status information
        """
        return {
            'mission_id': self.mission_id,
            'status': self.mission_state.status.value,
            'progress': self.mission_state.progress,
            'num_drones': self.num_drones,
            'total_waypoints': self.mission_state.total_waypoints,
            'completed_waypoints': self.mission_state.completed_waypoints,
            'images_captured': sum(len(d.images_captured) for d in self.drones),
            'duration': self.mission_state.duration,
            'drone_telemetry': [d.get_telemetry() for d in self.drones]
        }

    def abort_mission(self):
        """Abort the current mission and return all drones to home."""
        logger.warning("Aborting mission")
        self.mission_state.status = MissionStatus.ABORTED

        for drone in self.drones:
            drone.return_to_home()

        logger.info("Mission aborted, all drones returned to home")
