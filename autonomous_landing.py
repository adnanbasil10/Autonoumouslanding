#!/usr/bin/env python3
"""
Autonomous Drone Landing using Fractal ArUco Markers
Final Year Project - Drone Integration

This script implements autonomous landing using fractal ArUco markers
for high-precision UAV landing.
"""

import cv2
import numpy as np
import time
from djitellopy import Tello

class AutonomousLandingController:
    def __init__(self):
        # Initialize ArUco dictionaries
        self.aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        
        # ArUco detection parameters
        self.aruco_params = cv2.aruco.DetectorParameters()
        self.aruco_params.adaptiveThreshWinSizeMin = 3
        self.aruco_params.adaptiveThreshWinSizeMax = 23
        self.aruco_params.minMarkerPerimeterRate = 0.03
        self.aruco_params.maxMarkerPerimeterRate = 4.0
        self.aruco_params.errorCorrectionRate = 0.6
        
        # Create detectors
        self.detector_4x4 = cv2.aruco.ArucoDetector(self.aruco_dict_4x4, self.aruco_params)
        self.detector_6x6 = cv2.aruco.ArucoDetector(self.aruco_dict_6x6, self.aruco_params)
        
        # Initialize Tello drone
        self.tello = Tello()
        self.tello.connect()
        self.tello.streamon()
        
        # Landing parameters
        self.landing_height = 30  # cm above ground
        self.descent_speed = 10   # cm/s
        self.position_tolerance = 5  # cm
        
        # PID control parameters
        self.pid_x = PIDController(kp=0.1, ki=0.01, kd=0.05)
        self.pid_y = PIDController(kp=0.1, ki=0.01, kd=0.05)
        self.pid_z = PIDController(kp=0.2, ki=0.02, kd=0.1)
        
        print("✅ Autonomous Landing Controller initialized!")
        print("🚁 Tello drone connected!")
        print("🎯 Ready for autonomous landing...")

    def detect_fractal_markers(self, frame):
        """Detect fractal ArUco markers in the frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect 6x6 markers (outer)
        corners_6x6, ids_6x6, _ = self.detector_6x6.detectMarkers(gray)
        
        fractal_markers = []
        if ids_6x6 is not None:
            for i, corner in enumerate(corners_6x6):
                # Extract inner region
                inner_region = self.extract_inner_region(gray, corner[0])
                
                # Detect 4x4 markers in inner region
                corners_4x4, ids_4x4, _ = self.detector_4x4.detectMarkers(inner_region)
                
                if ids_4x4 is not None:
                    # Fractal marker detected
                    fractal_markers.append({
                        'outer_id': ids_6x6[i][0],
                        'inner_id': ids_4x4[0][0],
                        'outer_corners': corner[0],
                        'inner_corners': corners_4x4[0],
                        'type': 'fractal'
                    })
        
        return fractal_markers

    def extract_inner_region(self, gray, outer_corners):
        """Extract region inside 6x6 marker for 4x4 detection"""
        x_coords = outer_corners[:, 0]
        y_coords = outer_corners[:, 1]
        
        x_min, x_max = int(np.min(x_coords)), int(np.max(x_coords))
        y_min, y_max = int(np.min(y_coords)), int(np.max(y_coords))
        
        # Extract inner region (80% of outer marker)
        width = x_max - x_min
        height = y_max - y_min
        
        inner_x_min = x_min + int(width * 0.1)
        inner_x_max = x_max - int(width * 0.1)
        inner_y_min = y_min + int(height * 0.1)
        inner_y_max = y_max - int(height * 0.1)
        
        return gray[inner_y_min:inner_y_max, inner_x_min:inner_x_max]

    def calculate_marker_position(self, marker):
        """Calculate marker position relative to camera center"""
        # Use inner marker for precise positioning
        corners = marker['inner_corners']
        
        # Calculate center
        center_x = np.mean(corners[:, 0])
        center_y = np.mean(corners[:, 1])
        
        # Calculate area (for distance estimation)
        area = cv2.contourArea(corners.astype(np.int32))
        
        # Get frame dimensions
        frame_height, frame_width = self.tello.get_frame_read().frame.shape[:2]
        
        # Calculate position offset from center
        x_offset = center_x - frame_width / 2
        y_offset = center_y - frame_height / 2
        
        return {
            'x_offset': x_offset,
            'y_offset': y_offset,
            'area': area,
            'center': (center_x, center_y)
        }

    def estimate_distance(self, marker_area):
        """Estimate distance based on marker area"""
        # Calibrated distance estimation
        # Larger area = closer distance
        base_area = 10000  # Reference area at 1m distance
        distance = np.sqrt(base_area / marker_area) * 100  # Convert to cm
        return max(10, min(500, distance))  # Limit between 10cm and 500cm

    def execute_landing_sequence(self):
        """Execute complete autonomous landing sequence"""
        print("🚀 Starting autonomous landing sequence...")
        
        # Phase 1: Approach and detection
        print("📡 Phase 1: Searching for landing marker...")
        while True:
            frame = self.tello.get_frame_read().frame
            fractal_markers = self.detect_fractal_markers(frame)
            
            if fractal_markers:
                print(f"✅ Fractal marker detected! ID: {fractal_markers[0]['outer_id']}")
                break
            
            # Hover and search
            self.tello.send_rc_control(0, 0, 0, 0)
            time.sleep(0.1)
        
        # Phase 2: Coarse positioning using outer marker
        print("🎯 Phase 2: Coarse positioning...")
        self.coarse_positioning(fractal_markers[0])
        
        # Phase 3: Fine positioning using inner marker
        print("🎯 Phase 3: Fine positioning...")
        self.fine_positioning(fractal_markers[0])
        
        # Phase 4: Controlled descent
        print("📉 Phase 4: Controlled descent...")
        self.controlled_descent()
        
        # Phase 5: Landing
        print("🛬 Phase 5: Landing...")
        self.tello.land()
        
        print("✅ Autonomous landing completed successfully!")

    def coarse_positioning(self, marker):
        """Use outer marker for coarse positioning"""
        print("   Using outer marker for coarse positioning...")
        
        for _ in range(50):  # 5 seconds at 10Hz
            frame = self.tello.get_frame_read().frame
            position = self.calculate_marker_position(marker)
            
            # Calculate control signals
            x_control = self.pid_x.update(position['x_offset'])
            y_control = self.pid_y.update(position['y_offset'])
            
            # Apply control (limited range)
            x_control = np.clip(x_control, -50, 50)
            y_control = np.clip(y_control, -50, 50)
            
            # Send control commands
            self.tello.send_rc_control(int(x_control), int(y_control), 0, 0)
            
            # Check if positioned well enough
            if abs(position['x_offset']) < 20 and abs(position['y_offset']) < 20:
                print("   ✅ Coarse positioning completed!")
                break
            
            time.sleep(0.1)

    def fine_positioning(self, marker):
        """Use inner marker for fine positioning"""
        print("   Using inner marker for fine positioning...")
        
        for _ in range(100):  # 10 seconds at 10Hz
            frame = self.tello.get_frame_read().frame
            position = self.calculate_marker_position(marker)
            
            # More precise control for fine positioning
            x_control = self.pid_x.update(position['x_offset']) * 0.5
            y_control = self.pid_y.update(position['y_offset']) * 0.5
            
            # Apply control (smaller range for precision)
            x_control = np.clip(x_control, -20, 20)
            y_control = np.clip(y_control, -20, 20)
            
            # Send control commands
            self.tello.send_rc_control(int(x_control), int(y_control), 0, 0)
            
            # Check if positioned precisely
            if abs(position['x_offset']) < 5 and abs(position['y_offset']) < 5:
                print("   ✅ Fine positioning completed!")
                break
            
            time.sleep(0.1)

    def controlled_descent(self):
        """Controlled descent to landing height"""
        print("   Starting controlled descent...")
        
        current_height = self.tello.get_height()
        target_height = self.landing_height
        
        while current_height > target_height:
            # Calculate descent control
            height_error = current_height - target_height
            z_control = self.pid_z.update(height_error)
            
            # Apply descent (negative for downward movement)
            z_control = np.clip(-z_control, -20, 0)
            
            # Send control commands
            self.tello.send_rc_control(0, 0, int(z_control), 0)
            
            # Update height
            current_height = self.tello.get_height()
            
            print(f"   Height: {current_height}cm -> Target: {target_height}cm")
            
            if current_height <= target_height:
                print("   ✅ Descent completed!")
                break
            
            time.sleep(0.1)

    def emergency_landing(self):
        """Emergency landing procedure"""
        print("🚨 Emergency landing initiated!")
        self.tello.emergency()
        self.tello.land()

class PIDController:
    """Simple PID controller for drone positioning"""
    def __init__(self, kp=1.0, ki=0.0, kd=0.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.prev_error = 0
        self.integral = 0
    
    def update(self, error):
        """Update PID controller with new error"""
        self.integral += error
        derivative = error - self.prev_error
        
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        self.prev_error = error
        
        return output

def main():
    """Main function for autonomous landing demo"""
    print("🚁 Fractal ArUco Autonomous Landing System")
    print("=" * 50)
    
    try:
        # Initialize landing controller
        controller = AutonomousLandingController()
        
        # Take off
        print("🚀 Taking off...")
        controller.tello.takeoff()
        time.sleep(3)
        
        # Execute landing sequence
        controller.execute_landing_sequence()
        
    except KeyboardInterrupt:
        print("\n👋 Landing interrupted by user")
        controller.emergency_landing()
    except Exception as e:
        print(f"❌ Error during landing: {e}")
        controller.emergency_landing()
    finally:
        print("✅ Landing system shutdown complete")

if __name__ == "__main__":
    main()
