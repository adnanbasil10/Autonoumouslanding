#!/usr/bin/env python3
"""
Simple webcam test script to troubleshoot camera access issues
"""

import cv2
import time

def test_webcam():
    """Test webcam access with different camera indices"""
    print("📷 Testing webcam access...")
    
    # Try different camera indices
    for camera_index in [0, 1, 2]:
        print(f"\n🔍 Trying camera index {camera_index}...")
        
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            print(f"   ❌ Camera {camera_index} not available")
            continue
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret:
            print(f"   ❌ Camera {camera_index} opened but can't read frames")
            cap.release()
            continue
        
        print(f"   ✅ Camera {camera_index} working! Frame size: {frame.shape}")
        
        # Show the frame briefly
        cv2.imshow(f'Camera {camera_index} Test', frame)
        cv2.waitKey(2000)  # Show for 2 seconds
        cv2.destroyAllWindows()
        
        cap.release()
        return camera_index
    
    print("\n❌ No working camera found")
    return None

def main():
    """Main function"""
    print("🚀 Webcam Test for Fractal ArUco Project")
    print("=" * 40)
    
    working_camera = test_webcam()
    
    if working_camera is not None:
        print(f"\n✅ Camera {working_camera} is working!")
        print("💡 If the main detection script doesn't work, try changing the camera index in detect_fractal_aruco.py")
        print("   Change: self.cap = cv2.VideoCapture(0)")
        print(f"   To: self.cap = cv2.VideoCapture({working_camera})")
    else:
        print("\n❌ No working camera found")
        print("💡 Troubleshooting tips:")
        print("   1. Close other applications that might be using the camera")
        print("   2. Check camera permissions in Windows settings")
        print("   3. Try restarting your computer")
        print("   4. Make sure your camera is not disabled in Device Manager")

if __name__ == "__main__":
    main()
