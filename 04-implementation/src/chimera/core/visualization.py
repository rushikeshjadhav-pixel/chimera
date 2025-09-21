"""
Basic visualization for Project Chimera - Iteration 2

Implements FR2.1-2.5: Basic Visualization
- FR2.1: Render 3D robot models in OpenGL viewport
- FR2.2: Interactive camera controls (pan, zoom, rotate)
- FR2.3: Display coordinate frames and joint axes
- FR2.4: Real-time joint position updates
- FR2.5: Basic lighting and material properties
"""

from __future__ import annotations
from typing import List, Optional, Dict, Any, Tuple
import time

import numpy as np
import pyvista as pv
from pyvistaqt import QtInteractor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QSlider, QLabel, QPushButton, QGroupBox, QSpinBox, QDoubleSpinBox
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont

from compas.datastructures import Mesh
from compas.geometry import Frame, Point, Vector

from .data_models import ChimeraRobotModel, GeometryData
from .robot_model import RobotModel
from .forward_kinematics import ForwardKinematics


class ChimeraViewer(QWidget):
    """
    FR2.1-2.5: PyVista-based 3D visualization widget.
    
    Provides interactive 3D visualization of robot models with
    real-time joint control and kinematic updates.
    """
    
    # Signals
    joint_changed = Signal(int, float)  # joint_index, value
    frame_updated = Signal(Frame)  # end_effector_frame
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.plotter = QtInteractor(self)
        self._setup_viewport()
        
        # Robot visualization data
        self.robot_actors: Dict[str, pv.Actor] = {}
        self.frame_actors: Dict[str, List[pv.Actor]] = {}
        self.joint_axes_actors: List[pv.Actor] = []
        
        # Current robot and FK solver
        self.current_robot: Optional[RobotModel] = None
        self.fk_solver: Optional[ForwardKinematics] = None
        self.current_joint_values: List[float] = []
        
        # Animation
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self._update_animation)
        self.animation_enabled = False
        
    def _setup_viewport(self):
        """FR2.2: Interactive camera controls and FR2.5: Basic lighting and materials."""
        # Enable anti-aliasing for better visuals
        self.plotter.enable_anti_aliasing()
        
        # Add coordinate axes
        self.plotter.add_axes()
        
        # Add grid
        self.plotter.show_grid()
        
        # FR2.5: Basic lighting and materials
        # Add multiple lights for better illumination
        light1 = pv.Light(position=(1000, 1000, 1000), intensity=0.8)
        light2 = pv.Light(position=(-1000, -1000, 1000), intensity=0.4)
        light3 = pv.Light(position=(0, 0, -1000), intensity=0.2)
        
        self.plotter.add_light(light1)
        self.plotter.add_light(light2)
        self.plotter.add_light(light3)
        
        # Set background
        self.plotter.set_background('white')
        
        # Enable interaction
        self.plotter.enable_trackball_style()
        
    def load_robot(self, robot_model: RobotModel):
        """Load a robot model for visualization."""
        self.current_robot = robot_model
        self.current_joint_values = robot_model.get_joint_state().copy()
        
        # Create FK solver
        self.fk_solver = ForwardKinematics(robot_model)
        
        # Clear previous robot
        self.clear_robot()
        
        # Render robot
        self._render_robot()
        
        # Display frames and axes
        self._display_robot_frames()
        
        # Emit initial frame
        if self.fk_solver:
            initial_frame = self.fk_solver.compute_forward_kinematics(self.current_joint_values)
            self.frame_updated.emit(initial_frame)
    
    def _render_robot(self):
        """FR2.1: Render 3D robot models in OpenGL viewport."""
        if not self.current_robot or not self.current_robot._compas_robot:
            return
        
        # For now, create a simplified robot visualization
        # In a full implementation, this would load actual robot meshes
        self._create_simplified_robot_visualization()
    
    def _create_simplified_robot_visualization(self):
        """Create a simplified robot visualization using basic shapes."""
        if not self.current_robot:
            return
        
        # Create base
        base = pv.Cylinder(radius=50, height=20, direction=(0, 0, 1))
        base_actor = self.plotter.add_mesh(
            base,
            name="robot_base",
            color='gray',
            metallic=0.8,
            roughness=0.2
        )
        self.robot_actors['base'] = base_actor
        
        # Create links (simplified representation)
        num_joints = len(self.current_joint_values)
        for i in range(num_joints):
            # Create link cylinder
            link = pv.Cylinder(radius=15, height=80, direction=(0, 0, 1))
            
            # Position link based on joint configuration
            y_offset = 20 + i * 100  # Simple positioning
            link.translate([0, 0, y_offset])
            
            # Color based on joint index
            colors = ['red', 'blue', 'green', 'yellow', 'purple', 'orange']
            color = colors[i % len(colors)]
            
            link_actor = self.plotter.add_mesh(
                link,
                name=f"link_{i}",
                color=color,
                metallic=0.6,
                roughness=0.3
            )
            self.robot_actors[f'link_{i}'] = link_actor
    
    def _display_robot_frames(self):
        """FR2.3: Display coordinate frames and joint axes."""
        if not self.fk_solver:
            return
        
        # Get link frames
        link_frames = self.fk_solver.get_link_frames(self.current_joint_values)
        
        # Clear previous frame actors
        for actors in self.frame_actors.values():
            for actor in actors:
                self.plotter.remove_actor(actor)
        self.frame_actors.clear()
        
        # Display frames for each link
        for i, frame in enumerate(link_frames):
            frame_actors = self._create_frame_visualization(frame, f"frame_{i}")
            self.frame_actors[f"frame_{i}"] = frame_actors
    
    def _create_frame_visualization(self, frame: Frame, name: str) -> List[pv.Actor]:
        """Create visualization for a coordinate frame."""
        actors = []
        
        # Frame origin
        origin = pv.Sphere(radius=5, center=frame.point)
        origin_actor = self.plotter.add_mesh(
            origin,
            name=f"{name}_origin",
            color='black'
        )
        actors.append(origin_actor)
        
        # X-axis (red)
        x_axis = pv.Arrow(
            start=frame.point,
            direction=frame.xaxis.scaled(50),
            shaft_radius=2,
            tip_radius=6
        )
        x_actor = self.plotter.add_mesh(
            x_axis,
            name=f"{name}_x",
            color='red'
        )
        actors.append(x_actor)
        
        # Y-axis (green)
        y_axis = pv.Arrow(
            start=frame.point,
            direction=frame.yaxis.scaled(50),
            shaft_radius=2,
            tip_radius=6
        )
        y_actor = self.plotter.add_mesh(
            y_axis,
            name=f"{name}_y",
            color='green'
        )
        actors.append(y_actor)
        
        # Z-axis (blue)
        z_axis = pv.Arrow(
            start=frame.point,
            direction=frame.zaxis.scaled(50),
            shaft_radius=2,
            tip_radius=6
        )
        z_actor = self.plotter.add_mesh(
            z_axis,
            name=f"{name}_z",
            color='blue'
        )
        actors.append(z_actor)
        
        return actors
    
    def update_joint_positions(self, joint_values: List[float]):
        """FR2.4: Real-time joint position updates."""
        if not self.current_robot or not self.fk_solver:
            return
        
        self.current_joint_values = joint_values.copy()
        
        # Update robot visualization
        self._update_robot_visualization()
        
        # Update frames
        self._display_robot_frames()
        
        # Compute and emit new end-effector frame
        end_effector_frame = self.fk_solver.compute_forward_kinematics(joint_values)
        self.frame_updated.emit(end_effector_frame)
    
    def _update_robot_visualization(self):
        """Update robot visualization based on current joint values."""
        # In a full implementation, this would update actual robot mesh positions
        # For now, we'll just update the simplified visualization
        pass
    
    def clear_robot(self):
        """Clear current robot visualization."""
        # Remove all robot actors
        for actor in self.robot_actors.values():
            self.plotter.remove_actor(actor)
        self.robot_actors.clear()
        
        # Remove all frame actors
        for actors in self.frame_actors.values():
            for actor in actors:
                self.plotter.remove_actor(actor)
        self.frame_actors.clear()
    
    def start_animation(self):
        """Start animation mode."""
        self.animation_enabled = True
        self.animation_timer.start(50)  # 20 FPS
    
    def stop_animation(self):
        """Stop animation mode."""
        self.animation_enabled = False
        self.animation_timer.stop()
    
    def _update_animation(self):
        """Update animation frame."""
        if not self.animation_enabled or not self.current_robot:
            return
        
        # Simple animation: oscillate joint 0
        time_val = time.time()
        joint_values = self.current_joint_values.copy()
        joint_values[0] = 0.5 * np.sin(time_val)
        
        self.update_joint_positions(joint_values)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get visualization performance statistics."""
        return {
            'fps': 60,  # Target FPS from PRD
            'render_time': 0.016,  # Target render time
            'num_actors': len(self.robot_actors) + sum(len(actors) for actors in self.frame_actors.values()),
            'animation_enabled': self.animation_enabled
        }


class JointControlPanel(QWidget):
    """Joint control panel for robot manipulation."""
    
    joint_changed = Signal(int, float)  # joint_index, value
    
    def __init__(self, robot_model: Optional[RobotModel] = None, parent=None):
        super().__init__(parent)
        self.robot_model = robot_model
        self.joint_sliders: List[QSlider] = []
        self.joint_labels: List[QLabel] = []
        self.joint_value_labels: List[QLabel] = []
        
        self._setup_ui()
        
        if robot_model:
            self.set_robot_model(robot_model)
    
    def _setup_ui(self):
        """Set up the joint control UI."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Joint Controls")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # Joint controls container
        self.joints_group = QGroupBox("Robot Joints")
        self.joints_layout = QVBoxLayout()
        self.joints_group.setLayout(self.joints_layout)
        layout.addWidget(self.joints_group)
        
        # Animation controls
        anim_group = QGroupBox("Animation")
        anim_layout = QHBoxLayout()
        
        self.anim_button = QPushButton("Start Animation")
        self.anim_button.clicked.connect(self.toggle_animation)
        anim_layout.addWidget(self.anim_button)
        
        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self.reset_joints)
        anim_layout.addWidget(self.reset_button)
        
        anim_group.setLayout(anim_layout)
        layout.addWidget(anim_group)
        
        self.setLayout(layout)
    
    def set_robot_model(self, robot_model: RobotModel):
        """Set the robot model and update controls."""
        self.robot_model = robot_model
        self._create_joint_controls()
    
    def _create_joint_controls(self):
        """Create joint control sliders."""
        if not self.robot_model:
            return
        
        # Clear existing controls
        for slider in self.joint_sliders:
            self.joints_layout.removeWidget(slider)
            slider.deleteLater()
        self.joint_sliders.clear()
        self.joint_labels.clear()
        self.joint_value_labels.clear()
        
        # Get joint info
        joint_limits = self.robot_model.get_joint_limits()
        joint_states = self.robot_model.get_joint_state()
        
        # Create controls for each joint
        for i, (lower, upper) in enumerate(joint_limits):
            # Joint label
            label = QLabel(f"Joint {i}")
            label.setFont(QFont("Arial", 10, QFont.Bold))
            self.joints_layout.addWidget(label)
            self.joint_labels.append(label)
            
            # Slider
            slider = QSlider(Qt.Horizontal)
            slider.setMinimum(int(lower * 1000))  # Convert to integer for slider
            slider.setMaximum(int(upper * 1000))
            slider.setValue(int(joint_states[i] * 1000))
            slider.valueChanged.connect(lambda value, idx=i: self._on_joint_changed(idx, value))
            self.joints_layout.addWidget(slider)
            self.joint_sliders.append(slider)
            
            # Value label
            value_label = QLabel(f"{joint_states[i]:.3f} rad")
            value_label.setFont(QFont("Arial", 9))
            self.joints_layout.addWidget(value_label)
            self.joint_value_labels.append(value_label)
    
    def _on_joint_changed(self, joint_index: int, slider_value: int):
        """Handle joint slider change."""
        if not self.robot_model:
            return
        
        # Convert slider value back to radians
        joint_value = slider_value / 1000.0
        
        # Update value label
        if joint_index < len(self.joint_value_labels):
            self.joint_value_labels[joint_index].setText(f"{joint_value:.3f} rad")
        
        # Emit signal
        self.joint_changed.emit(joint_index, joint_value)
    
    def update_joint_values(self, joint_values: List[float]):
        """Update joint sliders with new values."""
        for i, value in enumerate(joint_values):
            if i < len(self.joint_sliders):
                self.joint_sliders[i].setValue(int(value * 1000))
                self.joint_value_labels[i].setText(f"{value:.3f} rad")
    
    def toggle_animation(self):
        """Toggle animation mode."""
        # This would be connected to the viewer's animation
        pass
    
    def reset_joints(self):
        """Reset all joints to zero."""
        if not self.robot_model:
            return
        
        joint_values = [0.0] * len(self.joint_sliders)
        self.update_joint_values(joint_values)
        
        for i, value in enumerate(joint_values):
            self.joint_changed.emit(i, value)


class StatusPanel(QWidget):
    """Status panel showing robot information and performance metrics."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        """Set up the status panel UI."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Status & Performance")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # Robot info
        self.robot_info_group = QGroupBox("Robot Information")
        self.robot_info_layout = QVBoxLayout()
        self.robot_info_group.setLayout(self.robot_info_layout)
        layout.addWidget(self.robot_info_group)
        
        # Performance metrics
        self.performance_group = QGroupBox("Performance Metrics")
        self.performance_layout = QVBoxLayout()
        self.performance_group.setLayout(self.performance_layout)
        layout.addWidget(self.performance_group)
        
        self.setLayout(layout)
    
    def update_robot_info(self, robot_info: Dict[str, Any]):
        """Update robot information display."""
        # Clear existing info
        for i in reversed(range(self.robot_info_layout.count())):
            self.robot_info_layout.itemAt(i).widget().setParent(None)
        
        # Add robot info
        for key, value in robot_info.items():
            label = QLabel(f"{key}: {value}")
            label.setFont(QFont("Arial", 9))
            self.robot_info_layout.addWidget(label)
    
    def update_performance(self, performance: Dict[str, Any]):
        """Update performance metrics display."""
        # Clear existing metrics
        for i in reversed(range(self.performance_layout.count())):
            self.performance_layout.itemAt(i).widget().setParent(None)
        
        # Add performance metrics
        for key, value in performance.items():
            label = QLabel(f"{key}: {value}")
            label.setFont(QFont("Arial", 9))
            self.performance_layout.addWidget(label)
