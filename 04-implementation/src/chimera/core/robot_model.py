"""
Robot model implementation for Project Chimera - Iteration 1

Extends the core data models with specific robot modeling functionality.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import time

import numpy as np
from compas.geometry import Frame, Transformation, Point, Vector
from compas.robots import RobotModel as CompasRobot
from compas.robots import Joint, Link

from .data_models import ChimeraRobotModel


class RobotModel(ChimeraRobotModel):
    """
    Enhanced robot model with additional functionality.
    
    Extends ChimeraRobotModel with robot-specific operations
    and validation methods.
    """
    
    def __init__(self, urdf_path: Optional[Union[str, Path]] = None):
        super().__init__(urdf_path)
        self._base_frame = Frame.worldXY()
        self._workspace_bounds: Optional[Dict[str, float]] = None
        self._payload_capacity: float = 0.0
        self._max_velocity: List[float] = []
        self._max_acceleration: List[float] = []
    
    def set_base_frame(self, frame: Frame) -> None:
        """Set the robot base frame."""
        self._base_frame = frame
    
    def get_base_frame(self) -> Frame:
        """Get the robot base frame."""
        return self._base_frame
    
    def set_workspace_bounds(self, bounds: Dict[str, float]) -> None:
        """
        Set workspace bounds for the robot.
        
        Args:
            bounds: Dictionary with keys 'x_min', 'x_max', 'y_min', 'y_max', 'z_min', 'z_max'
        """
        required_keys = ['x_min', 'x_max', 'y_min', 'y_max', 'z_min', 'z_max']
        if not all(key in bounds for key in required_keys):
            raise ValueError(f"Workspace bounds must contain keys: {required_keys}")
        
        self._workspace_bounds = bounds.copy()
    
    def get_workspace_bounds(self) -> Optional[Dict[str, float]]:
        """Get workspace bounds."""
        return self._workspace_bounds.copy() if self._workspace_bounds else None
    
    def set_payload_capacity(self, capacity: float) -> None:
        """Set the maximum payload capacity in kg."""
        if capacity < 0:
            raise ValueError("Payload capacity must be non-negative")
        self._payload_capacity = capacity
    
    def get_payload_capacity(self) -> float:
        """Get the maximum payload capacity in kg."""
        return self._payload_capacity
    
    def set_velocity_limits(self, velocities: List[float]) -> None:
        """Set maximum velocities for each joint in rad/s."""
        if len(velocities) != len(self._joint_states):
            raise ValueError(f"Expected {len(self._joint_states)} velocity values")
        self._max_velocity = list(velocities)
    
    def get_velocity_limits(self) -> List[float]:
        """Get maximum velocities for each joint."""
        return self._max_velocity.copy()
    
    def set_acceleration_limits(self, accelerations: List[float]) -> None:
        """Set maximum accelerations for each joint in rad/s²."""
        if len(accelerations) != len(self._joint_states):
            raise ValueError(f"Expected {len(self._joint_states)} acceleration values")
        self._max_acceleration = list(accelerations)
    
    def get_acceleration_limits(self) -> List[float]:
        """Get maximum accelerations for each joint."""
        return self._max_acceleration.copy()
    
    def validate_configuration(self, joint_values: List[float]) -> Dict[str, Any]:
        """
        Validate a joint configuration.
        
        Args:
            joint_values: Joint angle values to validate
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check number of joints
        if len(joint_values) != len(self._joint_states):
            results['valid'] = False
            results['errors'].append(
                f"Expected {len(self._joint_states)} joints, got {len(joint_values)}"
            )
            return results
        
        # Check joint limits
        for i, (value, (lower, upper)) in enumerate(zip(joint_values, self._joint_limits)):
            if not (lower <= value <= upper):
                results['valid'] = False
                results['errors'].append(
                    f"Joint {i} value {value:.3f} outside limits [{lower:.3f}, {upper:.3f}]"
                )
        
        # Check for singularities (basic check)
        if self._check_wrist_singularity(joint_values):
            results['warnings'].append("Wrist singularity detected")
        
        return results
    
    def _check_wrist_singularity(self, joint_values: List[float]) -> bool:
        """Check for wrist singularity (joints 4 and 6 aligned)."""
        if len(joint_values) < 6:
            return False
        
        # Check if joints 4 and 6 are nearly aligned
        joint_4 = joint_values[3] if len(joint_values) > 3 else 0
        joint_6 = joint_values[5] if len(joint_values) > 5 else 0
        
        # Simple check: if joints 4 and 6 are very close
        return abs(joint_4 - joint_6) < 0.01
    
    def get_robot_capabilities(self) -> Dict[str, Any]:
        """Get comprehensive robot capabilities."""
        return {
            'num_joints': len(self._joint_states),
            'joint_limits': self._joint_limits,
            'velocity_limits': self._max_velocity,
            'acceleration_limits': self._max_acceleration,
            'payload_capacity': self._payload_capacity,
            'workspace_bounds': self._workspace_bounds,
            'base_frame': self._base_frame.data,
            'tcp_frame': self._tcp_frame.data,
            'loaded_at': self._loaded_at
        }
    
    def estimate_workspace(self, resolution: float = 0.1) -> Dict[str, Any]:
        """
        Estimate robot workspace through sampling.
        
        Args:
            resolution: Sampling resolution in meters
            
        Returns:
            Dictionary with workspace information
        """
        if not self._compas_robot:
            return {'error': 'No robot model loaded'}
        
        # This is a simplified workspace estimation
        # In a full implementation, this would use Monte Carlo sampling
        workspace_info = {
            'method': 'simplified_estimation',
            'resolution': resolution,
            'estimated_volume': 0.0,
            'reachable_points': 0,
            'note': 'Simplified estimation - use proper sampling for accurate results'
        }
        
        return workspace_info
    
    @property
    def data(self) -> Dict[str, Any]:
        """Extended serialization including robot-specific data."""
        base_data = super().data
        base_data.update({
            'base_frame': self._base_frame.data,
            'workspace_bounds': self._workspace_bounds,
            'payload_capacity': self._payload_capacity,
            'max_velocity': self._max_velocity,
            'max_acceleration': self._max_acceleration
        })
        return base_data
    
    @data.setter
    def data(self, data: Dict[str, Any]) -> None:
        """Extended deserialization including robot-specific data."""
        super().data = data
        
        if 'base_frame' in data:
            self._base_frame = Frame.from_data(data['base_frame'])
        
        self._workspace_bounds = data.get('workspace_bounds')
        self._payload_capacity = data.get('payload_capacity', 0.0)
        self._max_velocity = data.get('max_velocity', [])
        self._max_acceleration = data.get('max_acceleration', [])

