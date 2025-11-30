"""
Tests for path planning functionality.
"""

import pytest
import numpy as np
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from drone_sfm.planning import PathPlanner, CoveragePlanner


def test_path_optimization():
    """Test path optimization with TSP."""
    planner = PathPlanner()

    waypoints = [
        np.array([0, 0, 5]),
        np.array([10, 0, 5]),
        np.array([10, 10, 5]),
        np.array([0, 10, 5]),
    ]

    optimized = planner.optimize_path(waypoints)

    assert len(optimized) == len(waypoints)
    # Check that all waypoints are still present
    for wp in waypoints:
        assert any(np.allclose(wp, opt_wp) for opt_wp in optimized)


def test_smooth_trajectory():
    """Test smooth trajectory generation."""
    planner = PathPlanner()

    waypoints = [
        np.array([0, 0, 5]),
        np.array([10, 0, 5]),
        np.array([10, 10, 5]),
    ]

    trajectory = planner.generate_smooth_trajectory(waypoints, num_points=50)

    assert trajectory.shape == (50, 3)


def test_collision_check():
    """Test collision detection."""
    planner = PathPlanner()

    position = np.array([5, 5, 5])
    obstacles = [np.array([5, 5, 6])]

    # Should detect collision (distance < 2m)
    assert planner.check_collision(position, obstacles, safety_radius=2.0) is True

    # Should not detect collision (distance > 2m)
    obstacles = [np.array([10, 10, 10])]
    assert planner.check_collision(position, obstacles, safety_radius=2.0) is False


def test_building_coverage():
    """Test building coverage planning."""
    planner = CoveragePlanner()

    structure = {
        'type': 'building',
        'dimensions': {'length': 50, 'width': 30, 'height': 20},
        'center': [0, 0, 0]
    }

    waypoints = planner.plan_coverage(structure, num_drones=1, altitude_levels=3)

    assert len(waypoints) == 1  # Single drone
    assert len(waypoints[0]) > 0  # Has waypoints


def test_bridge_coverage():
    """Test bridge coverage planning."""
    planner = CoveragePlanner()

    structure = {
        'type': 'bridge',
        'dimensions': {'length': 100, 'width': 20, 'height': 15},
        'center': [0, 0, 0]
    }

    waypoints = planner.plan_coverage(structure, num_drones=2, altitude_levels=3)

    assert len(waypoints) == 2  # Two drones
    assert all(len(wp) > 0 for wp in waypoints)


def test_waypoint_distribution():
    """Test waypoint distribution among drones."""
    planner = CoveragePlanner()

    waypoints = [np.array([i, 0, 5]) for i in range(10)]
    distributed = planner._distribute_waypoints(waypoints, num_drones=3)

    assert len(distributed) == 3
    # Check total waypoints preserved
    total = sum(len(wp) for wp in distributed)
    assert total == len(waypoints)


if __name__ == "__main__":
    pytest.main([__file__])
