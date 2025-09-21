"""
Serialization utilities for Project Chimera - Iteration 1

Implements FR1.4: Serialize/deserialize project data to JSON
"""

from __future__ import annotations
from typing import Dict, Any, Union, Optional
import json
import zipfile
from pathlib import Path
import time

from .data_models import ProjectState, ChimeraRobotModel, GeometryData
from .robot_model import RobotModel


class ProjectSerializer:
    """
    Handles serialization and deserialization of Chimera projects.
    
    Supports saving and loading complete project states including
    robot models, geometry data, and project metadata.
    """
    
    def __init__(self):
        self.project_extension = '.chimera'
        self.version = '2.0.0'
    
    def save_project(self, 
                    project_state: ProjectState,
                    robot_models: Dict[str, Union[ChimeraRobotModel, RobotModel]],
                    geometry_data: Optional[GeometryData] = None,
                    filepath: Union[str, Path] = None) -> str:
        """
        Save a complete Chimera project to file.
        
        Args:
            project_state: Current project state
            robot_models: Dictionary of robot models
            geometry_data: Optional geometry data
            filepath: Path to save the project (optional)
            
        Returns:
            Path to saved project file
        """
        if filepath is None:
            timestamp = int(time.time())
            filepath = f"chimera_project_{timestamp}{self.project_extension}"
        
        filepath = Path(filepath)
        
        # Prepare project data
        project_data = {
            'version': self.version,
            'created_at': time.time(),
            'project_state': project_state.data,
            'robot_models': {
                name: model.data for name, model in robot_models.items()
            },
            'geometry_data': geometry_data.data if geometry_data else {}
        }
        
        # Save as ZIP archive
        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Save main project data
            zip_file.writestr(
                'project.json',
                json.dumps(project_data, indent=2, default=str)
            )
            
            # Save any additional files (future extension)
            zip_file.writestr(
                'metadata.json',
                json.dumps({
                    'version': self.version,
                    'created_at': project_data['created_at'],
                    'file_count': 1
                }, indent=2)
            )
        
        return str(filepath)
    
    def load_project(self, filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Load a complete Chimera project from file.
        
        Args:
            filepath: Path to project file
            
        Returns:
            Dictionary containing loaded project data
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Project file not found: {filepath}")
        
        if filepath.suffix != self.project_extension:
            raise ValueError(f"Invalid project file extension: {filepath.suffix}")
        
        with zipfile.ZipFile(filepath, 'r') as zip_file:
            # Load main project data
            project_json = zip_file.read('project.json')
            project_data = json.loads(project_json.decode('utf-8'))
            
            # Verify version compatibility
            if project_data.get('version') != self.version:
                print(f"Warning: Project version {project_data.get('version')} "
                      f"may not be compatible with current version {self.version}")
        
        return project_data
    
    def restore_project_state(self, project_data: Dict[str, Any]) -> ProjectState:
        """Restore ProjectState from loaded data."""
        state = ProjectState()
        state.data = project_data['project_state']
        return state
    
    def restore_robot_models(self, project_data: Dict[str, Any]) -> Dict[str, RobotModel]:
        """Restore robot models from loaded data."""
        robot_models = {}
        
        for name, model_data in project_data.get('robot_models', {}).items():
            robot = RobotModel()
            robot.data = model_data
            robot_models[name] = robot
        
        return robot_models
    
    def restore_geometry_data(self, project_data: Dict[str, Any]) -> GeometryData:
        """Restore geometry data from loaded data."""
        geometry = GeometryData()
        geometry_data = project_data.get('geometry_data', {})
        if geometry_data:
            geometry.data = geometry_data
        return geometry
    
    def export_robot_urdf(self, robot_model: Union[ChimeraRobotModel, RobotModel], 
                         filepath: Union[str, Path]) -> str:
        """
        Export robot model to URDF file.
        
        Args:
            robot_model: Robot model to export
            filepath: Path to save URDF file
            
        Returns:
            Path to saved URDF file
        """
        if not robot_model._compas_robot:
            raise ValueError("No robot model loaded")
        
        filepath = Path(filepath)
        urdf_string = robot_model._compas_robot.to_urdf_string()
        
        with open(filepath, 'w') as f:
            f.write(urdf_string)
        
        return str(filepath)
    
    def import_robot_urdf(self, filepath: Union[str, Path]) -> RobotModel:
        """
        Import robot model from URDF file.
        
        Args:
            filepath: Path to URDF file
            
        Returns:
            Loaded robot model
        """
        robot = RobotModel()
        robot.load_urdf(filepath)
        return robot
    
    def export_project_summary(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Export a summary of the project data.
        
        Args:
            project_data: Loaded project data
            
        Returns:
            Project summary dictionary
        """
        project_state = project_data.get('project_state', {})
        robot_models = project_data.get('robot_models', {})
        
        summary = {
            'version': project_data.get('version', 'unknown'),
            'created_at': project_data.get('created_at', 0),
            'current_iteration': project_state.get('current_iteration', 1),
            'current_phase': project_state.get('current_phase', 1),
            'completed_modules': project_state.get('completed_modules', []),
            'num_robot_models': len(robot_models),
            'robot_names': list(robot_models.keys()),
            'technical_decisions': project_state.get('technical_decisions', {}),
            'performance_targets': project_state.get('performance_targets', {})
        }
        
        return summary
    
    def validate_project_file(self, filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Validate a project file.
        
        Args:
            filepath: Path to project file
            
        Returns:
            Validation results
        """
        results = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        try:
            filepath = Path(filepath)
            
            # Check file exists
            if not filepath.exists():
                results['valid'] = False
                results['errors'].append("File does not exist")
                return results
            
            # Check file extension
            if filepath.suffix != self.project_extension:
                results['valid'] = False
                results['errors'].append(f"Invalid file extension: {filepath.suffix}")
                return results
            
            # Try to load project
            project_data = self.load_project(filepath)
            
            # Check required fields
            required_fields = ['version', 'project_state', 'robot_models']
            for field in required_fields:
                if field not in project_data:
                    results['valid'] = False
                    results['errors'].append(f"Missing required field: {field}")
            
            # Check version compatibility
            if project_data.get('version') != self.version:
                results['warnings'].append(
                    f"Version mismatch: {project_data.get('version')} vs {self.version}"
                )
            
        except Exception as e:
            results['valid'] = False
            results['errors'].append(f"Error loading project: {str(e)}")
        
        return results

