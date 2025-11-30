"""
Tests for drone agent functionality.
"""

import pytest
import numpy as np
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from drone_sfm.agents import DroneAgent
from drone_sfm.agents.drone_agent import DroneConfig


def test_drone_initialization():
    """Test drone agent initialization."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)

    assert drone.config.drone_id == 0
    assert drone.simulation_mode is True
    assert len(drone.waypoints) == 0


def test_drone_connection():
    """Test drone connection in simulation mode."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)

    assert drone.connect() is True
    assert drone.state.connected is True


def test_drone_takeoff():
    """Test drone takeoff."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)
    drone.connect()

    assert drone.takeoff(altitude=10.0) is True
    assert drone.state.airborne is True
    assert drone.state.position[2] == 10.0


def test_set_waypoints():
    """Test setting waypoints."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)

    waypoints = [
        np.array([0, 0, 5]),
        np.array([10, 0, 5]),
        np.array([10, 10, 5]),
    ]

    drone.set_waypoints(waypoints)

    assert len(drone.waypoints) == 3
    assert np.allclose(drone.waypoints[0], waypoints[0])


def test_goto_waypoint():
    """Test navigation to waypoint."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)
    drone.connect()
    drone.takeoff()

    target = np.array([10, 10, 5])
    drone.goto_waypoint(target)

    assert np.allclose(drone.state.position, target)


def test_capture_image():
    """Test image capture."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)
    drone.connect()
    drone.takeoff()

    image_data = drone.capture_image()

    assert image_data is not None
    assert 'drone_id' in image_data
    assert 'position' in image_data
    assert len(drone.images_captured) == 1


def test_execute_mission():
    """Test mission execution."""
    config = DroneConfig(drone_id=0)
    drone = DroneAgent(config, simulation_mode=True)
    drone.connect()

    waypoints = [
        np.array([0, 0, 5]),
        np.array([10, 0, 5]),
        np.array([10, 10, 5]),
    ]
    drone.set_waypoints(waypoints)

    drone.takeoff()
    success = drone.execute_mission()

    assert success is True
    assert len(drone.images_captured) == len(waypoints)


if __name__ == "__main__":
    pytest.main([__file__])
