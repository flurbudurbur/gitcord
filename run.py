#!/usr/bin/env python3
"""
Platform-agnostic run script for Discord-GitHub Sync Bot
Usage: python run.py
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    print("Starting Discord-GitHub Sync Bot...")
    print()

    # Get script directory
    script_dir = Path(__file__).parent.absolute()
    venv_dir = script_dir / "venv"
    env_file = script_dir / ".env"

    # Check if venv exists
    if not venv_dir.exists():
        print("ERROR: Virtual environment not found")
        print("Please run setup script first:")
        print("  Windows: setup.bat")
        print("  Linux/macOS: ./setup.sh")
        print("  Or manually: python -m venv venv && pip install -r requirements.txt")
        return 1

    # Check if .env exists
    if not env_file.exists():
        print("ERROR: .env file not found")
        print("Please copy .env.example to .env and configure it")
        return 1

    # Determine Python executable in venv
    if sys.platform == "win32":
        python_executable = venv_dir / "Scripts" / "python.exe"
    else:
        python_executable = venv_dir / "bin" / "python"

    if not python_executable.exists():
        print(f"ERROR: Python executable not found at {python_executable}")
        print("Virtual environment may be corrupted. Please recreate it.")
        return 1

    # Run main.py with venv Python
    main_script = script_dir / "main.py"
    if not main_script.exists():
        print("ERROR: main.py not found")
        return 1

    try:
        # Run main.py, inheriting stdin/stdout/stderr for interactive use
        result = subprocess.run(
            [str(python_executable), str(main_script)],
            cwd=str(script_dir)
        )
        return result.returncode
    except KeyboardInterrupt:
        print("\nBot stopped by user")
        return 0
    except Exception as e:
        print(f"ERROR: Failed to run bot: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
