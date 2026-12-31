"""
WEBCAM ARUCO DETECTION DEMO
Shows how the drone's camera detects ArUco markers
Use your webcam and printed marker for live demonstration!
"""

import cv2
import numpy as np
from aruco_detector import ArucoDetector
import time

class WebcamDemo:
    def __init__(self):
        self.detector = ArucoDetector()
        self.window_name = "DRONE VISION - ArUco Marker Detection"
        self.cap = None
        
    def run(self):
        print("\n" + "="*80)
        print(" 📹 WEBCAM ARUCO DETECTION DEMO 📹")
        print("="*80)
        print("\nThis demonstrates how the drone's camera detects ArUco markers!")
        print("\nInstructions:")
        print("  1. Print the marker: markers/fractal_aruco_landing_pad_colored.png")
        print("  2. Hold it in front of your webcam")
        print("  3. Watch the detection happen in real-time!")
        print("\nControls:")
        print("  - Press 'Q' or ESC to quit")
        print("  - Press 'S' to save a screenshot")
        print("="*80)
        
        input("\nPress ENTER to start webcam...")
        
        # Open webcam
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("✗ Error: Could not open webcam!")
            return
        
        print("\n✓ Webcam opened successfully!")
        print("✓ Starting detection...")
        print("\nShow the ArUco marker to the camera!\n")
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Create window
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 1280, 720)
        
        frame_count = 0
        detection_count = 0
        last_detection_time = 0
        
        while True:
            ret, frame = self.cap.read()
            
            if not ret:
                print("✗ Error reading from webcam")
                break
            
            frame_count += 1
            
            # Create display frame
            display_frame = frame.copy()
            height, width = display_frame.shape[:2]
            
            # Detect markers
            corners, ids, rejected = self.detector.detect_markers(display_frame)

            # Draw header background
            overlay = display_frame.copy()
            cv2.rectangle(overlay, (0, 0), (width, 150), (0, 0, 0), -1)
            display_frame = cv2.addWeighted(display_frame, 0.3, overlay, 0.7, 0)

            if ids is not None and len(ids) > 0:
                # MARKER DETECTED!
                detection_count += 1
                last_detection_time = time.time()

                for i, marker_id in enumerate(ids.flatten()):
                    corner_points = corners[i][0].astype(int)

                    # Calculate center
                    center_x = int(np.mean(corner_points[:, 0]))
                    center_y = int(np.mean(corner_points[:, 1]))
                    center = (center_x, center_y)

                    # Estimate distance (rough approximation based on marker size)
                    marker_area = cv2.contourArea(corner_points)
                    distance = 1000.0 / np.sqrt(marker_area) if marker_area > 0 else 0
                    
                    # Draw detection box (GREEN)
                    cv2.polylines(display_frame, [corner_points], True, (0, 255, 0), 8)

                    # Draw corner circles
                    for corner in corner_points:
                        cv2.circle(display_frame, tuple(corner), 12, (0, 255, 0), -1)

                    # Draw center point
                    cv2.circle(display_frame, center, 15, (0, 0, 255), -1)
                    cv2.circle(display_frame, center, 25, (0, 255, 0), 4)

                    # Draw crosshair
                    cv2.line(display_frame, (center[0]-60, center[1]),
                            (center[0]+60, center[1]), (0, 255, 0), 6)
                    cv2.line(display_frame, (center[0], center[1]-60),
                            (center[0], center[1]+60), (0, 255, 0), 6)

                    # Draw corner brackets
                    bracket_len = 50
                    thickness = 6
                    for j, corner in enumerate(corner_points):
                        x, y = corner
                        # Determine bracket direction based on corner position
                        if j == 0:  # Top-left
                            cv2.line(display_frame, (x, y), (x+bracket_len, y), (0, 255, 0), thickness)
                            cv2.line(display_frame, (x, y), (x, y+bracket_len), (0, 255, 0), thickness)
                        elif j == 1:  # Top-right
                            cv2.line(display_frame, (x, y), (x-bracket_len, y), (0, 255, 0), thickness)
                            cv2.line(display_frame, (x, y), (x, y+bracket_len), (0, 255, 0), thickness)
                        elif j == 2:  # Bottom-right
                            cv2.line(display_frame, (x, y), (x-bracket_len, y), (0, 255, 0), thickness)
                            cv2.line(display_frame, (x, y), (x, y-bracket_len), (0, 255, 0), thickness)
                        elif j == 3:  # Bottom-left
                            cv2.line(display_frame, (x, y), (x+bracket_len, y), (0, 255, 0), thickness)
                            cv2.line(display_frame, (x, y), (x, y-bracket_len), (0, 255, 0), thickness)
                    
                    # Add marker info box
                    info_y = 200
                    cv2.rectangle(display_frame, (20, info_y), (450, info_y+120), (0, 0, 0), -1)
                    cv2.rectangle(display_frame, (20, info_y), (450, info_y+120), (0, 255, 0), 3)
                    
                    cv2.putText(display_frame, f"Marker ID: {marker_id}", (35, info_y+40),
                               cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                    cv2.putText(display_frame, f"Distance: {distance:.2f}m", (35, info_y+80),
                               cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                
                # Main title - DETECTED
                title = "ARUCO MARKER DETECTED!"
                color = (0, 255, 0)  # Green
                
                # Shadow
                cv2.putText(display_frame, title, (32, 62), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 0), 8)
                # White outline
                cv2.putText(display_frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 6)
                # Colored text
                cv2.putText(display_frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, color, 4)
                
                # Subtitle
                subtitle = f"Target Locked | Detections: {detection_count}"
                cv2.putText(display_frame, subtitle, (32, 102), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
                cv2.putText(display_frame, subtitle, (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                
            else:
                # NO DETECTION
                title = "SEARCHING FOR MARKER..."
                color = (0, 180, 255)  # Orange
                
                # Shadow
                cv2.putText(display_frame, title, (32, 62), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 0), 8)
                # White outline
                cv2.putText(display_frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 6)
                # Colored text
                cv2.putText(display_frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, color, 4)
                
                # Subtitle
                if detection_count > 0:
                    time_since = int(time.time() - last_detection_time)
                    subtitle = f"No marker visible | Last seen: {time_since}s ago"
                else:
                    subtitle = "Show ArUco marker to camera"
                
                cv2.putText(display_frame, subtitle, (32, 102), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
                cv2.putText(display_frame, subtitle, (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            
            # Footer
            cv2.rectangle(display_frame, (0, height-40), (width, height), (0, 0, 0), -1)
            
            # Status
            status = f"Frame: {frame_count} | Total Detections: {detection_count} | Press 'Q' to quit, 'S' to screenshot"
            cv2.putText(display_frame, status, (20, height-12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show frame
            cv2.imshow(self.window_name, display_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q') or key == 27:  # Q or ESC
                print("\n✓ Stopping demo...")
                break
            elif key == ord('s') or key == ord('S'):  # S for screenshot
                filename = f"webcam_detection_{int(time.time())}.png"
                cv2.imwrite(filename, display_frame)
                print(f"✓ Screenshot saved: {filename}")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        print("\n" + "="*80)
        print(" 📊 DEMO STATISTICS")
        print("="*80)
        print(f"  Total frames processed: {frame_count}")
        print(f"  Total detections: {detection_count}")
        if frame_count > 0:
            detection_rate = (detection_count / frame_count) * 100
            print(f"  Detection rate: {detection_rate:.1f}%")
        print("="*80)
        print("\n✓ Demo complete!")

if __name__ == "__main__":
    try:
        demo = WebcamDemo()
        demo.run()
    except KeyboardInterrupt:
        print("\n\n⚠ Demo stopped by user")
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        cv2.destroyAllWindows()

