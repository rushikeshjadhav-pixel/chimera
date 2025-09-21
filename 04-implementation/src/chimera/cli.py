"""
Command Line Interface for Project Chimera
"""

import sys
import argparse
from pathlib import Path


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Project Chimera - AI-Native Robotic Additive Manufacturing Platform"
    )
    
    parser.add_argument(
        '--version', 
        action='version', 
        version='Project Chimera 2.0.0'
    )
    
    parser.add_argument(
        '--ui',
        action='store_true',
        help='Launch the graphical user interface'
    )
    
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run basic functionality tests'
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run demo robot simulation'
    )
    
    args = parser.parse_args()
    
    if args.ui:
        # Launch UI
        try:
            from .ui.main_window import main as ui_main
            ui_main()
        except ImportError as e:
            print(f"Error launching UI: {e}")
            print("Make sure all dependencies are installed: pip install -r requirements.txt")
            sys.exit(1)
    
    elif args.test:
        # Run tests
        print("🧪 Running Project Chimera Tests...")
        # TODO: Implement test runner
        print("✅ Tests completed (placeholder)")
    
    elif args.demo:
        # Run demo
        print("🤖 Running Project Chimera Demo...")
        # TODO: Implement demo
        print("✅ Demo completed (placeholder)")
    
    else:
        # Default: show help
        parser.print_help()
        print("\n🚀 Quick Start:")
        print("  python -m chimera --ui          # Launch GUI")
        print("  python -m chimera --test        # Run tests")
        print("  python -m chimera --demo        # Run demo")


if __name__ == "__main__":
    main()
