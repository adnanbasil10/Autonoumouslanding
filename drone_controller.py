"""
Autonomous Drone Controller
Controls drone flight, search patterns, and landing on ArUco markers
"""

import airsim_client as airsim
import time
import numpy as np
import cv2
from aruco_detector import ArucoDetector

class DroneController:
    """Autonomous drone controller for marker detection and landing"""
    
    def __init__(self, vehicle_name="Drone1"):
        """
        Initialize drone controller
        
        Args:
            vehicle_name: Name of the vehicle in AirSim
        """
        self.vehicle_name = vehicle_name
        self.client = None
        self.detector = ArucoDetector()
        
        # Flight parameters
        self.search_altitude = -10  # 10 meters above ground (negative Z in AirSim)
        self.search_velocity = 2.0  # m/s
        self.landing_velocity = 0.5  # m/s
        
        # Control parameters
        self.center_threshold = 0.1  # How centered the marker needs to be (0-1)
        self.landing_area_threshold = 50000  # Minimum marker area in pixels to start landing
        
        # State
        self.is_connected = False
        self.marker_found = False
        
    def connect(self):
        """Connect to AirSim"""
        print("Connecting to AirSim...")
        self.client = airsim.MultirotorClient()
        self.client.confirmConnection()
        self.client.enableApiControl(True, self.vehicle_name)
        self.client.armDisarm(True, self.vehicle_name)
        self.is_connected = True
        print("✓ Connected to AirSim")
        
    def takeoff(self):
        """Take off the drone"""
        print("Taking off...")
        self.client.takeoffAsync(vehicle_name=self.vehicle_name).join()
        print("✓ Takeoff complete")
        time.sleep(2)
        
    def move_to_search_altitude(self):
        """Move drone to search altitude"""
        print(f"Moving to search altitude ({abs(self.search_altitude)} meters)...")
        self.client.moveToZAsync(
            self.search_altitude, 
            velocity=2,
            vehicle_name=self.vehicle_name
        ).join()
        print("✓ At search altitude")
        time.sleep(1)
        
    def get_camera_image(self, camera_name="bottom_center"):
        """
        Get image from drone camera
        
        Args:
            camera_name: Name of the camera to use
        
        Returns:
            image: BGR image from camera
        """
        responses = self.client.simGetImages([
            airsim.ImageRequest(camera_name, airsim.ImageType.Scene, False, False)
        ], vehicle_name=self.vehicle_name)
        
        if responses and len(responses) > 0:
            response = responses[0]
            
            # Convert to numpy array
            img1d = np.frombuffer(response.image_data_uint8, dtype=np.uint8)
            
            # Reshape to image
            img_rgb = img1d.reshape(response.height, response.width, 3)
            
            # Convert RGB to BGR for OpenCV
            img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
            
            return img_bgr
        
        return None
    
    def search_pattern(self, duration=30):
        """
        Execute search pattern to find markers
        
        Args:
            duration: Maximum search duration in seconds
        
        Returns:
            found: True if marker was found
        """
        print("Starting search pattern...")
        print("Searching for ArUco markers...")
        
        start_time = time.time()
        search_positions = [
            (0, 0),      # Center
            (10, 0),     # Right
            (10, 10),    # Right-Forward
            (0, 10),     # Forward
            (-10, 10),   # Left-Forward
            (-10, 0),    # Left
            (-10, -10),  # Left-Back
            (0, -10),    # Back
            (10, -10),   # Right-Back
        ]
        
        position_index = 0
        
        while time.time() - start_time < duration:
            # Get current position
            state = self.client.getMultirotorState(vehicle_name=self.vehicle_name)
            current_pos = state.kinematics_estimated.position
            
            # Move to next search position
            if position_index < len(search_positions):
                x_offset, y_offset = search_positions[position_index]
                print(f"Moving to search position {position_index + 1}/{len(search_positions)}")
                
                self.client.moveToPositionAsync(
                    x_offset, y_offset, self.search_altitude,
                    velocity=self.search_velocity,
                    vehicle_name=self.vehicle_name
                ).join()
                
                position_index += 1
                time.sleep(1)
            
            # Check for markers
            image = self.get_camera_image("bottom_center")
            if image is not None:
                corners, ids, _ = self.detector.detect_markers(image)
                
                if ids is not None and len(ids) > 0:
                    print(f"✓ Found {len(ids)} ArUco marker(s)!")
                    print(f"  Detected IDs: {ids.flatten()}")
                    
                    # Check if center marker (ID 0) is found
                    center_marker = self.detector.find_center_marker(corners, ids, center_marker_id=0)
                    if center_marker is not None:
                        print("✓ Center marker (ID 0) detected!")
                        self.marker_found = True
                        return True
            
            time.sleep(0.5)
        
        print("✗ Search timeout - marker not found")
        return False
    
    def align_with_marker(self, max_iterations=50):
        """
        Align drone with the center of the marker
        
        Args:
            max_iterations: Maximum alignment iterations
        
        Returns:
            aligned: True if successfully aligned
        """
        print("Aligning with marker center...")
        
        for iteration in range(max_iterations):
            image = self.get_camera_image("bottom_center")
            if image is None:
                continue
            
            corners, ids, _ = self.detector.detect_markers(image)
            center_marker = self.detector.find_center_marker(corners, ids, center_marker_id=0)
            
            if center_marker is None:
                print("✗ Lost marker during alignment")
                return False
            
            # Get marker center and offset
            marker_center = self.detector.get_marker_center([center_marker])
            offset_x, offset_y = self.detector.calculate_offset_from_center(
                marker_center, image.shape
            )
            
            print(f"  Iteration {iteration + 1}: Offset X={offset_x:.3f}, Y={offset_y:.3f}")
            
            # Check if aligned
            if abs(offset_x) < self.center_threshold and abs(offset_y) < self.center_threshold:
                print("✓ Aligned with marker!")
                return True
            
            # Calculate correction movement
            state = self.client.getMultirotorState(vehicle_name=self.vehicle_name)
            current_pos = state.kinematics_estimated.position
            
            # Adjust position based on offset (tune these gains as needed)
            correction_gain = 2.0
            # Downward camera: image up is world +X (forward), image right is world +Y
            new_x = current_pos.x_val - offset_y * correction_gain
            new_y = current_pos.y_val + offset_x * correction_gain
            
            # Move to corrected position
            self.client.moveToPositionAsync(
                new_x, new_y, current_pos.z_val,
                velocity=1.0,
                vehicle_name=self.vehicle_name
            ).join()
            
            time.sleep(0.5)
        
        print("✗ Alignment timeout")
        return False

    def precision_landing(self):
        """
        Execute precision landing on the marker

        Returns:
            success: True if landing was successful
        """
        print("Starting precision landing...")

        landing_complete = False
        min_altitude = -0.5  # Stop at 0.5 meters above ground

        while not landing_complete:
            # Get current state
            state = self.client.getMultirotorState(vehicle_name=self.vehicle_name)
            current_altitude = state.kinematics_estimated.position.z_val

            print(f"  Current altitude: {abs(current_altitude):.2f} meters")

            # Check if we've reached landing altitude
            if current_altitude > min_altitude:
                print("✓ Landing complete!")
                landing_complete = True
                break

            # Get camera image
            image = self.get_camera_image("bottom_center")
            if image is None:
                print("✗ Lost camera feed")
                break

            # Detect marker
            corners, ids, _ = self.detector.detect_markers(image)
            center_marker = self.detector.find_center_marker(corners, ids, center_marker_id=0)

            if center_marker is None:
                print("⚠ Marker lost during landing - descending vertically")
                # Continue descending without correction
                self.client.moveByVelocityZAsync(
                    0, 0, current_altitude + 1,
                    duration=1,
                    vehicle_name=self.vehicle_name
                ).join()
                time.sleep(0.5)
                continue

            # Calculate offset from center
            marker_center = self.detector.get_marker_center([center_marker])
            offset_x, offset_y = self.detector.calculate_offset_from_center(
                marker_center, image.shape
            )

            # Calculate corrective velocities
            velocity_gain = 0.5
            # Same image-to-world axis mapping as in align_with_marker
            vx = -offset_y * velocity_gain
            vy = offset_x * velocity_gain

            # Descend while correcting position
            current_pos = state.kinematics_estimated.position
            target_z = current_pos.z_val + 0.5  # Descend 0.5 meters

            if target_z > min_altitude:
                target_z = min_altitude

            self.client.moveToPositionAsync(
                current_pos.x_val + vx * 0.5,
                current_pos.y_val + vy * 0.5,
                target_z,
                velocity=self.landing_velocity,
                vehicle_name=self.vehicle_name
            ).join()

            time.sleep(0.3)

        # Final landing
        print("Executing final landing...")
        self.client.landAsync(vehicle_name=self.vehicle_name).join()
        time.sleep(2)

        return True

    def hover(self, duration=3):
        """
        Hover in place

        Args:
            duration: Hover duration in seconds
        """
        print(f"Hovering for {duration} seconds...")
        self.client.hoverAsync(vehicle_name=self.vehicle_name).join()
        time.sleep(duration)
        print("✓ Hover complete")

    def land(self):
        """Emergency land"""
        print("Landing...")
        self.client.landAsync(vehicle_name=self.vehicle_name).join()
        print("✓ Landed")

    def disconnect(self):
        """Disconnect from AirSim"""
        if self.is_connected:
            self.client.armDisarm(False, self.vehicle_name)
            self.client.enableApiControl(False, self.vehicle_name)
            print("✓ Disconnected from AirSim")

    def reset(self):
        """Reset drone to initial state"""
        print("Resetting drone...")
        self.client.reset()
        time.sleep(1)
        print("✓ Reset complete")

