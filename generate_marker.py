#!/usr/bin/env python3
"""
ArUco Marker Generator for Fractal ArUco Project
Generates normal and fractal (nested) ArUco markers for testing
"""

import cv2
import numpy as np
import os

class ArUcoMarkerGenerator:
    def __init__(self):
        # Initialize ArUco dictionaries
        self.aruco_dict_4x4 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.aruco_dict_6x6 = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        
        # Create markers directory
        self.markers_dir = "markers"
        if not os.path.exists(self.markers_dir):
            os.makedirs(self.markers_dir)
        
        print("✅ ArUco Marker Generator initialized!")

    def generate_normal_marker(self, marker_id=0, size=200):
        """Generate a normal 6x6 ArUco marker"""
        # Generate the marker
        marker = cv2.aruco.generateImageMarker(self.aruco_dict_6x6, marker_id, size)
        
        # Add white border for better detection
        border_size = 50
        marker_with_border = np.ones((size + 2*border_size, size + 2*border_size), dtype=np.uint8) * 255
        marker_with_border[border_size:border_size+size, border_size:border_size+size] = marker
        
        return marker_with_border

    def generate_fractal_marker(self, outer_id=0, inner_id=1, outer_size=300, inner_size=100):
        """Generate a fractal (nested) ArUco marker"""
        # Generate outer marker (6x6)
        outer_marker = cv2.aruco.generateImageMarker(self.aruco_dict_6x6, outer_id, outer_size)
        
        # Generate inner marker (4x4)
        inner_marker = cv2.aruco.generateImageMarker(self.aruco_dict_4x4, inner_id, inner_size)
        
        # Calculate center position for inner marker
        center_x = (outer_size - inner_size) // 2
        center_y = (outer_size - inner_size) // 2
        
        # Create fractal marker by placing inner marker in center of outer marker
        fractal_marker = outer_marker.copy()
        fractal_marker[center_y:center_y+inner_size, center_x:center_x+inner_size] = inner_marker
        
        # Add white border
        border_size = 50
        marker_with_border = np.ones((outer_size + 2*border_size, outer_size + 2*border_size), dtype=np.uint8) * 255
        marker_with_border[border_size:border_size+outer_size, border_size:border_size+outer_size] = fractal_marker
        
        return marker_with_border

    def generate_all_markers(self):
        """Generate all test markers"""
        print("🎨 Generating ArUco markers...")
        
        # Generate normal marker
        print("📄 Generating normal ArUco marker (ID: 0)...")
        normal_marker = self.generate_normal_marker(marker_id=0, size=200)
        normal_path = f"{self.markers_dir}/normal_marker_id0.png"
        cv2.imwrite(normal_path, normal_marker)
        print(f"✅ Normal marker saved: {normal_path}")
        
        # Generate fractal marker
        print("🌀 Generating fractal ArUco marker (Outer ID: 0, Inner ID: 1)...")
        fractal_marker = self.generate_fractal_marker(outer_id=0, inner_id=1, outer_size=300, inner_size=100)
        fractal_path = f"{self.markers_dir}/fractal_marker_outer0_inner1.png"
        cv2.imwrite(fractal_path, fractal_marker)
        print(f"✅ Fractal marker saved: {fractal_path}")
        
        # Generate additional test markers
        print("📄 Generating additional test markers...")
        
        # Normal marker with ID 1
        normal_marker_1 = self.generate_normal_marker(marker_id=1, size=200)
        normal_path_1 = f"{self.markers_dir}/normal_marker_id1.png"
        cv2.imwrite(normal_path_1, normal_marker_1)
        print(f"✅ Normal marker ID 1 saved: {normal_path_1}")
        
        # Fractal marker with different IDs
        fractal_marker_2 = self.generate_fractal_marker(outer_id=1, inner_id=2, outer_size=300, inner_size=100)
        fractal_path_2 = f"{self.markers_dir}/fractal_marker_outer1_inner2.png"
        cv2.imwrite(fractal_path_2, fractal_marker_2)
        print(f"✅ Fractal marker Outer1-Inner2 saved: {fractal_path_2}")
        
        # Small 4x4 marker for testing
        small_marker = cv2.aruco.generateImageMarker(self.aruco_dict_4x4, 3, 150)
        border_size = 30
        small_marker_with_border = np.ones((150 + 2*border_size, 150 + 2*border_size), dtype=np.uint8) * 255
        small_marker_with_border[border_size:border_size+150, border_size:border_size+150] = small_marker
        small_path = f"{self.markers_dir}/small_4x4_marker_id3.png"
        cv2.imwrite(small_path, small_marker_with_border)
        print(f"✅ Small 4x4 marker saved: {small_path}")
        
        print("\n🎯 All markers generated successfully!")
        print("📁 Check the 'markers' folder for generated images")
        print("📱 You can print these or show them on your phone for testing")

    def create_test_sheet(self):
        """Create a test sheet with all markers arranged nicely"""
        print("📋 Creating test sheet...")
        
        # Create a large canvas
        sheet_width = 800
        sheet_height = 600
        sheet = np.ones((sheet_height, sheet_width), dtype=np.uint8) * 255
        
        # Add title
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(sheet, "Fractal ArUco Test Sheet", (50, 50), font, 1, 0, 2)
        cv2.putText(sheet, "Print this sheet for testing", (50, 80), font, 0.7, 0, 2)
        
        # Load and place markers
        markers_to_place = [
            ("normal_marker_id0.png", (100, 150), "Normal ID: 0"),
            ("normal_marker_id1.png", (400, 150), "Normal ID: 1"),
            ("fractal_marker_outer0_inner1.png", (100, 350), "Fractal 0-1"),
            ("fractal_marker_outer1_inner2.png", (400, 350), "Fractal 1-2"),
            ("small_4x4_marker_id3.png", (250, 500), "Small 4x4 ID: 3")
        ]
        
        for marker_file, position, label in markers_to_place:
            marker_path = f"{self.markers_dir}/{marker_file}"
            if os.path.exists(marker_path):
                marker = cv2.imread(marker_path, cv2.IMREAD_GRAYSCALE)
                if marker is not None:
                    # Resize marker to fit
                    marker_resized = cv2.resize(marker, (150, 150))
                    
                    # Place marker on sheet
                    x, y = position
                    sheet[y:y+150, x:x+150] = marker_resized
                    
                    # Add label
                    cv2.putText(sheet, label, (x, y+170), font, 0.5, 0, 1)
        
        # Save test sheet
        test_sheet_path = f"{self.markers_dir}/test_sheet.png"
        cv2.imwrite(test_sheet_path, sheet)
        print(f"✅ Test sheet saved: {test_sheet_path}")
        print("🖨️  Print this test sheet for easy testing!")

def main():
    """Main function"""
    print("🚀 ArUco Marker Generator for Fractal ArUco Project")
    print("=" * 50)
    
    try:
        # Create generator and generate markers
        generator = ArUcoMarkerGenerator()
        generator.generate_all_markers()
        generator.create_test_sheet()
        
        print("\n🎉 Marker generation completed!")
        print("📁 Generated files:")
        print("   - normal_marker_id0.png (Normal 6x6 marker)")
        print("   - normal_marker_id1.png (Normal 6x6 marker)")
        print("   - fractal_marker_outer0_inner1.png (Fractal marker)")
        print("   - fractal_marker_outer1_inner2.png (Fractal marker)")
        print("   - small_4x4_marker_id3.png (Small 4x4 marker)")
        print("   - test_sheet.png (All markers in one sheet)")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
