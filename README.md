# Project Chimera - AI-Native Robotic Additive Manufacturing Platform

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/rushikeshjadhav-pixel/chimera)
[![Status](https://img.shields.io/badge/status-iteration_1_complete-green.svg)](https://github.com/rushikeshjadhav-pixel/chimera)
[![Framework](https://img.shields.io/badge/framework-COMPAS%20%2B%20PyVista%20%2B%20PySide6-orange.svg)](https://github.com/rushikeshjadhav-pixel/chimera)

## 🤖 Overview

Project Chimera is an AI-native robotic additive manufacturing (RAM) software platform that enables seamless workflow from CAD models to physical parts through intelligent path planning, simulation, and multi-robot control.

**Following the 8090 Software Factory methodology** with 20 iterations across 8 phases for systematic development.

## 🎯 Current Status

- ✅ **Iteration 1**: Core Data Structures (COMPLETE)
- 🔄 **Iteration 2**: Basic Visualization (IN PROGRESS) 
- ⏳ **Iteration 3**: Forward Kinematics (PENDING)
- 📋 **Phase 1**: Foundation MVP (Iterations 1-3)

## 🚀 Quick Start

### Option 1: Demo UI (Recommended for first look)

```bash
# Run the simplified demo UI (works with minimal dependencies)
python demo_ui.py
```

This shows the UI structure and basic functionality without requiring all dependencies.

### Option 2: Full UI (Requires dependencies)

```bash
# Install dependencies first
pip install -r requirements.txt

# Run the full Chimera UI
python run_chimera.py
```

### Option 3: Command Line Interface

```bash
# Launch GUI
python -m chimera --ui

# Run tests
python -m chimera --test

# Run demo
python -m chimera --demo
```

## 🖥️ UI Features

### Main Window
- **3D Robot Viewer**: Interactive PyVista-based visualization
- **Joint Controls**: Real-time robot joint manipulation
- **Status Panel**: Performance metrics and robot information
- **Menu System**: Project management and tools

### Current Capabilities (Iteration 1)
- ✅ Load and parse URDF robot description files
- ✅ Represent robot kinematic chains using COMPAS framework
- ✅ Store and manipulate 3D frames and transformations
- ✅ Serialize/deserialize project data to JSON
- ✅ Maintain 6-DOF joint configuration states

### Upcoming Features (Iterations 2-3)
- 🔄 3D robot model rendering with PyVista
- 🔄 Interactive camera controls
- 🔄 Coordinate frame visualization
- 🔄 Real-time forward kinematics
- 🔄 Performance benchmarking

## 📁 Project Structure

```
chimera-project/
├── 00-context/                 # 8090 Software Factory context
│   ├── system-prompts/         # Agent configurations
│   ├── memory/                 # Project state, decisions
│   └── knowledge-base/         # COMPAS patterns, conventions
├── 01-requirements/            # PRD and iteration requirements
├── 02-engineering/            # System design and API specs
├── 03-work-orders/            # Current and completed tasks
├── 04-implementation/         # Source code
│   └── src/chimera/
│       ├── core/              # Phase 1: Foundation (I1-I3)
│       ├── geometry/          # Phase 2: Processing (I4-I6)
│       ├── kinematics/        # Phase 3: Robot (I7-I10)
│       ├── planning/          # Phase 4: Path (I11-I13)
│       ├── simulation/        # Phase 5: Sim (I14-I15)
│       ├── drivers/           # Phase 6: Drivers (I16-I17)
│       └── ui/               # Phase 7: UI (I18-I19)
└── 05-validation/            # Test reports and metrics
```

## 🛠️ Dependencies

### Core Framework
- **COMPAS**: Geometric computing framework
- **PyVista**: 3D visualization and plotting
- **PySide6**: Qt-based GUI framework

### Scientific Computing
- **NumPy**: Numerical computing
- **SciPy**: Scientific algorithms

### Optional (for full functionality)
- **python-fcl**: Collision detection
- **pybullet**: Physics simulation
- **ompl**: Motion planning

## 🧪 Testing

```bash
# Run tests (when implemented)
python -m chimera --test

# Run specific iteration tests
pytest 04-implementation/tests/test_iteration_1.py -v
```

## 📊 Performance Targets

Based on the PRD requirements:

- **URDF Load Time**: < 1.0 seconds
- **Memory Usage**: < 100MB for typical robot
- **FK Computation**: < 1.0ms per pose
- **Render FPS**: 60+ FPS
- **Update Rate**: > 100Hz for joint updates

## 🔧 Development

### Adding New Features

1. Follow the 8090 Software Factory methodology
2. Update project state in `00-context/memory/project-state.json`
3. Implement according to iteration requirements
4. Add comprehensive tests
5. Update UI components as needed

### Code Style

- Follow COMPAS framework patterns
- Use type hints throughout
- Comprehensive docstrings
- Test-driven development

## 📚 Documentation

- **Master PRD**: `Project Chimera - Master Product Requirements Document.md`
- **Technical Spec**: `chimera-tech-spec-v2.md`
- **Implementation Plan**: `Project Chimera 8090 Implementation Plan.md`
- **Interactive Dashboard**: `Project Chimera Interactive Dashboard.html`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Follow the 8090 methodology
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🎯 Roadmap

### Phase 1: Foundation MVP (Current)
- ✅ Iteration 1: Core Data Structures
- 🔄 Iteration 2: Basic Visualization  
- ⏳ Iteration 3: Simple Forward Kinematics

### Phase 2: Geometry Processing
- ⏳ Iteration 4: STEP/BREP Import
- ⏳ Iteration 5: Mesh Processing
- ⏳ Iteration 6: Collision Detection Foundation

### Phase 3-8: Advanced Features
- Robot kinematics, path planning, simulation, drivers, and integration

## 📞 Support

- **GitHub Issues**: [Report bugs and request features](https://github.com/rushikeshjadhav-pixel/chimera/issues)
- **Documentation**: Check the project documentation files
- **Email**: team@chimera-ram.com

---

**Project Chimera** - Bridging the gap between design intent and manufacturing execution for complex geometries requiring multi-axis robotic motion.
