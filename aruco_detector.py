"""
ArUco Marker Detection Module
Detects and tracks fractal ArUco markers from drone camera feed
"""

import cv2
import numpy as np
from cv2 import aruco

class ArucoDetector:
    """Detects and tracks ArUco markers in images"""
    
    def __init__(self, dictionary_type=aruco.DICT_6X6_250):
        """
        Initialize ArUco detector
        
        Args:
            dictionary_type: ArUco dictionary type to use
        """
        self.aruco_dict = aruco.getPredefinedDictionary(dictionary_type)
        self.aruco_params = aruco.DetectorParameters()
        self.detector = aruco.ArucoDetector(self.aruco_dict, self.aruco_params)
        
        # Camera calibration parameters (can be refined with actual calibration)
        self.camera_matrix = None
        self.dist_coeffs = None
        
        # Marker size in meters (adjust based on your simulation)
        self.marker_size = 1.0  # 1 meter for center marker
        
    def detect_markers(self, image):
        """
        Detect ArUco markers in an image
        
        Args:
            image: Input image (BGR format)
        
        Returns:
            corners: List of marker corners
            ids: List of marker IDs
            rejected: List of rejected candidates
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        corners, ids, rejected = self.detector.detectMarkers(gray)
        
        return corners, ids, rejected
    
    def estimate_pose(self, corners, image_shape):
        """
        Estimate pose of detected markers
        
        Args:
            corners: Marker corners from detection
            image_shape: Shape of the image (height, width)
        
        Returns:
            rvecs: Rotation vectors
            tvecs: Translation vectors
        """
        if self.camera_matrix is None:
            # Use default camera matrix if not calibrated
            h, w = image_shape[:2]
            focal_length = w
            center = (w / 2, h / 2)
            self.camera_matrix = np.array([
                [focal_length, 0, center[0]],
                [0, focal_length, center[1]],
                [0, 0, 1]
            ], dtype=np.float32)
            self.dist_coeffs = np.zeros((4, 1))
        
        rvecs = []
        tvecs = []
        
        for corner in corners:
            rvec, tvec, _ = aruco.estimatePoseSingleMarkers(
                corner, self.marker_size, self.camera_matrix, self.dist_coeffs
            )
            rvecs.append(rvec)
            tvecs.append(tvec)
        
        return rvecs, tvecs
    
    def get_marker_center(self, corners):
        """
        Calculate the center point of a marker
        
        Args:
            corners: Marker corners
        
        Returns:
            center: (x, y) center coordinates in image
        """
        if corners is None or len(corners) == 0:
            return None
        
        corner_points = corners[0][0]
        center_x = int(np.mean(corner_points[:, 0]))
        center_y = int(np.mean(corner_points[:, 1]))
        
        return (center_x, center_y)
    
    def calculate_offset_from_center(self, marker_center, image_shape):
        """
        Calculate offset of marker from image center
        
        Args:
            marker_center: (x, y) coordinates of marker center
            image_shape: Shape of the image (height, width)
        
        Returns:
            offset_x: Horizontal offset (-1 to 1, normalized)
            offset_y: Vertical offset (-1 to 1, normalized)
        """
        if marker_center is None:
            return None, None
        
        h, w = image_shape[:2]
        image_center_x = w / 2
        image_center_y = h / 2
        
        # Normalize offsets to -1 to 1 range
        offset_x = (marker_center[0] - image_center_x) / (w / 2)
        offset_y = (marker_center[1] - image_center_y) / (h / 2)
        
        return offset_x, offset_y
    
    def draw_detections(self, image, corners, ids):
        """
        Draw detected markers on image
        
        Args:
            image: Input image
            corners: Marker corners
            ids: Marker IDs
        
        Returns:
            annotated_image: Image with drawn markers
        """
        annotated_image = image.copy()
        
        if ids is not None and len(ids) > 0:
            aruco.drawDetectedMarkers(annotated_image, corners, ids)
            
            # Draw center points
            for corner in corners:
                center = self.get_marker_center([corner])
                if center:
                    cv2.circle(annotated_image, center, 5, (0, 255, 0), -1)
        
        # Draw image center crosshair
        h, w = image.shape[:2]
        cv2.line(annotated_image, (w//2 - 20, h//2), (w//2 + 20, h//2), (0, 0, 255), 2)
        cv2.line(annotated_image, (w//2, h//2 - 20), (w//2, h//2 + 20), (0, 0, 255), 2)
        
        return annotated_image
    
    def find_center_marker(self, corners, ids, center_marker_id=0):
        """
        Find the center marker (ID 0) from detected markers
        
        Args:
            corners: All detected marker corners
            ids: All detected marker IDs
            center_marker_id: ID of the center marker to find
        
        Returns:
            center_corners: Corners of the center marker, or None if not found
        """
        if ids is None or len(ids) == 0:
            return None
        
        ids_flat = ids.flatten()
        
        for i, marker_id in enumerate(ids_flat):
            if marker_id == center_marker_id:
                return corners[i]
        
        return None
    
    def get_marker_area(self, corners):
        """
        Calculate the area of a marker in pixels
        
        Args:
            corners: Marker corners
        
        Returns:
            area: Area in pixels
        """
        if corners is None or len(corners) == 0:
            return 0
        
        corner_points = corners[0]
        area = cv2.contourArea(corner_points)
        return area

