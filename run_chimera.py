#!/usr/bin/env python3
"""
Project Chimera Launcher

Simple launcher script to run the Chimera UI application.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path
src_dir = Path(__file__).parent / "04-implementation" / "src"
sys.path.insert(0, str(src_dir))

try:
    from chimera.ui.main_window import main
    
    if __name__ == "__main__":
        print("🤖 Starting Project Chimera...")
        print("📋 Current Status: Iteration 1 Complete - Core Data Structures")
        print("🎯 Current Phase: Foundation MVP (Iterations 1-3)")
        print("🔧 Framework: COMPAS + PyVista + PySide6")
        print("=" * 60)
        
        main()
        
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("\n📦 Installing required dependencies...")
    print("Run: pip install -r requirements.txt")
    print("\nThen try running this script again.")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error starting Chimera: {e}")
    sys.exit(1)
