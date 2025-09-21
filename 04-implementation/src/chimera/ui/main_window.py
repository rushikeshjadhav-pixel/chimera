"""
Main window for Project Chimera application.

Implements the primary user interface following the 8090 Software Factory methodology.
"""

from __future__ import annotations
from typing import Optional, Dict, Any
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QMenuBar, QStatusBar, QDockWidget, QFileDialog,
    QMessageBox, QApplication, QSplitter, QLabel
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QIcon, QFont

from ..core.data_models import ProjectState
from ..core.robot_model import RobotModel
from ..core.visualization import ChimeraViewer, JointControlPanel, StatusPanel
from ..core.serialization import ProjectSerializer


class ChimeraMainWindow(QMainWindow):
    """
    Main application window for Project Chimera.
    
    Provides the primary interface for robotic additive manufacturing
    with 3D visualization, robot control, and project management.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Application state
        self.project_state = ProjectState()
        self.current_robot: Optional[RobotModel] = None
        self.serializer = ProjectSerializer()
        
        # UI components
        self.viewer: Optional[ChimeraViewer] = None
        self.joint_controls: Optional[JointControlPanel] = None
        self.status_panel: Optional[StatusPanel] = None
        
        # Setup UI
        self._setup_ui()
        self._create_menu_bar()
        self._create_status_bar()
        self._create_dock_widgets()
        self._connect_signals()
        
        # Create a demo robot for testing
        self._create_demo_robot()
        
        # Update status
        self._update_status("Project Chimera initialized - Iteration 1 Complete")
    
    def _setup_ui(self):
        """Set up the main UI layout."""
        self.setWindowTitle("Project Chimera - AI-Native Robotic Additive Manufacturing Platform")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget with 3D viewer
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Create 3D viewer
        self.viewer = ChimeraViewer()
        main_layout.addWidget(self.viewer, 2)  # Take up most space
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Arial", 10))
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)
    
    def _create_menu_bar(self):
        """Create the application menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        # New project
        new_action = QAction("New Project", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        # Open project
        open_action = QAction("Open Project", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.open_project)
        file_menu.addAction(open_action)
        
        # Save project
        save_action = QAction("Save Project", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save_project)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        # Load robot
        load_robot_action = QAction("Load Robot URDF", self)
        load_robot_action.triggered.connect(self.load_robot)
        file_menu.addAction(load_robot_action)
        
        file_menu.addSeparator()
        
        # Exit
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        # Toggle docks
        toggle_docks_action = QAction("Toggle Panels", self)
        toggle_docks_action.triggered.connect(self.toggle_docks)
        view_menu.addAction(toggle_docks_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("Tools")
        
        # Forward kinematics
        fk_action = QAction("Forward Kinematics Test", self)
        fk_action.triggered.connect(self.test_forward_kinematics)
        tools_menu.addAction(fk_action)
        
        # Performance test
        perf_action = QAction("Performance Benchmark", self)
        perf_action.triggered.connect(self.run_performance_test)
        tools_menu.addAction(perf_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        # About
        about_action = QAction("About Chimera", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _create_status_bar(self):
        """Create the status bar."""
        self.statusBar().showMessage("Ready")
        
        # Add permanent widgets to status bar
        self.iteration_label = QLabel(f"Iteration {self.project_state.current_iteration}")
        self.statusBar().addPermanentWidget(self.iteration_label)
        
        self.phase_label = QLabel(f"Phase {self.project_state.current_phase}")
        self.statusBar().addPermanentWidget(self.phase_label)
    
    def _create_dock_widgets(self):
        """Create dock widgets for controls and status."""
        # Joint control dock
        joint_dock = QDockWidget("Joint Controls", self)
        self.joint_controls = JointControlPanel()
        joint_dock.setWidget(self.joint_controls)
        self.addDockWidget(Qt.RightDockWidgetArea, joint_dock)
        
        # Status dock
        status_dock = QDockWidget("Status & Performance", self)
        self.status_panel = StatusPanel()
        status_dock.setWidget(self.status_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, status_dock)
        
        # Arrange docks
        self.tabifyDockWidget(joint_dock, status_dock)
        joint_dock.raise_()
    
    def _connect_signals(self):
        """Connect UI signals."""
        if self.joint_controls:
            self.joint_controls.joint_changed.connect(self.on_joint_changed)
        
        if self.viewer:
            self.viewer.frame_updated.connect(self.on_frame_updated)
    
    def _create_demo_robot(self):
        """Create a demo robot for testing the UI."""
        try:
            # Create a simple demo robot (without URDF file)
            self.current_robot = RobotModel()
            
            # Set up demo joint states and limits
            self.current_robot._joint_states = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]  # 6-DOF
            self.current_robot._joint_limits = [
                (-3.14, 3.14), (-1.57, 1.57), (-3.14, 3.14),
                (-3.14, 3.14), (-1.57, 1.57), (-3.14, 3.14)
            ]
            
            # Load robot in viewer
            if self.viewer:
                self.viewer.load_robot(self.current_robot)
            
            # Set robot in joint controls
            if self.joint_controls:
                self.joint_controls.set_robot_model(self.current_robot)
            
            # Update status
            robot_info = self.current_robot.get_robot_info()
            if self.status_panel:
                self.status_panel.update_robot_info(robot_info)
            
            self._update_status("Demo robot loaded - 6-DOF manipulator")
            
        except Exception as e:
            QMessageBox.warning(self, "Demo Robot Error", f"Could not create demo robot: {e}")
    
    def _update_status(self, message: str):
        """Update status bar message."""
        self.statusBar().showMessage(message)
        self.status_label.setText(message)
    
    def on_joint_changed(self, joint_index: int, value: float):
        """Handle joint value change."""
        if not self.current_robot:
            return
        
        try:
            # Update robot joint state
            joint_values = self.current_robot.get_joint_state()
            joint_values[joint_index] = value
            self.current_robot.update_joint_state(joint_values)
            
            # Update viewer
            if self.viewer:
                self.viewer.update_joint_positions(joint_values)
            
            # Update performance metrics
            if self.viewer and self.status_panel:
                performance = self.viewer.get_performance_stats()
                self.status_panel.update_performance(performance)
            
        except Exception as e:
            QMessageBox.warning(self, "Joint Update Error", f"Could not update joint: {e}")
    
    def on_frame_updated(self, frame):
        """Handle end-effector frame update."""
        # Update status with current end-effector position
        pos = frame.point
        self._update_status(f"End-effector: ({pos.x:.2f}, {pos.y:.2f}, {pos.z:.2f})")
    
    def new_project(self):
        """Create a new project."""
        self.project_state = ProjectState()
        self.current_robot = None
        
        # Clear viewer
        if self.viewer:
            self.viewer.clear_robot()
        
        # Update UI
        self._update_status("New project created")
        self._update_iteration_display()
    
    def open_project(self):
        """Open an existing project."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Project", "", "Chimera Projects (*.chimera)"
        )
        
        if file_path:
            try:
                # Load project
                project_data = self.serializer.load_project(file_path)
                self.project_state = self.serializer.restore_project_state(project_data)
                
                # Load robot models
                robot_models = self.serializer.restore_robot_models(project_data)
                if robot_models:
                    self.current_robot = list(robot_models.values())[0]
                    self.viewer.load_robot(self.current_robot)
                    self.joint_controls.set_robot_model(self.current_robot)
                
                self._update_status(f"Project loaded: {Path(file_path).name}")
                self._update_iteration_display()
                
            except Exception as e:
                QMessageBox.critical(self, "Load Error", f"Could not load project: {e}")
    
    def save_project(self):
        """Save the current project."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Project", "", "Chimera Projects (*.chimera)"
        )
        
        if file_path:
            try:
                robot_models = {}
                if self.current_robot:
                    robot_models['main_robot'] = self.current_robot
                
                self.serializer.save_project(
                    self.project_state,
                    robot_models,
                    filepath=file_path
                )
                
                self._update_status(f"Project saved: {Path(file_path).name}")
                
            except Exception as e:
                QMessageBox.critical(self, "Save Error", f"Could not save project: {e}")
    
    def load_robot(self):
        """Load a robot from URDF file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Robot URDF", "", "URDF Files (*.urdf *.xacro)"
        )
        
        if file_path:
            try:
                self.current_robot = self.serializer.import_robot_urdf(file_path)
                
                # Load in viewer
                self.viewer.load_robot(self.current_robot)
                self.joint_controls.set_robot_model(self.current_robot)
                
                # Update status
                robot_info = self.current_robot.get_robot_info()
                self.status_panel.update_robot_info(robot_info)
                
                self._update_status(f"Robot loaded: {Path(file_path).name}")
                
            except Exception as e:
                QMessageBox.critical(self, "Load Error", f"Could not load robot: {e}")
    
    def toggle_docks(self):
        """Toggle dock widget visibility."""
        for dock in self.findChildren(QDockWidget):
            dock.setVisible(not dock.isVisible())
    
    def test_forward_kinematics(self):
        """Test forward kinematics functionality."""
        if not self.current_robot or not self.viewer.fk_solver:
            QMessageBox.information(self, "Test", "No robot loaded")
            return
        
        try:
            # Test FK with current joint values
            joint_values = self.current_robot.get_joint_state()
            frame = self.viewer.fk_solver.compute_forward_kinematics(joint_values)
            
            # Get performance stats
            stats = self.viewer.fk_solver.get_performance_stats()
            
            message = f"Forward Kinematics Test:\n"
            message += f"End-effector position: ({frame.point.x:.3f}, {frame.point.y:.3f}, {frame.point.z:.3f})\n"
            message += f"Computation time: {stats['last_computation_time']*1000:.2f} ms\n"
            message += f"Meets target: {'Yes' if stats['meets_target'] else 'No'}"
            
            QMessageBox.information(self, "FK Test Results", message)
            
        except Exception as e:
            QMessageBox.critical(self, "Test Error", f"FK test failed: {e}")
    
    def run_performance_test(self):
        """Run performance benchmark."""
        if not self.current_robot or not self.viewer.fk_solver:
            QMessageBox.information(self, "Test", "No robot loaded")
            return
        
        try:
            # Run performance test
            import time
            
            joint_values = self.current_robot.get_joint_state()
            times = []
            
            # Run multiple iterations
            for _ in range(100):
                start = time.time()
                self.viewer.fk_solver.compute_forward_kinematics(joint_values)
                times.append(time.time() - start)
            
            avg_time = sum(times) / len(times)
            max_time = max(times)
            min_time = min(times)
            
            message = f"Performance Benchmark (100 iterations):\n"
            message += f"Average time: {avg_time*1000:.3f} ms\n"
            message += f"Min time: {min_time*1000:.3f} ms\n"
            message += f"Max time: {max_time*1000:.3f} ms\n"
            message += f"Target: 1.0 ms\n"
            message += f"Meets target: {'Yes' if avg_time <= 0.001 else 'No'}"
            
            QMessageBox.information(self, "Performance Results", message)
            
        except Exception as e:
            QMessageBox.critical(self, "Test Error", f"Performance test failed: {e}")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Project Chimera",
            """
            <h3>Project Chimera v2.0.0</h3>
            <p>AI-Native Robotic Additive Manufacturing Platform</p>
            <p>Following 8090 Software Factory Methodology</p>
            <p>Current Phase: Foundation MVP (Iterations 1-3)</p>
            <p>Framework: COMPAS + PyVista + PySide6</p>
            <p>GitHub: <a href='https://github.com/rushikeshjadhav-pixel/chimera'>rushikeshjadhav-pixel/chimera</a></p>
            """
        )
    
    def _update_iteration_display(self):
        """Update iteration and phase display in status bar."""
        self.iteration_label.setText(f"Iteration {self.project_state.current_iteration}")
        self.phase_label.setText(f"Phase {self.project_state.current_phase}")


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Project Chimera")
    app.setApplicationVersion("2.0.0")
    
    # Create and show main window
    window = ChimeraMainWindow()
    window.show()
    
    # Start event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
