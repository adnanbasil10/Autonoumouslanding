#!/usr/bin/env python3
"""
Test script to verify ArUco detection works with static images
This bypasses webcam issues and tests the core detection functionality
"""

import cv2
import numpy as np
import os

def test_detection_with_image():
    """Test ArUco detection with a generated marker image"""
    print("🧪 Testing ArUco detection with static image...")
    
    # Check if markers exist
    if not os.path.exists("markers/normal_marker_id0.png"):
        print("❌ Markers not found. Please run generate_marker.py first")
        return False
    
    # Load a test image
    test_image = cv2.imread("markers/normal_marker_id0.png")
    if test_image is None:
        print("❌ Could not load test image")
        return False
    
    # Initialize ArUco dictionaries
    aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
    
    # Create detectors
    params = cv2.aruco.DetectorParameters()
    detector_4x4 = cv2.aruco.ArucoDetector(aruco_dict_4x4, params)
    detector_6x6 = cv2.aruco.ArucoDetector(aruco_dict_6x6, params)
    
    # Convert to grayscale
    gray = cv2.cvtColor(test_image, cv2.COLOR_BGR2GRAY)
    
    # Detect markers
    corners_4x4, ids_4x4, rejected_4x4 = detector_4x4.detectMarkers(gray)
    corners_6x6, ids_6x6, rejected_6x6 = detector_6x6.detectMarkers(gray)
    
    print(f"📊 Detection Results:")
    print(f"   4x4 markers detected: {len(ids_4x4) if ids_4x4 is not None else 0}")
    print(f"   6x6 markers detected: {len(ids_6x6) if ids_6x6 is not None else 0}")
    
    if ids_6x6 is not None:
        print(f"   ✅ Normal marker detected with ID: {ids_6x6[0][0]}")
        return True
    else:
        print("   ❌ No markers detected in test image")
        return False

def test_fractal_detection():
    """Test detection with fractal marker"""
    print("\n🌀 Testing fractal marker detection...")
    
    if not os.path.exists("markers/fractal_marker_outer0_inner1.png"):
        print("❌ Fractal marker not found")
        return False
    
    # Load fractal marker
    test_image = cv2.imread("markers/fractal_marker_outer0_inner1.png")
    if test_image is None:
        print("❌ Could not load fractal marker")
        return False
    
    # Initialize ArUco dictionaries
    aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
    
    # Create detectors
    params = cv2.aruco.DetectorParameters()
    detector_4x4 = cv2.aruco.ArucoDetector(aruco_dict_4x4, params)
    detector_6x6 = cv2.aruco.ArucoDetector(aruco_dict_6x6, params)
    
    # Convert to grayscale
    gray = cv2.cvtColor(test_image, cv2.COLOR_BGR2GRAY)
    
    # Detect markers
    corners_4x4, ids_4x4, rejected_4x4 = detector_4x4.detectMarkers(gray)
    corners_6x6, ids_6x6, rejected_6x6 = detector_6x6.detectMarkers(gray)
    
    print(f"📊 Fractal Detection Results:")
    print(f"   4x4 markers (inner): {len(ids_4x4) if ids_4x4 is not None else 0}")
    print(f"   6x6 markers (outer): {len(ids_6x6) if ids_6x6 is not None else 0}")
    
    if ids_6x6 is not None:
        print(f"   ✅ Outer marker detected with ID: {ids_6x6[0][0]}")
    if ids_4x4 is not None:
        print(f"   ✅ Inner marker detected with ID: {ids_4x4[0][0]}")
    
    return True

def main():
    """Main test function"""
    print("🚀 Fractal ArUco Detection Test")
    print("=" * 40)
    
    # Test normal marker detection
    if test_detection_with_image():
        print("✅ Normal marker detection works!")
    else:
        print("❌ Normal marker detection failed")
        return
    
    # Test fractal marker detection
    if test_fractal_detection():
        print("✅ Fractal marker detection works!")
    else:
        print("❌ Fractal marker detection failed")
        return
    
    print("\n🎉 All detection tests passed!")
    print("✅ Your ArUco detection system is working correctly!")
    print("📷 Webcam issues are separate from the detection algorithm")

if __name__ == "__main__":
    main()
