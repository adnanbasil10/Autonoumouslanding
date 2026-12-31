#!/usr/bin/env python3
"""
Quick Start Script for Fractal ArUco Project
This script guides you through the setup and running process
"""

import os
import sys
import subprocess

def print_banner():
    """Print project banner"""
    print("🚁" + "="*50 + "🚁")
    print("    Fractal ArUco Marker Detection System")
    print("    Final Year Project - 20% Milestone Demo")
    print("🚁" + "="*50 + "🚁")
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("   This project requires Python 3.7 or higher")
        return False
    else:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible!")
        return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        print("   Please run manually: pip install -r requirements.txt")
        return False

def run_test():
    """Run the test script"""
    print("\n🧪 Running setup test...")
    try:
        subprocess.check_call([sys.executable, "test_setup.py"])
        return True
    except subprocess.CalledProcessError:
        print("❌ Setup test failed")
        return False

def generate_markers():
    """Generate test markers"""
    print("\n🎨 Generating test markers...")
    try:
        subprocess.check_call([sys.executable, "generate_marker.py"])
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to generate markers")
        return False

def start_detection():
    """Start the detection system"""
    print("\n🎯 Starting detection system...")
    print("   Press 'q' to quit the detection system")
    print("   Press 's' to save screenshots")
    print("   Press 'h' to toggle help")
    print()
    
    try:
        subprocess.call([sys.executable, "detect_fractal_aruco.py"])
    except KeyboardInterrupt:
        print("\n👋 Detection system stopped by user")
    except Exception as e:
        print(f"❌ Error starting detection: {e}")

def main():
    """Main quick start function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Run test
    if not run_test():
        print("\n⚠️  Setup test failed, but continuing...")
    
    # Generate markers
    if not generate_markers():
        print("\n⚠️  Marker generation failed, but continuing...")
    
    # Ask user if they want to start detection
    print("\n" + "="*50)
    print("🎉 Setup completed!")
    print("\nWhat would you like to do next?")
    print("1. Start detection system (recommended)")
    print("2. Generate markers only")
    print("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            start_detection()
            break
        elif choice == "2":
            generate_markers()
            break
        elif choice == "3":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
    
    print("\n📚 For more information, check the README.md file")
    print("🎓 Good luck with your final year project!")

if __name__ == "__main__":
    main()
