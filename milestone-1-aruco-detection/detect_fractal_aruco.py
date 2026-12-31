#!/usr/bin/env python3
"""
Fractal ArUco Marker Detection System
Final Year Project - 20% Milestone Demo

This script detects both normal ArUco markers and fractal (nested) ArUco markers
using your laptop webcam in real-time.
"""

import cv2
import numpy as np
import os
from datetime import datetime

class FractalArUcoDetector:
    def __init__(self):
        # Initialize ArUco dictionary for different marker sizes
        # Using 4x4 markers for better detection of smaller nested markers
        self.aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        
        # ArUco parameters for detection
        self.aruco_params = cv2.aruco.DetectorParameters()
        self.aruco_params.adaptiveThreshWinSizeMin = 3
        self.aruco_params.adaptiveThreshWinSizeMax = 23
        self.aruco_params.adaptiveThreshWinSizeStep = 10
        self.aruco_params.adaptiveThreshConstant = 7
        self.aruco_params.minMarkerPerimeterRate = 0.03
        self.aruco_params.maxMarkerPerimeterRate = 4.0
        self.aruco_params.polygonalApproxAccuracyRate = 0.03
        self.aruco_params.minCornerDistanceRate = 0.05
        self.aruco_params.minDistanceToBorder = 3
        self.aruco_params.minMarkerDistanceRate = 0.05
        self.aruco_params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        self.aruco_params.cornerRefinementWinSize = 5
        self.aruco_params.cornerRefinementMaxIterations = 30
        self.aruco_params.cornerRefinementMinAccuracy = 0.1
        self.aruco_params.markerBorderBits = 1
        self.aruco_params.perspectiveRemovePixelPerCell = 4
        self.aruco_params.perspectiveRemoveIgnoredMarginPerCell = 0.13
        self.aruco_params.maxErroneousBitsInBorderRate = 0.35
        self.aruco_params.minOtsuStdDev = 5.0
        self.aruco_params.errorCorrectionRate = 0.6
        
        # Create ArUco detector
        self.detector_4x4 = cv2.aruco.ArucoDetector(self.aruco_dict_4x4, self.aruco_params)
        self.detector_6x6 = cv2.aruco.ArucoDetector(self.aruco_dict_6x6, self.aruco_params)
        
        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Error: Could not open webcam!")
            exit()
        
        # Create screenshots directory
        self.screenshots_dir = "screenshots"
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)
        
        print("✅ Fractal ArUco Detector initialized successfully!")
        print("📷 Webcam opened successfully!")
        print("🎯 Ready to detect markers...")

    def detect_markers(self, frame):
        """Detect both 4x4 and 6x6 ArUco markers in the frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect 4x4 markers (for nested/fractal markers)
        corners_4x4, ids_4x4, rejected_4x4 = self.detector_4x4.detectMarkers(gray)
        
        # Detect 6x6 markers (for normal markers)
        corners_6x6, ids_6x6, rejected_6x6 = self.detector_6x6.detectMarkers(gray)
        
        return corners_4x4, ids_4x4, corners_6x6, ids_6x6

    def draw_markers(self, frame, corners_4x4, ids_4x4, corners_6x6, ids_6x6):
        """Draw detected markers with different colors and labels"""
        # Draw 4x4 markers (fractal/nested) in GREEN
        if ids_4x4 is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners_4x4, ids_4x4, (0, 255, 0))
            for i, corner in enumerate(corners_4x4):
                # Draw marker ID
                c = corner[0]
                center = (int(c[:, 0].mean()), int(c[:, 1].mean()))
                cv2.putText(frame, f"Fractal ID: {ids_4x4[i][0]}", 
                           (center[0] - 50, center[1] - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw 6x6 markers (normal) in BLUE
        if ids_6x6 is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners_6x6, ids_6x6, (255, 0, 0))
            for i, corner in enumerate(corners_6x6):
                # Draw marker ID
                c = corner[0]
                center = (int(c[:, 0].mean()), int(c[:, 1].mean()))
                cv2.putText(frame, f"Normal ID: {ids_6x6[i][0]}", 
                           (center[0] - 50, center[1] + 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    def save_screenshot(self, frame):
        """Save current frame as screenshot"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.screenshots_dir}/screenshot_{timestamp}.png"
        cv2.imwrite(filename, frame)
        print(f"📸 Screenshot saved: {filename}")

    def run(self):
        """Main detection loop"""
        print("\n🎮 Controls:")
        print("   Press 's' to save screenshot")
        print("   Press 'q' to quit")
        print("   Press 'h' to show/hide help")
        print("\n🔍 Detection Status:")
        
        show_help = True
        
        while True:
            # Capture frame from webcam
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Error: Could not read frame from webcam!")
                break
            
            # Detect markers
            corners_4x4, ids_4x4, corners_6x6, ids_6x6 = self.detect_markers(frame)
            
            # Draw detected markers
            self.draw_markers(frame, corners_4x4, ids_4x4, corners_6x6, ids_6x6)
            
            # Show detection status
            total_markers = 0
            if ids_4x4 is not None:
                total_markers += len(ids_4x4)
            if ids_6x6 is not None:
                total_markers += len(ids_6x6)
            
            # Draw status text
            status_text = f"Markers Detected: {total_markers}"
            cv2.putText(frame, status_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            # Show help text
            if show_help:
                help_text = [
                    "Controls:",
                    "s - Save screenshot",
                    "q - Quit",
                    "h - Hide/Show help"
                ]
                for i, text in enumerate(help_text):
                    cv2.putText(frame, text, (10, frame.shape[0] - 100 + i*25), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show frame
            cv2.imshow('Fractal ArUco Detector', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("👋 Quitting...")
                break
            elif key == ord('s'):
                self.save_screenshot(frame)
            elif key == ord('h'):
                show_help = not show_help
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()

def main():
    """Main function"""
    print("🚀 Starting Fractal ArUco Marker Detection System")
    print("=" * 50)
    
    try:
        # Create detector and run
        detector = FractalArUcoDetector()
        detector.run()
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        print("✅ Cleanup completed")

if __name__ == "__main__":
    main()
