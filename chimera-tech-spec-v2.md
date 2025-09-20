# Project Chimera - Technical Specification v2.0 (8090-Aligned)

## Document Context
- **Version**: 2.0.0  
- **Methodology**: 8090 Software Factory  
- **Base Framework**: COMPAS (https://github.com/compas-dev/compas)
- **Iteration Structure**: 20 iterations across 8 phases
- **Last Updated**: August 2025

## Core Architecture

### Project Structure (8090-Compliant)
```
chimera-project/
├── 00-context/
│   ├── system-prompts/        # Agent configurations
│   ├── memory/                # Project state, decisions
│   └── knowledge-base/        # COMPAS patterns, conventions
├── 01-requirements/
│   ├── master-prd.md         # Living PRD document
│   └── iteration-prds/       # Per-iteration requirements
├── 02-engineering/
│   ├── architecture.md       # System design
│   └── api-specifications/  # Module interfaces
├── 03-work-orders/
│   ├── active/              # Current iteration tasks
│   └── completed/           # Historical work orders
├── 04-implementation/
│   ├── src/
│   │   └── chimera/
│   │       ├── core/           # Phase 1: Foundation (I1-I3)
│   │       ├── geometry/       # Phase 2: Processing (I4-I6)
│   │       ├── kinematics/     # Phase 3: Robot (I7-I10)
│   │       ├── planning/       # Phase 4: Path (I11-I13)
│   │       ├── simulation/     # Phase 5: Sim (I14-I15)
│   │       ├── drivers/        # Phase 6: Drivers (I16-I17)
│   │       └── ui/            # Phase 7: UI (I18-I19)
│   └── tests/
└── 05-validation/
    ├── test-reports/
    └── performance-metrics/
```

### Source Code Organization
```
chimera/
├── core/                    # Iterations 1-3
│   ├── __init__.py
│   ├── data_models.py      # I1: COMPAS-based structures
│   ├── robot_model.py      # I1: URDF loading
│   ├── visualization.py    # I2: PyVista integration
│   ├── forward_kinematics.py # I3: FK solver
│   └── serialization.py    # I1: JSON/project files
├── geometry/                # Iterations 4-6
│   ├── __init__.py
│   ├── step_import.py      # I4: STEP/BREP via compas_occ
│   ├── mesh_processing.py  # I5: Decimation, analysis
│   └── collision.py        # I6: FCL integration
├── kinematics/             # Iterations 7-10
│   ├── __init__.py
│   ├── analytical_ik.py    # I7: Closed-form IK
│   ├── numerical_ik.py     # I8: BFGS optimization
│   ├── workspace.py        # I9: Workspace analysis
│   └── trajectory.py       # I10: Path parameterization
├── planning/               # Iterations 11-13
│   ├── __init__.py
│   ├── slicer_interface.py # I11: CuraEngine/PrusaSlicer
│   ├── motion_planner.py   # I12: OMPL integration
│   └── optimizer.py        # I13: Path smoothing
├── simulation/             # Iterations 14-15
│   ├── __init__.py
│   ├── physics_engine.py   # I14: PyBullet integration
│   └── realtime_viz.py     # I15: Synchronized display
├── drivers/                # Iterations 16-17
│   ├── __init__.py
│   ├── base_driver.py      # I16: Abstract interface
│   ├── abb/
│   │   └── egm_driver.py   # I16: ABB RAPID/EGM
│   ├── kuka/
│   │   └── rsi_driver.py   # I16: KUKA KRL/RSI
│   ├── ur/
│   │   └── rtde_driver.py  # I16: UR Script
│   └── multi_robot.py      # I17: Coordination
└── ui/                     # Iterations 18-19
    ├── __init__.py
    ├── main_window.py       # I18: PySide6 interface
    └── advanced_widgets.py  # I19: Parameter editor
```

## Phase 1: Foundation MVP (Iterations 1-3)

### Iteration 1: Core Data Structures (FR1.1-1.5)

```python
# chimera/core/data_models.py
from __future__ import annotations
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import numpy as np
from compas.geometry import Frame, Transformation
from compas.data import Data
from compas.robots import RobotModel as CompasRobot

@dataclass
class ProjectState(Data):
    """Persistent project state for 8090 workflow."""
    
    current_iteration: int = 1
    completed_modules: List[str] = field(default_factory=list)
    technical_decisions: Dict[str, Any] = field(default_factory=dict)
    validation_results: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def data(self):
        return {
            'current_iteration': self.current_iteration,
            'completed_modules': self.completed_modules,
            'technical_decisions': self.technical_decisions,
            'validation_results': self.validation_results
        }
    
    @data.setter
    def data(self, data):
        self.current_iteration = data.get('current_iteration', 1)
        self.completed_modules = data.get('completed_modules', [])
        self.technical_decisions = data.get('technical_decisions', {})
        self.validation_results = data.get('validation_results', {})

class ChimeraRobotModel(Data):
    """Robot model wrapper extending COMPAS robot."""
    
    def __init__(self, urdf_path: str):
        super().__init__()
        self._compas_robot = CompasRobot.from_urdf_file(urdf_path)
        self._tcp_frame = Frame.worldXY()
        self._joint_states = [0.0] * len(self._compas_robot.get_configurable_joints())
        
    def load_urdf(self, filepath: str) -> bool:
        """FR1.1: Load and parse URDF robot description files."""
        try:
            self._compas_robot = CompasRobot.from_urdf_file(filepath)
            return True
        except Exception as e:
            raise ValueError(f"Failed to load URDF: {e}")
    
    def get_kinematic_chain(self) -> List[Frame]:
        """FR1.2: Represent robot kinematic chains using COMPAS."""
        frames = []
        for joint in self._compas_robot.get_configurable_joints():
            frames.append(joint.origin)
        return frames
    
    def update_joint_state(self, joint_values: List[float]):
        """FR1.5: Maintain 6-DOF joint configuration states."""
        if len(joint_values) != len(self._joint_states):
            raise ValueError(f"Expected {len(self._joint_states)} joints")
        self._joint_states = joint_values
        
    @property
    def data(self):
        """FR1.4: Serialize/deserialize project data to JSON."""
        return {
            'urdf_string': self._compas_robot.to_urdf_string(),
            'tcp_frame': self._tcp_frame.data,
            'joint_states': self._joint_states
        }
```

### Iteration 2: Basic Visualization (FR2.1-2.5)

```python
# chimera/core/visualization.py
import numpy as np
import pyvista as pv
from pyvistaqt import QtInteractor
from PySide6.QtWidgets import QWidget
from compas.datastructures import Mesh
from typing import Optional

class ChimeraViewer(QWidget):
    """FR2.1-2.5: PyVista-based 3D visualization."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.plotter = QtInteractor(self)
        self._setup_viewport()
        self.robot_actors = {}
        self.frame_actors = {}
        
    def _setup_viewport(self):
        """FR2.2: Interactive camera controls."""
        self.plotter.enable_anti_aliasing()
        self.plotter.add_axes()
        self.plotter.show_grid()
        
        # FR2.5: Basic lighting and materials
        light = pv.Light(position=(1000, 1000, 1000))
        self.plotter.add_light(light)
        
    def render_robot(self, robot_model: ChimeraRobotModel):
        """FR2.1: Render 3D robot models in OpenGL viewport."""
        self.plotter.clear()
        
        for i, link in enumerate(robot_model._compas_robot.links):
            if link.visual:
                # Convert COMPAS mesh to PyVista
                mesh = self._compas_to_pyvista(link.visual.geometry)
                if mesh:
                    actor = self.plotter.add_mesh(
                        mesh,
                        name=f"link_{link.name}",
                        color='gray',
                        metallic=0.8,
                        roughness=0.2
                    )
                    self.robot_actors[link.name] = actor
    
    def display_frames(self, frames: List[Frame]):
        """FR2.3: Display coordinate frames and joint axes."""
        for i, frame in enumerate(frames):
            arrow_x = pv.Arrow(
                start=frame.point,
                direction=frame.xaxis.scaled(50),
                shaft_radius=1,
                tip_radius=3
            )
            self.plotter.add_mesh(arrow_x, color='red')
            
    def update_joint_positions(self, joint_values: List[float]):
        """FR2.4: Real-time joint position updates."""
        # Update robot configuration
        # Target: 60 FPS rendering
        pass
        
    def _compas_to_pyvista(self, compas_mesh: Mesh) -> Optional[pv.PolyData]:
        """Convert COMPAS mesh to PyVista format."""
        if not compas_mesh:
            return None
        vertices = np.array([compas_mesh.vertex_coordinates(v) 
                           for v in compas_mesh.vertices()])
        faces = []
        for f in compas_mesh.faces():
            face_verts = compas_mesh.face_vertices(f)
            faces.append([len(face_verts)] + face_verts)
        return pv.PolyData(vertices, np.hstack(faces))
```

### Iteration 3: Simple Forward Kinematics (FR3.1-3.5)

```python
# chimera/core/forward_kinematics.py
import numpy as np
from compas.geometry import Frame, Transformation
from typing import List, Optional

class ForwardKinematics:
    """FR3.1-3.5: Forward kinematics implementation."""
    
    def __init__(self, robot_model: ChimeraRobotModel):
        self.robot = robot_model
        self.transformations = []
        
    def compute_forward_kinematics(self, joint_values: List[float]) -> Frame:
        """FR3.1: Compute end-effector pose from joint angles."""
        configuration = self.robot._compas_robot.zero_configuration()
        
        # Update joint values
        for i, joint in enumerate(self.robot._compas_robot.get_configurable_joints()):
            configuration.joint_values[joint.name] = joint_values[i]
        
        # Calculate forward kinematics
        frame = self.robot._compas_robot.forward_kinematics(configuration)
        
        # FR3.3: Apply TCP offset
        tcp_transform = Transformation.from_frame(self.robot._tcp_frame)
        final_frame = frame.transformed(tcp_transform)
        
        return final_frame
    
    def get_link_frames(self, joint_values: List[float]) -> List[Frame]:
        """FR3.4: Visualize kinematic chain updates."""
        frames = []
        configuration = self.robot._compas_robot.zero_configuration()
        
        for i, joint in enumerate(self.robot._compas_robot.get_configurable_joints()):
            configuration.joint_values[joint.name] = joint_values[i]
            
        # Get transformation for each link
        for link in self.robot._compas_robot.links:
            frame = self.robot._compas_robot.forward_kinematics(
                configuration, 
                link_name=link.name
            )
            frames.append(frame)
            
        return frames
    
    def export_transformation_matrices(self) -> List[np.ndarray]:
        """FR3.5: Export transformation matrices."""
        matrices = []
        for transform in self.transformations:
            matrices.append(np.array(transform.matrix))
        return matrices
```

## Phase 2: Geometry Processing (Iterations 4-6)

### Iteration 4: STEP/BREP Import (FR4.1-4.5)

```python
# chimera/geometry/step_import.py
from pathlib import Path
from compas_occ.brep import BRep
from compas_occ.geometry import OCCNurbsSurface
from compas.datastructures import Mesh
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone
import time

class STEPImporter:
    """FR4.1-4.5: STEP file import and processing."""
    
    def __init__(self):
        self.reader = STEPControl_Reader()
        self.assembly_structure = {}
        
    def parse_step_file(self, filepath: Path) -> BRep:
        """FR4.1: Parse STEP AP203/AP214 formats."""
        start_time = time.time()
        
        status = self.reader.ReadFile(str(filepath))
        if status != IFSelect_RetDone:
            raise ValueError(f"Failed to read STEP file: {filepath}")
        
        # FR4.2: Extract boundary representation
        self.reader.TransferRoots()
        shape = self.reader.OneShape()
        
        brep = BRep()
        brep.shape = shape
        
        # FR4.5: Detect and report geometry errors
        brep.heal()
        
        load_time = time.time() - start_time
        if load_time > 5.0:  # Acceptance criteria: < 5 seconds for 10MB
            print(f"Warning: Load time {load_time:.2f}s exceeds target")
            
        return brep
    
    def tessellate_to_mesh(self, brep: BRep, chord_tolerance: float = 0.1) -> Mesh:
        """FR4.3: Tessellate NURBS surfaces to meshes."""
        brep.make_mesh(linear_deflection=chord_tolerance)
        
        vertices = []
        faces = []
        
        for vertex in brep.vertices():
            vertices.append(vertex.point)
            
        for face in brep.faces():
            faces.append(face.polygon)
            
        return Mesh.from_vertices_and_faces(vertices, faces)
    
    def extract_assembly_structure(self, brep: BRep) -> dict:
        """FR4.4: Preserve assembly structure and names."""
        # Parse assembly hierarchy
        self.assembly_structure = {
            'root': [],
            'components': {}
        }
        
        # Extract component names and relationships
        for i, solid in enumerate(brep.solids()):
            component_name = f"component_{i}"
            self.assembly_structure['components'][component_name] = {
                'solid': solid,
                'children': []
            }
            
        return self.assembly_structure
```

### Iteration 5: Mesh Processing (FR5.1-5.5)

```python
# chimera/geometry/mesh_processing.py
import numpy as np
from compas.datastructures import Mesh
from compas.geometry import Vector, Point, distance_point_point
from scipy.spatial import KDTree
from typing import List, Tuple

class MeshProcessor:
    """FR5.1-5.5: Advanced mesh processing operations."""
    
    def __init__(self):
        self.original_mesh = None
        self.processed_mesh = None
        
    def decimate_mesh(self, mesh: Mesh, target_vertices: int) -> Mesh:
        """FR5.1: Decimate high-resolution meshes."""
        import trimesh
        
        # Convert COMPAS to trimesh
        vertices = np.array([mesh.vertex_coordinates(v) for v in mesh.vertices()])
        faces = np.array([mesh.face_vertices(f) for f in mesh.faces()])
        
        tri_mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Quadric decimation
        simplified = tri_mesh.simplify_quadric_decimation(target_vertices)
        
        # Validate Hausdorff distance < 0.1mm
        hausdorff = trimesh.proximity.hausdorff_distance(tri_mesh, simplified)
        if hausdorff > 0.1:
            print(f"Warning: Hausdorff distance {hausdorff:.3f}mm exceeds tolerance")
        
        # Convert back to COMPAS
        return Mesh.from_vertices_and_faces(
            simplified.vertices.tolist(),
            simplified.faces.tolist()
        )
    
    def compute_surface_properties(self, mesh: Mesh) -> dict:
        """FR5.2: Compute surface normals and curvature."""
        properties = {
            'normals': [],
            'curvatures': []
        }
        
        for vertex in mesh.vertices():
            # Compute vertex normal
            normal = mesh.vertex_normal(vertex)
            properties['normals'].append(normal)
            
            # Compute Gaussian curvature
            neighbors = mesh.vertex_neighbors(vertex)
            if len(neighbors) >= 3:
                # Simplified curvature calculation
                curvature = self._compute_gaussian_curvature(mesh, vertex, neighbors)
                properties['curvatures'].append(curvature)
                
        return properties
    
    def detect_overhangs(self, mesh: Mesh, critical_angle: float = 45.0) -> List[int]:
        """FR5.3: Detect overhangs requiring support."""
        build_direction = Vector(0, 0, 1)
        overhang_faces = []
        critical_cos = np.cos(np.radians(90 - critical_angle))
        
        for face in mesh.faces():
            normal = mesh.face_normal(face)
            cos_angle = normal.dot(build_direction)
            
            if cos_angle < critical_cos:
                overhang_faces.append(face)
                
        # Acceptance: > 95% detection accuracy
        return overhang_faces
    
    def slice_at_planes(self, mesh: Mesh, z_heights: List[float]) -> List[List[Point]]:
        """FR5.4: Slice mesh at arbitrary planes."""
        slices = []
        
        for z in z_heights:
            contour = mesh.slice_with_plane(
                Point(0, 0, z),
                Vector(0, 0, 1)
            )
            if contour:
                slices.append(contour)
                
        # Performance: > 100 layers/second
        return slices
    
    def heal_mesh_defects(self, mesh: Mesh) -> Mesh:
        """FR5.5: Heal mesh defects (holes, non-manifold)."""
        # Fill holes
        mesh.fill_holes()
        
        # Remove duplicate vertices
        mesh.remove_duplicate_vertices()
        
        # Fix non-manifold edges
        mesh.unify_cycles()
        
        return mesh
```

### Iteration 6: Collision Detection Foundation (FR6.1-6.5)

```python
# chimera/geometry/collision.py
import fcl
import numpy as np
from compas.datastructures import Mesh
from typing import List, Tuple, Optional

class CollisionDetector:
    """FR6.1-6.5: Collision detection system."""
    
    def __init__(self):
        self.broad_phase_manager = fcl.DynamicAABBTreeCollisionManager()
        self.collision_objects = {}
        self.primitives = {}
        
    def generate_collision_primitives(self, mesh: Mesh, name: str):
        """FR6.1: Generate collision primitives (OBB, spheres)."""
        vertices = np.array([mesh.vertex_coordinates(v) for v in mesh.vertices()])
        
        # Create oriented bounding box
        obb = self._compute_obb(vertices)
        self.primitives[name] = {'obb': obb}
        
        # Create FCL mesh
        triangles = np.array([mesh.face_vertices(f) for f in mesh.faces()])
        fcl_mesh = fcl.BVHModel()
        fcl_mesh.beginModel(len(vertices), len(triangles))
        fcl_mesh.addSubModel(vertices, triangles)
        fcl_mesh.endModel()
        
        # Create collision object
        obj = fcl.CollisionObject(fcl_mesh)
        self.collision_objects[name] = obj
        
    def build_acceleration_structure(self):
        """FR6.2: Build spatial acceleration structures."""
        self.broad_phase_manager.clear()
        for obj in self.collision_objects.values():
            self.broad_phase_manager.registerObject(obj)
        self.broad_phase_manager.setup()
        
    def broad_phase_detection(self) -> List[Tuple[str, str]]:
        """FR6.3: Broad-phase collision detection."""
        self.broad_phase_manager.update()
        
        potential_collisions = []
        
        def callback(o1, o2):
            name1 = self._get_object_name(o1)
            name2 = self._get_object_name(o2)
            if name1 and name2:
                potential_collisions.append((name1, name2))
            return False
        
        self.broad_phase_manager.collide(callback)
        return potential_collisions
    
    def narrow_phase_gjk(self, obj1_name: str, obj2_name: str) -> bool:
        """FR6.4: Narrow-phase GJK algorithm."""
        obj1 = self.collision_objects[obj1_name]
        obj2 = self.collision_objects[obj2_name]
        
        request = fcl.CollisionRequest()
        result = fcl.CollisionResult()
        
        fcl.collide(obj1, obj2, request, result)
        return result.is_collision()
    
    def compute_distance(self, obj1_name: str, obj2_name: str) -> float:
        """FR6.5: Distance queries and penetration depth."""
        obj1 = self.collision_objects[obj1_name]
        obj2 = self.collision_objects[obj2_name]
        
        request = fcl.DistanceRequest()
        result = fcl.DistanceResult()
        
        fcl.distance(obj1, obj2, request, result)
        return result.min_distance
```

## Phase 3: Robot Kinematics (Iterations 7-10)

### Iteration 7: Analytical IK for 6-DOF Robots (FR7.1-7.5)

```python
# chimera/kinematics/analytical_ik.py
import numpy as np
from typing import List, Optional, Tuple
from compas.geometry import Frame

class AnalyticalIKSolver:
    """FR7.1-7.5: Closed-form IK for standard 6-DOF robots."""
    
    def __init__(self, robot_model: ChimeraRobotModel):
        self.robot = robot_model
        self.dh_params = self._extract_dh_parameters()
        
    def solve_ik(self, target_frame: Frame) -> List[List[float]]:
        """FR7.1: Implement closed-form IK for common configurations."""
        # Example for 6-DOF robot with spherical wrist
        solutions = []
        
        # Extract position and orientation
        p = np.array(target_frame.point)
        R = np.array(target_frame.rotation.matrix)
        
        # Solve for first 3 joints (position)
        theta1_options = self._solve_theta1(p)
        
        for theta1 in theta1_options:
            theta2_options = self._solve_theta2(p, theta1)
            
            for theta2 in theta2_options:
                theta3 = self._solve_theta3(p, theta1, theta2)
                
                # Solve for last 3 joints (orientation)
                wrist_solutions = self._solve_wrist(R, theta1, theta2, theta3)
                
                for theta4, theta5, theta6 in wrist_solutions:
                    solution = [theta1, theta2, theta3, theta4, theta5, theta6]
                    
                    # FR7.3: Apply joint limit constraints
                    if self._check_joint_limits(solution):
                        solutions.append(solution)
        
        # FR7.2: Handle multiple IK solutions (up to 8 for 6-DOF)
        return solutions[:8]
    
    def select_optimal_solution(self, solutions: List[List[float]], 
                              current_config: List[float]) -> Optional[List[float]]:
        """FR7.4: Select optimal solution based on criteria."""
        if not solutions:
            return None
            
        # Minimize joint motion from current configuration
        min_distance = float('inf')
        best_solution = None
        
        for solution in solutions:
            distance = np.linalg.norm(np.array(solution) - np.array(current_config))
            if distance < min_distance:
                min_distance = distance
                best_solution = solution
                
        return best_solution
    
    def detect_singularities(self, configuration: List[float]) -> List[str]:
        """FR7.5: Detect and report singularities."""
        singularities = []
        threshold = 0.01
        
        # Wrist singularity (axes 4 and 6 aligned)
        if abs(configuration[4]) < threshold:
            singularities.append("wrist")
            
        # Elbow singularity (arm fully extended)
        if self._check_elbow_singularity(configuration):
            singularities.append("elbow")
            
        # Shoulder singularity (wrist center on axis 1)
        if self._check_shoulder_singularity(configuration):
            singularities.append("shoulder")
            
        return singularities
```

### Iteration 8: Numerical IK with Constraints (FR8.1-8.5)

```python
# chimera/kinematics/numerical_ik.py
import numpy as np
from scipy.optimize import minimize, Bounds
from typing import List, Optional, Dict

class NumericalIKSolver:
    """FR8.1-8.5: BFGS-based optimization IK solver."""
    
    def __init__(self, robot_model: ChimeraRobotModel):
        self.robot = robot_model
        self.constraints = []
        
    def solve_with_constraints(self, 
                              target_frame: Frame,
                              start_config: Optional[List[float]] = None,
                              constraints: Optional[Dict] = None) -> Optional[List[float]]:
        """FR8.1: BFGS-based optimization solver."""
        if start_config is None:
            start_config = [0.0] * len(self.robot._joint_states)
            
        # FR8.3: Task-space constraints
        self.constraints = constraints or {}
        
        def objective(q):
            """Minimize pose error."""
            current_frame = self.robot.compute_forward_kinematics(q)
            
            # Position error
            pos_error = np.linalg.norm(
                np.array(target_frame.point) - np.array(current_frame.point)
            )
            
            # Orientation error
            quat_target = target_frame.quaternion
            quat_current = current_frame.quaternion
            orient_error = 1 - abs(np.dot(quat_target, quat_current))
            
            # FR8.4: Collision avoidance constraints
            collision_penalty = self._compute_collision_penalty(q)
            
            return pos_error + 10 * orient_error + 100 * collision_penalty
        
        # Joint limits
        bounds = Bounds(
            [j.limit.lower for j in self.robot._compas_robot.joints],
            [j.limit.upper for j in self.robot._compas_robot.joints]
        )
        
        # Solve
        result = minimize(
            objective,
            start_config,
            method='L-BFGS-B',
            bounds=bounds,
            options={'maxiter': 1000, 'ftol': 1e-6}
        )
        
        # FR8.5: Convergence detection and failure handling
        if result.fun < 0.001:  # 0.1mm/0.1° tolerance
            return result.x.tolist()
        
        # Fallback to analytical if available
        if hasattr(self, 'analytical_solver'):
            return self.analytical_solver.solve_ik(target_frame)
            
        return None
    
    def compute_jacobian(self, configuration: List[float]) -> np.ndarray:
        """FR8.2: Jacobian computation and pseudo-inverse."""
        eps = 1e-6
        n_joints = len(configuration)
        
        # Get current end-effector pose
        fk_base = self.robot.compute_forward_kinematics(configuration)
        p_base = np.array(fk_base.point)
        
        J = np.zeros((6, n_joints))
        
        for i in range(n_joints):
            # Numerical differentiation
            config_plus = configuration.copy()
            config_plus[i] += eps
            
            fk_plus = self.robot.compute_forward_kinematics(config_plus)
            p_plus = np.array(fk_plus.point)
            
            # Position Jacobian
            J[:3, i] = (p_plus - p_base) / eps
            
            # Orientation Jacobian (using axis-angle)
            # ... implementation
            
        return J
```

### Iterations 9-10: Workspace Analysis and Trajectory Generation

```python
# chimera/kinematics/workspace.py (Iteration 9)
class WorkspaceAnalyzer:
    """FR9.1-9.5: Robot workspace analysis."""
    
    def compute_reachable_workspace(self, resolution: float = 50.0) -> np.ndarray:
        """FR9.1: Compute reachable workspace volume."""
        # Monte Carlo sampling approach
        # ... implementation
        pass

# chimera/kinematics/trajectory.py (Iteration 10)
class TrajectoryGenerator:
    """FR10.1-10.5: Trajectory generation with velocity profiles."""
    
    def generate_trajectory(self, waypoints: List[Frame], 
                          vel_max: float, acc_max: float) -> List[List[float]]:
        """FR10.3: Trapezoidal velocity profiles."""
        # ... implementation
        pass
```

## Phase 4-8: Remaining Iterations

Due to length constraints, the remaining phases follow the same pattern:

### Phase 4: Path Planning (I11-13)
- Slicing engine integration with CuraEngine/PrusaSlicer
- OMPL motion planning integration
- Path optimization algorithms

### Phase 5: Simulation (I14-15)
- PyBullet physics engine
- Real-time synchronized visualization

### Phase 6: Robot Drivers (I16-17)
- ABB EGM, KUKA RSI, UR RTDE implementations
- Multi-robot coordination protocols

### Phase 7: UI Development (I18-19)
- PySide6 main interface
- Advanced parameter editors

### Phase 8: Integration (I20)
- End-to-end system validation
- Performance optimization

## Testing Strategy (Per Iteration)

```python
# tests/test_iteration_1.py
import pytest
from chimera.core.data_models import ChimeraRobotModel

class TestIteration1:
    """Validation for Iteration 1: Core Data Structures."""
    
    def test_fr1_1_urdf_loading(self):
        """FR1.1: Load and parse URDF files."""
        robot = ChimeraRobotModel("fixtures/ur5.urdf")
        assert robot._compas_robot is not None
        
    def test_fr1_2_kinematic_chain(self):
        """FR1.2: Represent kinematic chains."""
        robot = ChimeraRobotModel("fixtures/ur5.urdf")
        chain = robot.get_kinematic_chain()
        assert len(chain) == 6  # UR5 has 6 joints
        
    def test_fr1_4_serialization(self):
        """FR1.4: JSON serialization."""
        robot = ChimeraRobotModel("fixtures/ur5.urdf")
        data = robot.data
        restored = ChimeraRobotModel.from_data(data)
        assert restored._joint_states == robot._joint_states
        
    def test_memory_constraint(self):
        """Acceptance: Memory usage < 100MB."""
        import psutil
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024
        
        robots = []
        for _ in range(3):  # Load 3 robots
            robots.append(ChimeraRobotModel("fixtures/ur5.urdf"))
            
        final_memory = process.memory_info().rss / 1024 / 1024
        assert (final_memory - initial_memory) < 100
```

## Performance Benchmarks

```python
# benchmarks/performance_targets.py
PERFORMANCE_TARGETS = {
    'iteration_1': {
        'urdf_load_time': 1.0,  # seconds
        'memory_usage': 100,    # MB
    },
    'iteration_2': {
        'render_fps': 60,
        'interaction_latency': 0.016,  # seconds
    },
    'iteration_3': {
        'fk_computation': 0.001,  # seconds
        'accuracy': 0.01,  # mm
    },
    'iteration_4': {
        'step_load_10mb': 5.0,  # seconds
    },
    'iteration_5': {
        'slice_performance': 100,  # layers/second
        'overhang_accuracy': 0.95,  # 95%
    },
    'iteration_7': {
        'ik_solve_time': 0.001,  # seconds
    },
    'iteration_12': {
        'planning_time': 5.0,  # seconds
        'success_rate': 0.9,  # 90%
    }
}
```

## Continuous Integration Configuration

```yaml
# .github/workflows/chimera-ci.yml
name: Chimera 8090 Validation

on:
  push:
    branches: [main, iteration-*]

jobs:
  validate-iteration:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Determine current iteration
        run: |
          ITERATION=$(cat 00-context/memory/project-state.json | jq .current_iteration)
          echo "CURRENT_ITERATION=$ITERATION" >> $GITHUB_ENV
          
      - name: Run iteration tests
        run: |
          pytest tests/test_iteration_${{ env.CURRENT_ITERATION }}.py -v
          
      - name: Check performance targets
        run: |
          python benchmarks/validate_iteration.py ${{ env.CURRENT_ITERATION }}
          
      - name: Update validation results
        run: |
          python scripts/update_validation_results.py
```

## Conclusion

This updated technical specification aligns with the 8090 Software Factory methodology, organizing the implementation across 20 iterations with clear mapping to the PRD's functional requirements (FR1.1-FR20.5). Each iteration builds upon previous work, with comprehensive testing and validation gates ensuring quality throughout the AI-assisted development process.