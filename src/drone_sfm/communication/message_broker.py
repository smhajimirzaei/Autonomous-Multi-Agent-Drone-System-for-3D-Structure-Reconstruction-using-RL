"""
Message broker for inter-agent communication.

Enables drones to share state information and coordinate actions.
"""

import threading
from typing import Dict, Optional
from loguru import logger

from drone_sfm.agents.state import AgentState


class MessageBroker:
    """
    Simple in-memory message broker for agent communication.

    In production, this could be replaced with Redis, ZMQ, or ROS.
    """

    def __init__(self):
        """Initialize message broker."""
        self._states: Dict[int, AgentState] = {}
        self._lock = threading.Lock()
        logger.info("Message broker initialized")

    def publish_state(self, state: AgentState):
        """
        Publish agent state.

        Args:
            state: Agent state to publish
        """
        with self._lock:
            self._states[state.drone_id] = state

    def get_state(self, drone_id: int) -> Optional[AgentState]:
        """
        Get state of a specific drone.

        Args:
            drone_id: Drone identifier

        Returns:
            Agent state or None if not found
        """
        with self._lock:
            return self._states.get(drone_id)

    def get_all_states(self) -> Dict[int, AgentState]:
        """
        Get all agent states.

        Returns:
            Dictionary mapping drone_id to AgentState
        """
        with self._lock:
            return self._states.copy()

    def clear(self):
        """Clear all stored states."""
        with self._lock:
            self._states.clear()
        logger.info("Message broker cleared")
