"""
Project Chimera - AI-Native Robotic Additive Manufacturing Platform

A comprehensive software platform for robotic additive manufacturing (RAM) that enables
seamless workflow from CAD models to physical parts through intelligent path planning,
simulation, and multi-robot control.

Following the 8090 Software Factory methodology with 20 iterations across 8 phases:
- Phase 1: Foundation MVP (Iterations 1-3)
- Phase 2: Geometry Processing (Iterations 4-6) 
- Phase 3: Robot Kinematics (Iterations 7-10)
- Phase 4: Path Planning Integration (Iterations 11-13)
- Phase 5: Simulation Engine (Iterations 14-15)
- Phase 6: Robot Drivers (Iterations 16-17)
- Phase 7: UI Development (Iterations 18-19)
- Phase 8: System Integration (Iteration 20)

Author: Project Chimera Team
Version: 2.0.0
License: MIT
"""

__version__ = "2.0.0"
__author__ = "Project Chimera Team"
__email__ = "team@chimera-ram.com"

# Core imports for Iteration 1
from .core.data_models import ProjectState, ChimeraRobotModel
from .core.robot_model import RobotModel
from .core.serialization import ProjectSerializer

__all__ = [
    "ProjectState",
    "ChimeraRobotModel", 
    "RobotModel",
    "ProjectSerializer",
]

