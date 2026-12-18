#!/usr/bin/env python3
"""
Setup script for Multi-Face Recognition Attendance System
Installs dependencies and creates initial directory structure.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"  ✓ Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Failed: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"Error: Python 3.8+ required, found {version.major}.{version.minor}")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def install_dependencies():
    """Install required Python packages."""
    # Upgrade pip first
    run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")

    # Install requirements
    req_file = Path(__file__).parent / "requirements.txt"
    if req_file.exists():
        return run_command(f"{sys.executable} -m pip install -r {req_file}", "Installing dependencies")
    else:
        print("Error: requirements.txt not found")
        return False


def create_directories():
    """Create necessary directories."""
    base_dir = Path(__file__).parent
    dirs = [
        base_dir / "known_faces",
        base_dir / "sample_images",
    ]

    for d in dirs:
        d.mkdir(exist_ok=True)
        print(f"✓ Created directory: {d.name}")

    return True


def download_sample_images():
    """Download sample images for testing (optional)."""
    # This is a placeholder - in practice you'd download from a reliable source
    print("\nSample images directory created at: sample_images/")
    print("Add your own face images there for testing, or use the 'Add Person' feature in the GUI.")
    return True


def verify_installation():
    """Verify that key packages can be imported."""
    packages = ['cv2', 'face_recognition', 'numpy', 'pandas', 'PIL', 'tkinter']

    print("\nVerifying installation...")
    all_ok = True
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"  ✓ {pkg}")
        except ImportError as e:
            print(f"  ✗ {pkg}: {e}")
            all_ok = False

    return all_ok


def main():
    print("=" * 60)
    print("Multi-Face Recognition Attendance System - Setup")
    print("=" * 60)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Install dependencies
    if not install_dependencies():
        print("\n⚠ Some dependencies failed to install.")
        print("Try running: pip install -r requirements.txt")
        print("On macOS, you may need: brew install cmake")
        print("On Ubuntu: sudo apt-get install python3-dev cmake")

    # Create directories
    create_directories()

    # Download samples
    download_sample_images()

    # Verify
    if verify_installation():
        print("\n" + "=" * 60)
        print("✓ Setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Run the GUI:     python gui_attendance.py")
        print("  2. Or use CLI:      python face_attendance_system.py --help")
        print("  3. Add known faces using the GUI or CLI")
        print("  4. Start camera to take attendance")
    else:
        print("\n⚠ Setup completed with warnings.")
        print("Some packages may not have installed correctly.")
        print("Check the error messages above.")


if __name__ == "__main__":
    main()