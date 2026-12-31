"""
Generate Fractal ArUco Markers for Drone Landing Simulation
This script creates fractal ArUco markers that will be used in the AirSim simulation
"""

import cv2
import numpy as np
from cv2 import aruco
import os

def generate_aruco_marker(marker_id, marker_size=200, dictionary_type=aruco.DICT_6X6_250):
    """
    Generate a single ArUco marker
    
    Args:
        marker_id: ID of the marker to generate
        marker_size: Size of the marker in pixels
        dictionary_type: ArUco dictionary type
    
    Returns:
        marker_image: Generated marker image
    """
    aruco_dict = aruco.getPredefinedDictionary(dictionary_type)
    marker_image = aruco.generateImageMarker(aruco_dict, marker_id, marker_size)
    return marker_image

def create_fractal_aruco_marker(center_id=0, corner_ids=[1, 2, 3, 4], 
                                 total_size=1000, center_size=400, corner_size=150):
    """
    Create a fractal ArUco marker with one large center marker and four smaller corner markers
    
    Args:
        center_id: ID for the center marker
        corner_ids: List of IDs for the four corner markers
        total_size: Total size of the fractal marker image
        center_size: Size of the center marker
        corner_size: Size of the corner markers
    
    Returns:
        fractal_marker: Complete fractal ArUco marker image
    """
    # Create white background
    fractal_marker = np.ones((total_size, total_size), dtype=np.uint8) * 255
    
    # Generate center marker
    center_marker = generate_aruco_marker(center_id, center_size)
    
    # Generate corner markers
    corner_markers = [generate_aruco_marker(cid, corner_size) for cid in corner_ids]
    
    # Calculate positions
    center_pos = (total_size - center_size) // 2
    
    # Place center marker
    fractal_marker[center_pos:center_pos+center_size, 
                   center_pos:center_pos+center_size] = center_marker
    
    # Place corner markers
    margin = 50
    
    # Top-left
    fractal_marker[margin:margin+corner_size, 
                   margin:margin+corner_size] = corner_markers[0]
    
    # Top-right
    fractal_marker[margin:margin+corner_size, 
                   total_size-margin-corner_size:total_size-margin] = corner_markers[1]
    
    # Bottom-left
    fractal_marker[total_size-margin-corner_size:total_size-margin, 
                   margin:margin+corner_size] = corner_markers[2]
    
    # Bottom-right
    fractal_marker[total_size-margin-corner_size:total_size-margin, 
                   total_size-margin-corner_size:total_size-margin] = corner_markers[3]
    
    return fractal_marker

def main():
    """Generate and save fractal ArUco markers"""
    
    # Create markers directory
    markers_dir = "markers"
    if not os.path.exists(markers_dir):
        os.makedirs(markers_dir)
    
    print("Generating Fractal ArUco Markers...")
    
    # Generate main fractal marker for landing
    fractal_marker = create_fractal_aruco_marker(
        center_id=0,
        corner_ids=[1, 2, 3, 4],
        total_size=1000,
        center_size=400,
        corner_size=150
    )
    
    # Save the fractal marker
    marker_path = os.path.join(markers_dir, "fractal_aruco_landing_pad.png")
    cv2.imwrite(marker_path, fractal_marker)
    print(f"✓ Fractal ArUco marker saved to: {marker_path}")
    
    # Also generate individual markers for reference
    individual_markers_dir = os.path.join(markers_dir, "individual")
    if not os.path.exists(individual_markers_dir):
        os.makedirs(individual_markers_dir)
    
    for marker_id in range(5):
        marker = generate_aruco_marker(marker_id, 200)
        individual_path = os.path.join(individual_markers_dir, f"marker_{marker_id}.png")
        cv2.imwrite(individual_path, marker)
    
    print(f"✓ Individual markers saved to: {individual_markers_dir}")
    
    # Create a colored version for better visibility in simulation
    fractal_marker_colored = cv2.cvtColor(fractal_marker, cv2.COLOR_GRAY2BGR)
    
    # Add colored border for better visibility
    border_size = 50
    fractal_marker_colored = cv2.copyMakeBorder(
        fractal_marker_colored,
        border_size, border_size, border_size, border_size,
        cv2.BORDER_CONSTANT,
        value=[0, 255, 0]  # Green border
    )
    
    colored_path = os.path.join(markers_dir, "fractal_aruco_landing_pad_colored.png")
    cv2.imwrite(colored_path, fractal_marker_colored)
    print(f"✓ Colored fractal marker saved to: {colored_path}")
    
    print("\n" + "="*60)
    print("MARKER GENERATION COMPLETE!")
    print("="*60)
    print(f"\nMain landing pad marker: {marker_path}")
    print(f"Size: 1000x1000 pixels")
    print(f"Center marker ID: 0")
    print(f"Corner marker IDs: 1, 2, 3, 4")
    print("\nYou can now place this marker in your Unreal Engine environment!")
    print("="*60)

if __name__ == "__main__":
    main()

