# Project Chimera - Master Product Requirements Document
**Version**: 2.0.0  
**Status**: Active Development  
**Methodology**: 8090 Software Factory  
**Last Updated**: August 2025

## 1. Executive Summary

### 1.1 Product Vision
Chimera is an AI-native robotic additive manufacturing (RAM) software platform that enables seamless workflow from CAD models to physical parts through intelligent path planning, simulation, and multi-robot control. The system bridges the gap between design intent and manufacturing execution for complex geometries requiring multi-axis robotic motion.

### 1.2 Core Value Proposition
- **Unified Workflow**: Single platform from geometry import to robot program generation
- **Robot Agnostic**: Support for ABB, KUKA, UR, and other industrial robots
- **AI-Native Development**: Built using 8090 methodology for rapid iteration and validation
- **Real-time Simulation**: Physics-based validation before physical execution
- **Extensible Architecture**: Plugin system for custom path strategies and robot drivers

### 1.3 Success Metrics
- Load and process 50MB STEP files in < 10 seconds
- Generate collision-free toolpaths for 100k vertex meshes in < 5 seconds  
- Simulate 10,000 point trajectories at 30+ FPS
- Support 3+ major robot brands with validated drivers
- Achieve 85%+ automated test coverage

## 2. User Personas and Scenarios

### 2.1 Primary Personas

**Manufacturing Engineer (Maria)**
- Needs to program robots for complex 3D printing tasks
- Currently uses multiple disconnected tools
- Values reliability and simulation accuracy
- Success: Programs validated and deployed in < 1 hour

**Research Scientist (Dr. Chen)**
- Develops novel additive manufacturing processes
- Requires flexibility for experimental path strategies
- Needs detailed process parameter control
- Success: Rapid prototyping of new printing strategies

**Production Operator (James)**
- Executes validated programs on shop floor
- Needs clear visualization and safety validation
- Limited programming expertise
- Success: Safe, one-click program execution

### 2.2 Core User Scenarios

**Scenario 1: Standard Part Production**
1. Import CAD model (STEP/STL)
2. Apply standard slicing strategy
3. Simulate and validate toolpath
4. Generate and deploy robot program

**Scenario 2: Multi-Material Printing**
1. Import assembly with material regions
2. Define per-region process parameters
3. Generate synchronized multi-robot paths
4. Validate collision-free coordination

**Scenario 3: Repair and Modification**
1. Import scanned point cloud data
2. Align with reference CAD model
3. Generate adaptive repair toolpath
4. Simulate material deposition

## 3. Functional Requirements by Iteration

### Phase 1: Foundation MVP (Iterations 1-3)

#### Iteration 1: Core Data Structures
**Requirements:**
- FR1.1: Load and parse URDF robot description files
- FR1.2: Represent robot kinematic chains using COMPAS framework
- FR1.3: Store and manipulate 3D frames and transformations
- FR1.4: Serialize/deserialize project data to JSON
- FR1.5: Maintain 6-DOF joint configuration states

**Acceptance Criteria:**
- Successfully loads UR5, ABB IRB120, KUKA KR6 models
- Round-trip serialization preserves all data
- Memory usage < 100MB for typical robot

#### Iteration 2: Basic Visualization
**Requirements:**
- FR2.1: Render 3D robot models in OpenGL viewport
- FR2.2: Interactive camera controls (pan, zoom, rotate)
- FR2.3: Display coordinate frames and joint axes
- FR2.4: Real-time joint position updates
- FR2.5: Basic lighting and material properties

**Acceptance Criteria:**
- 60 FPS rendering for single robot
- Smooth interaction with mouse/keyboard
- Clear visual distinction between links

#### Iteration 3: Simple Forward Kinematics
**Requirements:**
- FR3.1: Compute end-effector pose from joint angles
- FR3.2: Support revolute and prismatic joints
- FR3.3: Apply tool center point (TCP) offsets
- FR3.4: Visualize kinematic chain updates
- FR3.5: Export transformation matrices

**Acceptance Criteria:**
- FK accuracy < 0.01mm vs analytical solution
- Update rate > 100Hz for 6-DOF robot
- Validates against manufacturer data

### Phase 2: Geometry Processing (Iterations 4-6)

#### Iteration 4: STEP/BREP Import
**Requirements:**
- FR4.1: Parse STEP AP203/AP214 formats
- FR4.2: Extract boundary representation (BREP)
- FR4.3: Tessellate NURBS surfaces to meshes
- FR4.4: Preserve assembly structure and names
- FR4.5: Detect and report geometry errors

**Acceptance Criteria:**
- Loads 10MB STEP file in < 5 seconds
- Tessellation quality control (chord tolerance)
- Handles multi-body assemblies

#### Iteration 5: Mesh Processing
**Requirements:**
- FR5.1: Decimate high-resolution meshes
- FR5.2: Compute surface normals and curvature
- FR5.3: Detect overhangs requiring support
- FR5.4: Slice mesh at arbitrary planes
- FR5.5: Heal mesh defects (holes, non-manifold)

**Acceptance Criteria:**
- Decimation preserves features (Hausdorff distance < 0.1mm)
- Overhang detection accuracy > 95%
- Slicing performance > 100 layers/second

#### Iteration 6: Collision Detection Foundation
**Requirements:**
- FR6.1: Generate collision primitives (OBB, spheres)
- FR6.2: Build spatial acceleration structures
- FR6.3: Broad-phase collision detection
- FR6.4: Narrow-phase GJK algorithm
- FR6.5: Distance queries and penetration depth

**Acceptance Criteria:**
- Detection accuracy 100% for primitives
- Query performance > 1000 checks/second
- Memory overhead < 2x geometry size

### Phase 3: Robot Kinematics (Iterations 7-10)

#### Iteration 7: Analytical IK for 6-DOF Robots
**Requirements:**
- FR7.1: Implement closed-form IK for common configurations
- FR7.2: Handle multiple IK solutions
- FR7.3: Apply joint limit constraints
- FR7.4: Select optimal solution based on criteria
- FR7.5: Detect and report singularities

**Acceptance Criteria:**
- IK solve time < 1ms per pose
- All 8 solutions for typical 6-DOF robot
- Singularity detection with 0.01 threshold

#### Iteration 8: Numerical IK with Constraints
**Requirements:**
- FR8.1: BFGS-based optimization solver
- FR8.2: Jacobian computation and pseudo-inverse
- FR8.3: Task-space constraints (orientation limits)
- FR8.4: Collision avoidance constraints
- FR8.5: Convergence detection and failure handling

**Acceptance Criteria:**
- Convergence rate > 95% for reachable poses
- Constraint satisfaction within 0.1mm/0.1°
- Fallback to analytical when applicable

#### Iteration 9: Workspace Analysis
**Requirements:**
- FR9.1: Compute reachable workspace volume
- FR9.2: Identify dexterous workspace regions
- FR9.3: Manipulability index calculation
- FR9.4: Joint limit visualization
- FR9.5: Optimal base placement suggestions

**Acceptance Criteria:**
- Workspace computation < 30 seconds
- Visualization with density heatmap
- Manipulability accuracy vs analytical

#### Iteration 10: Trajectory Generation
**Requirements:**
- FR10.1: Linear interpolation in joint space
- FR10.2: Cartesian space interpolation
- FR10.3: Trapezoidal velocity profiles
- FR10.4: S-curve acceleration smoothing
- FR10.5: Time-optimal path parameterization

**Acceptance Criteria:**
- Jerk-limited trajectories
- Velocity/acceleration within robot limits
- Synchronization for coordinated motion

### Phase 4: Path Planning Integration (Iterations 11-13)

#### Iteration 11: Slicing Engine Integration
**Requirements:**
- FR11.1: Interface with PrusaSlicer/CuraEngine
- FR11.2: Parse and convert G-code to robot paths
- FR11.3: Layer-based path generation
- FR11.4: Support structures generation
- FR11.5: Process parameter assignment (speed, flow)

**Acceptance Criteria:**
- Slicing time < 10 seconds for typical part
- Accurate G-code interpretation
- Parameter mapping to robot commands

#### Iteration 12: Motion Planning with OMPL
**Requirements:**
- FR12.1: RRT/RRT* path planning algorithms
- FR12.2: Collision-free path generation
- FR12.3: Path smoothing and optimization
- FR12.4: Multi-query planning support
- FR12.5: Planning scene management

**Acceptance Criteria:**
- Planning success rate > 90%
- Planning time < 5 seconds typical
- Path quality (length, smoothness)

#### Iteration 13: Path Optimization and Smoothing
**Requirements:**
- FR13.1: Minimize path length and time
- FR13.2: Reduce joint motion and wear
- FR13.3: Energy consumption optimization
- FR13.4: Maintain process constraints
- FR13.5: Preview optimization effects

**Acceptance Criteria:**
- 10-30% path improvement typical
- Constraint preservation validated
- Real-time preview updates

### Phase 5: Simulation Engine (Iterations 14-15)

#### Iteration 14: Physics Simulation Setup
**Requirements:**
- FR14.1: PyBullet physics integration
- FR14.2: Robot dynamics modeling
- FR14.3: Gravity and inertia simulation
- FR14.4: Contact force computation
- FR14.5: Material deposition simulation

**Acceptance Criteria:**
- Stable simulation at 1000Hz
- Force/torque within robot limits
- Visual correlation with real process

#### Iteration 15: Real-time Visualization
**Requirements:**
- FR15.1: Synchronized graphics and physics
- FR15.2: Toolpath preview with material
- FR15.3: Collision highlighting
- FR15.4: Process monitoring overlays
- FR15.5: Multi-viewport support

**Acceptance Criteria:**
- 30+ FPS with physics enabled
- Frame-accurate synchronization
- Intuitive visual feedback

### Phase 6: Robot Drivers (Iterations 16-17)

#### Iteration 16: Communication Protocol Implementation
**Requirements:**
- FR16.1: ABB RAPID code generation
- FR16.2: KUKA KRL program export
- FR16.3: UR Script compilation
- FR16.4: Real-time streaming protocols (EGM, RSI)
- FR16.5: Bidirectional state synchronization

**Acceptance Criteria:**
- Valid vendor-specific programs
- Communication latency < 10ms
- Error handling and recovery

#### Iteration 17: Multi-Robot Coordination
**Requirements:**
- FR17.1: Synchronized motion planning
- FR17.2: Collision avoidance between robots
- FR17.3: Shared workspace management
- FR17.4: Task allocation and scheduling
- FR17.5: Deadlock prevention

**Acceptance Criteria:**
- Zero collisions in simulation
- Coordination overhead < 20%
- Scalable to 4+ robots

### Phase 7: UI Development (Iterations 18-19)

#### Iteration 18: Basic Control Interface
**Requirements:**
- FR18.1: Main window with dockable panels
- FR18.2: 3D viewport with robot display
- FR18.3: Joint control sliders and inputs
- FR18.4: Toolpath visualization
- FR18.5: Status and error display

**Acceptance Criteria:**
- Responsive UI (no blocking operations)
- Intuitive layout and controls
- Clear error messages

#### Iteration 19: Advanced Features
**Requirements:**
- FR19.1: Waypoint teaching interface
- FR19.2: Process parameter editor
- FR19.3: Simulation playback controls
- FR19.4: Program management (save/load)
- FR19.5: Multi-language support

**Acceptance Criteria:**
- Teaching accuracy < 1mm
- Parameter validation and limits
- Smooth playback at variable speeds

### Phase 8: Integration (Iteration 20)

#### Iteration 20: System Integration
**Requirements:**
- FR20.1: End-to-end workflow validation
- FR20.2: Performance optimization
- FR20.3: Error handling throughout
- FR20.4: Documentation generation
- FR20.5: Deployment packaging

**Acceptance Criteria:**
- Complete workflow < 5 minutes
- All subsystems integrated
- Installer size < 500MB

## 4. Non-Functional Requirements

### 4.1 Performance
- NFR1: Response time < 100ms for user interactions
- NFR2: Memory usage < 2GB for typical projects
- NFR3: CPU usage < 50% during simulation
- NFR4: Startup time < 5 seconds
- NFR5: Project save/load < 2 seconds

### 4.2 Reliability
- NFR6: MTBF > 100 hours continuous operation
- NFR7: Graceful degradation on errors
- NFR8: Automatic recovery from crashes
- NFR9: Data integrity verification
- NFR10: Backup and versioning support

### 4.3 Usability
- NFR11: Learnability - productive in < 2 hours
- NFR12: Error messages with solutions
- NFR13: Undo/redo for all operations
- NFR14: Keyboard shortcuts for power users
- NFR15: Context-sensitive help

### 4.4 Security
- NFR16: Encrypted project files option
- NFR17: User authentication for robot control
- NFR18: Audit logging for operations
- NFR19: Network communication encryption
- NFR20: Safe mode for untrusted files

### 4.5 Compatibility
- NFR21: Windows 10/11, Ubuntu 20.04+, macOS 12+
- NFR22: Python 3.10+ runtime
- NFR23: OpenGL 4.3+ for graphics
- NFR24: 8GB RAM minimum, 16GB recommended
- NFR25: NVIDIA GPU recommended for simulation

## 5. Technical Constraints

### 5.1 Architecture Constraints
- COMPAS framework for geometric operations
- PyVista for 3D visualization
- PySide6 for user interface
- Protocol buffers for robot communication
- JSON for project serialization

### 5.2 Development Constraints
- 8090 Software Factory methodology
- AI-assisted development workflow
- Test-driven development practices
- Continuous integration/validation
- Documentation-first approach

### 5.3 Deployment Constraints
- Single executable distribution
- No internet required for core features
- Robot drivers as plugins
- Licensing per robot connection
- Telemetry opt-in only

## 6. Data Model

### 6.1 Core Entities
```yaml
Project:
  - metadata: version, created, modified
  - workspace: robots, obstacles, fixtures
  - geometry: parts, assemblies, meshes
  - toolpaths: strategies, parameters, paths
  - programs: vendor-specific output

Robot:
  - model: URDF, mesh files, parameters
  - configuration: joint states, TCP, payload
  - capabilities: workspace, speed, accuracy

Toolpath:
  - frames: positions, orientations
  - parameters: speed, acceleration, process
  - synchronization: events, coordination
```

### 6.2 File Formats
- Project files: `.chimera` (ZIP archive)
- Robot models: URDF, XACRO
- Geometry: STEP, STL, OBJ, PLY
- Toolpaths: JSON, CSV
- Programs: RAPID, KRL, Script

## 7. External Interfaces

### 7.1 Hardware Interfaces
- Industrial robots via Ethernet/IP
- Vision systems via GigE Vision
- Force/torque sensors via analog/digital
- Safety systems via discrete I/O

### 7.2 Software Interfaces
- CAD systems: STEP/IGES exchange
- Slicing engines: CLI/API integration
- Simulation tools: FMI/FMU co-simulation
- MES/ERP: REST API, OPC UA

### 7.3 User Interfaces
- Desktop application (primary)
- Web dashboard (monitoring)
- Mobile app (notifications)
- CLI tools (automation)

## 8. Edge Cases and Error Handling

### 8.1 Geometric Edge Cases
- Self-intersecting geometry → Automatic repair with warning
- Zero-thickness walls → Detection and parameter adjustment
- Disconnected components → Individual processing option
- Massive files (>1GB) → Streaming and decimation

### 8.2 Kinematic Edge Cases
- Singularities → Alternative path generation
- Unreachable poses → Workspace analysis feedback
- Joint limits → Automatic reconfiguration
- Collisions → Path replanning with visualization

### 8.3 Communication Edge Cases
- Network disconnection → Buffering and retry
- Protocol mismatch → Version negotiation
- Robot E-stop → State synchronization
- Partial program transfer → Checkpointing

## 9. Iteration Planning and Dependencies

### 9.1 Iteration Dependencies Graph
```
I1 (Core Data) → I2 (Visualization) → I3 (FK)
                ↓
I4 (STEP Import) → I5 (Mesh Processing) → I6 (Collision)
                                         ↓
I7 (Analytical IK) → I8 (Numerical IK) → I9 (Workspace) → I10 (Trajectory)
                                                          ↓
I11 (Slicing) → I12 (Motion Planning) → I13 (Optimization)
              ↓
I14 (Physics) → I15 (Real-time Viz)
              ↓
I16 (Drivers) → I17 (Multi-Robot)
              ↓
I18 (Basic UI) → I19 (Advanced UI)
                ↓
              I20 (Integration)
```

### 9.2 Validation Gates
- After I3: Core system validation
- After I6: Geometry pipeline validation
- After I10: Kinematics validation
- After I13: Planning validation
- After I17: Communication validation
- After I20: System acceptance

## 10. Success Criteria and Metrics

### 10.1 Iteration Success Metrics
- Code coverage > 85%
- Performance benchmarks met
- Zero critical bugs
- Documentation complete
- Integration tests passing

### 10.2 Project Success Metrics
- All 20 iterations completed
- End-to-end workflows validated
- 3+ robot platforms tested
- User acceptance criteria met
- Performance targets achieved

## 11. Future Enhancements (Post-MVP)

### 11.1 Advanced Features
- Machine learning path optimization
- Cloud-based simulation farm
- Augmented reality visualization
- Automatic parameter tuning
- Multi-process coordination

### 11.2 Ecosystem Extensions
- Plugin marketplace
- Community path strategies
- Robot model library
- Process parameter database
- Training and certification

## Appendix A: Glossary

- **RAM**: Robotic Additive Manufacturing
- **TCP**: Tool Center Point
- **FK/IK**: Forward/Inverse Kinematics
- **BREP**: Boundary Representation
- **G-code**: Geometric code for CNC
- **URDF**: Unified Robot Description Format
- **EGM**: External Guided Motion (ABB)
- **RSI**: Robot Sensor Interface (KUKA)

## Appendix B: References

- COMPAS Framework Documentation
- ROS Industrial Standards
- ISO 10303 (STEP) Specification
- Robot Manufacturer APIs
- 8090 Software Factory Methodology

---
*This document serves as the living master PRD for Project Chimera, updated iteratively through the 8090 Software Factory workflow. Each iteration refines and extends these requirements based on validation results and emerging insights.*