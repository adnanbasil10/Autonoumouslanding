#!/usr/bin/env python3
"""
Test script to verify Fractal ArUco project setup
Run this to check if everything is working correctly
"""

import sys
import cv2
import numpy as np

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import cv2
        print(f"✅ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy version: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    return True

def test_aruco():
    """Test if ArUco functionality is available"""
    print("\n🎯 Testing ArUco functionality...")
    
    try:
        # Test ArUco dictionary creation
        aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        print("✅ ArUco dictionaries created successfully")
        
        # Test marker generation
        marker_4x4 = cv2.aruco.generateImageMarker(aruco_dict_4x4, 0, 100)
        marker_6x6 = cv2.aruco.generateImageMarker(aruco_dict_6x6, 0, 100)
        print("✅ ArUco marker generation works")
        
        # Test detector creation
        params = cv2.aruco.DetectorParameters()
        detector_4x4 = cv2.aruco.ArucoDetector(aruco_dict_4x4, params)
        detector_6x6 = cv2.aruco.ArucoDetector(aruco_dict_6x6, params)
        print("✅ ArUco detectors created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ ArUco test failed: {e}")
        return False

def test_webcam():
    """Test if webcam can be accessed"""
    print("\n📷 Testing webcam access...")
    
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Could not open webcam")
            return False
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret:
            print("❌ Could not read frame from webcam")
            cap.release()
            return False
        
        print(f"✅ Webcam working - Frame size: {frame.shape}")
        cap.release()
        return True
        
    except Exception as e:
        print(f"❌ Webcam test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Fractal ArUco Project - Setup Test")
    print("=" * 40)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import test failed. Please install required packages:")
        print("   pip install -r requirements.txt")
        return
    
    # Test ArUco
    if not test_aruco():
        print("\n❌ ArUco test failed. Make sure you have opencv-contrib-python installed:")
        print("   pip install opencv-contrib-python")
        return
    
    # Test webcam
    if not test_webcam():
        print("\n⚠️  Webcam test failed. This might be due to:")
        print("   - Another application using the camera")
        print("   - Camera permissions")
        print("   - No camera available")
        print("   You can still generate markers without webcam access")
    
    print("\n🎉 Setup test completed!")
    print("✅ You're ready to run the Fractal ArUco detection system!")
    print("\n📋 Next steps:")
    print("   1. Run: python generate_marker.py")
    print("   2. Run: python detect_fractal_aruco.py")

if __name__ == "__main__":
    main()
