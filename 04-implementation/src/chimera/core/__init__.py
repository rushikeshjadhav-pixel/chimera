"""
Core module for Project Chimera - Foundation MVP (Iterations 1-3)

This module contains the fundamental data structures and utilities that form
the foundation of the Chimera platform:

- Iteration 1: Core Data Structures (FR1.1-1.5)
- Iteration 2: Basic Visualization (FR2.1-2.5) 
- Iteration 3: Simple Forward Kinematics (FR3.1-3.5)
"""

from .data_models import ProjectState, ChimeraRobotModel
from .robot_model import RobotModel
from .serialization import ProjectSerializer
from .forward_kinematics import ForwardKinematics

__all__ = [
    "ProjectState",
    "ChimeraRobotModel",
    "RobotModel", 
    "ProjectSerializer",
    "ForwardKinematics",
]

