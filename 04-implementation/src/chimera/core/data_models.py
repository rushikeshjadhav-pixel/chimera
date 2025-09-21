"""
Core data models for Project Chimera - Iteration 1

Implements FR1.1-1.5: Core Data Structures
- FR1.1: Load and parse URDF robot description files
- FR1.2: Represent robot kinematic chains using COMPAS framework
- FR1.3: Store and manipulate 3D frames and transformations
- FR1.4: Serialize/deserialize project data to JSON
- FR1.5: Maintain 6-DOF joint configuration states
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, field
import json
import time
from pathlib import Path

import numpy as np
from compas.geometry import Frame, Transformation, Point, Vector
from compas.data import Data
from compas.robots import RobotModel as CompasRobot
from compas.datastructures import Mesh


@dataclass
class ProjectState(Data):
    """
    Persistent project state for 8090 workflow.
    
    Maintains the current state of the Chimera project including
    iteration progress, technical decisions, and validation results.
    """
    
    current_iteration: int = 1
    current_phase: int = 1
    completed_modules: List[str] = field(default_factory=list)
    technical_decisions: Dict[str, Any] = field(default_factory=dict)
    validation_results: Dict[str, Any] = field(default_factory=dict)
    known_issues: List[str] = field(default_factory=list)
    performance_targets: Dict[str, float] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    last_modified: float = field(default_factory=time.time)
    
    @property
    def data(self) -> Dict[str, Any]:
        """FR1.4: Serialize project data to dictionary."""
        return {
            'current_iteration': self.current_iteration,
            'current_phase': self.current_phase,
            'completed_modules': self.completed_modules,
            'technical_decisions': self.technical_decisions,
            'validation_results': self.validation_results,
            'known_issues': self.known_issues,
            'performance_targets': self.performance_targets,
            'created_at': self.created_at,
            'last_modified': self.last_modified
        }
    
    @data.setter
    def data(self, data: Dict[str, Any]) -> None:
        """FR1.4: Deserialize project data from dictionary."""
        self.current_iteration = data.get('current_iteration', 1)
        self.current_phase = data.get('current_phase', 1)
        self.completed_modules = data.get('completed_modules', [])
        self.technical_decisions = data.get('technical_decisions', {})
        self.validation_results = data.get('validation_results', {})
        self.known_issues = data.get('known_issues', [])
        self.performance_targets = data.get('performance_targets', {})
        self.created_at = data.get('created_at', time.time())
        self.last_modified = data.get('last_modified', time.time())
    
    def update_iteration(self, iteration: int) -> None:
        """Update current iteration and phase."""
        self.current_iteration = iteration
        self.current_phase = ((iteration - 1) // 3) + 1
        self.last_modified = time.time()
    
    def add_completed_module(self, module: str) -> None:
        """Add a completed module to the list."""
        if module not in self.completed_modules:
            self.completed_modules.append(module)
            self.last_modified = time.time()
    
    def add_technical_decision(self, key: str, value: Any) -> None:
        """Add a technical decision to the project state."""
        self.technical_decisions[key] = value
        self.last_modified = time.time()


class ChimeraRobotModel(Data):
    """
    Robot model wrapper extending COMPAS robot.
    
    Provides enhanced functionality for robot modeling including
    joint state management, TCP configuration, and serialization.
    """
    
    def __init__(self, urdf_path: Optional[str] = None):
        super().__init__()
        self._compas_robot: Optional[CompasRobot] = None
        self._tcp_frame = Frame.worldXY()
        self._joint_states: List[float] = []
        self._joint_limits: List[tuple] = []
        self._loaded_at: Optional[float] = None
        
        if urdf_path:
            self.load_urdf(urdf_path)
    
    def load_urdf(self, filepath: Union[str, Path]) -> bool:
        """
        FR1.1: Load and parse URDF robot description files.
        
        Args:
            filepath: Path to URDF file
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            ValueError: If URDF loading fails
        """
        try:
            filepath = Path(filepath)
            if not filepath.exists():
                raise FileNotFoundError(f"URDF file not found: {filepath}")
            
            # Load robot using COMPAS
            self._compas_robot = CompasRobot.from_urdf_file(str(filepath))
            
            # Initialize joint states and limits
            self._initialize_joint_data()
            
            self._loaded_at = time.time()
            return True
            
        except Exception as e:
            raise ValueError(f"Failed to load URDF: {e}")
    
    def _initialize_joint_data(self) -> None:
        """Initialize joint states and limits from robot model."""
        if not self._compas_robot:
            return
            
        configurable_joints = self._compas_robot.get_configurable_joints()
        self._joint_states = [0.0] * len(configurable_joints)
        
        # Extract joint limits
        self._joint_limits = []
        for joint in configurable_joints:
            if hasattr(joint, 'limit') and joint.limit:
                lower = joint.limit.lower if joint.limit.lower is not None else -np.pi
                upper = joint.limit.upper if joint.limit.upper is not None else np.pi
                self._joint_limits.append((lower, upper))
            else:
                self._joint_limits.append((-np.pi, np.pi))
    
    def get_kinematic_chain(self) -> List[Frame]:
        """
        FR1.2: Represent robot kinematic chains using COMPAS.
        
        Returns:
            List of frames representing the kinematic chain
        """
        if not self._compas_robot:
            return []
            
        frames = []
        for joint in self._compas_robot.get_configurable_joints():
            if hasattr(joint, 'origin') and joint.origin:
                frames.append(joint.origin)
        return frames
    
    def update_joint_state(self, joint_values: List[float]) -> None:
        """
        FR1.5: Maintain 6-DOF joint configuration states.
        
        Args:
            joint_values: List of joint angle values
            
        Raises:
            ValueError: If number of joints doesn't match
        """
        if len(joint_values) != len(self._joint_states):
            raise ValueError(
                f"Expected {len(self._joint_states)} joints, got {len(joint_values)}"
            )
        
        # Validate joint limits
        for i, (value, (lower, upper)) in enumerate(zip(joint_values, self._joint_limits)):
            if not (lower <= value <= upper):
                raise ValueError(
                    f"Joint {i} value {value} outside limits [{lower}, {upper}]"
                )
        
        self._joint_states = list(joint_values)
    
    def get_joint_state(self) -> List[float]:
        """Get current joint state."""
        return self._joint_states.copy()
    
    def set_tcp_frame(self, frame: Frame) -> None:
        """
        FR1.3: Store and manipulate 3D frames and transformations.
        
        Args:
            frame: Tool Center Point frame
        """
        self._tcp_frame = frame
    
    def get_tcp_frame(self) -> Frame:
        """Get current TCP frame."""
        return self._tcp_frame
    
    def get_joint_limits(self) -> List[tuple]:
        """Get joint limits for all joints."""
        return self._joint_limits.copy()
    
    def get_robot_info(self) -> Dict[str, Any]:
        """Get comprehensive robot information."""
        if not self._compas_robot:
            return {}
            
        return {
            'name': getattr(self._compas_robot, 'name', 'Unknown'),
            'num_joints': len(self._joint_states),
            'joint_names': [j.name for j in self._compas_robot.get_configurable_joints()],
            'joint_limits': self._joint_limits,
            'loaded_at': self._loaded_at,
            'tcp_frame': self._tcp_frame.data
        }
    
    @property
    def data(self) -> Dict[str, Any]:
        """
        FR1.4: Serialize/deserialize project data to JSON.
        
        Returns:
            Dictionary representation of the robot model
        """
        if not self._compas_robot:
            return {
                'urdf_string': '',
                'tcp_frame': self._tcp_frame.data,
                'joint_states': self._joint_states,
                'joint_limits': self._joint_limits
            }
        
        return {
            'urdf_string': self._compas_robot.to_urdf_string(),
            'tcp_frame': self._tcp_frame.data,
            'joint_states': self._joint_states,
            'joint_limits': self._joint_limits,
            'loaded_at': self._loaded_at
        }
    
    @data.setter
    def data(self, data: Dict[str, Any]) -> None:
        """
        FR1.4: Deserialize project data from JSON.
        
        Args:
            data: Dictionary representation of the robot model
        """
        self._tcp_frame = Frame.from_data(data.get('tcp_frame', Frame.worldXY().data))
        self._joint_states = data.get('joint_states', [])
        self._joint_limits = data.get('joint_limits', [])
        self._loaded_at = data.get('loaded_at')
        
        # Reconstruct robot from URDF string if available
        urdf_string = data.get('urdf_string', '')
        if urdf_string:
            try:
                from io import StringIO
                self._compas_robot = CompasRobot.from_urdf_string(urdf_string)
            except Exception as e:
                print(f"Warning: Could not reconstruct robot from URDF string: {e}")
                self._compas_robot = None


class GeometryData(Data):
    """
    Container for geometric data including meshes and point clouds.
    
    Provides unified interface for handling different types of geometric
    data within the Chimera platform.
    """
    
    def __init__(self):
        super().__init__()
        self.meshes: Dict[str, Mesh] = {}
        self.point_clouds: Dict[str, np.ndarray] = {}
        self.frames: Dict[str, Frame] = {}
        self.transformations: Dict[str, Transformation] = {}
    
    def add_mesh(self, name: str, mesh: Mesh) -> None:
        """Add a mesh to the geometry data."""
        self.meshes[name] = mesh
    
    def add_point_cloud(self, name: str, points: np.ndarray) -> None:
        """Add a point cloud to the geometry data."""
        if points.shape[1] != 3:
            raise ValueError("Point cloud must have 3 columns (x, y, z)")
        self.point_clouds[name] = points
    
    def add_frame(self, name: str, frame: Frame) -> None:
        """Add a frame to the geometry data."""
        self.frames[name] = frame
    
    def add_transformation(self, name: str, transform: Transformation) -> None:
        """Add a transformation to the geometry data."""
        self.transformations[name] = transform
    
    @property
    def data(self) -> Dict[str, Any]:
        """Serialize geometry data to dictionary."""
        return {
            'meshes': {name: mesh.data for name, mesh in self.meshes.items()},
            'point_clouds': {name: points.tolist() for name, points in self.point_clouds.items()},
            'frames': {name: frame.data for name, frame in self.frames.items()},
            'transformations': {name: transform.data for name, transform in self.transformations.items()}
        }
    
    @data.setter
    def data(self, data: Dict[str, Any]) -> None:
        """Deserialize geometry data from dictionary."""
        self.meshes = {
            name: Mesh.from_data(mesh_data) 
            for name, mesh_data in data.get('meshes', {}).items()
        }
        self.point_clouds = {
            name: np.array(points) 
            for name, points in data.get('point_clouds', {}).items()
        }
        self.frames = {
            name: Frame.from_data(frame_data) 
            for name, frame_data in data.get('frames', {}).items()
        }
        self.transformations = {
            name: Transformation.from_data(transform_data) 
            for name, transform_data in data.get('transformations', {}).items()
        }

