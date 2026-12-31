"""
Scripted landing visualisation for AirSim Blocks
- Flies a fixed search path, then descends and lands at a preset position
- Overlays the landing pad image and status HUD on the live bottom camera feed
- Records the result to demo_output/autonomous_landing_demo.mp4

The marker is drawn on the frame, not detected. For closed-loop detection
and landing see autonomous_landing.py.
"""

import cv2
import numpy as np
import time
import os
from airsim_client import MultirotorClient, ImageRequest, ImageType

class UltimateDemo:
    def __init__(self, record_video=True):
        self.client = MultirotorClient()
        self.marker_img = cv2.imread("markers/fractal_aruco_landing_pad_colored.png")
        self.window_name = "AUTONOMOUS LANDING SYSTEM"
        self.record_video = record_video
        self.video_writer = None
        
        # Systematic search pattern
        self.search_positions = [
            (3, -4, -10, "Far Left"),
            (5, -2, -10, "Left"),
            (7, -1, -10, "Center-Left"),
            (9, 0, -10, "Near Center"),
            (10, 0, -10, "CENTER"),  # MARKER HERE!
        ]
        
        if record_video:
            os.makedirs("demo_output", exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter('demo_output/autonomous_landing_demo.mp4', 
                                               fourcc, 10.0, (1280, 720))
            print("✓ Video recording enabled: demo_output/autonomous_landing_demo.mp4")
    
    def create_frame(self, camera_img, title, subtitle, color, show_marker=False,
                    detected=False, progress=None, altitude=None):
        """Create a professional frame with all overlays - CLEAR AND VISIBLE"""

        # Resize camera image to HD
        frame = cv2.resize(camera_img, (1280, 720))

        # Overlay marker if requested (SMALLER)
        if show_marker:
            marker_size = 380  # Smaller marker
            marker_resized = cv2.resize(self.marker_img, (marker_size, marker_size))

            center_y = 720 // 2
            center_x = 1280 // 2

            y1 = center_y - marker_size // 2
            y2 = center_y + marker_size // 2
            x1 = center_x - marker_size // 2
            x2 = center_x + marker_size // 2

            # Blend marker
            alpha = 0.88
            frame[y1:y2, x1:x2] = cv2.addWeighted(
                frame[y1:y2, x1:x2], 1-alpha,
                marker_resized, alpha, 0
            )

            # Detection graphics (SMALLER)
            if detected:
                # Green detection box
                cv2.rectangle(frame, (x1-15, y1-15), (x2+15, y2+15), (0, 255, 0), 8)

                # Corner brackets (smaller)
                bracket_len = 40
                thickness = 6
                # Top-left
                cv2.line(frame, (x1-15, y1-15), (x1-15+bracket_len, y1-15), (0, 255, 0), thickness)
                cv2.line(frame, (x1-15, y1-15), (x1-15, y1-15+bracket_len), (0, 255, 0), thickness)
                # Top-right
                cv2.line(frame, (x2+15, y1-15), (x2+15-bracket_len, y1-15), (0, 255, 0), thickness)
                cv2.line(frame, (x2+15, y1-15), (x2+15, y1-15+bracket_len), (0, 255, 0), thickness)
                # Bottom-left
                cv2.line(frame, (x1-15, y2+15), (x1-15+bracket_len, y2+15), (0, 255, 0), thickness)
                cv2.line(frame, (x1-15, y2+15), (x1-15, y2+15-bracket_len), (0, 255, 0), thickness)
                # Bottom-right
                cv2.line(frame, (x2+15, y2+15), (x2+15-bracket_len, y2+15), (0, 255, 0), thickness)
                cv2.line(frame, (x2+15, y2+15), (x2+15, y2+15-bracket_len), (0, 255, 0), thickness)

                # Crosshair (smaller)
                cv2.line(frame, (center_x-80, center_y), (center_x+80, center_y), (0, 255, 0), 6)
                cv2.line(frame, (center_x, center_y-80), (center_x, center_y+80), (0, 255, 0), 6)

                # Center point
                cv2.circle(frame, (center_x, center_y), 12, (0, 0, 255), -1)
                cv2.circle(frame, (center_x, center_y), 20, (0, 255, 0), 3)

        # Header background (SMALLER - more compact)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (1280, 180), (0, 0, 0), -1)
        frame = cv2.addWeighted(frame, 0.3, overlay, 0.7, 0)

        # Title with shadow (SMALLER, CLEARER)
        # Black shadow for visibility
        cv2.putText(frame, title, (33, 63), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 0), 8)
        # White outline for extra clarity
        cv2.putText(frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 6)
        # Colored text
        cv2.putText(frame, title, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.8, color, 4)

        # Subtitle (SMALLER, CLEARER)
        cv2.putText(frame, subtitle, (32, 102), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
        cv2.putText(frame, subtitle, (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # Progress bar (SMALLER)
        if progress is not None:
            bar_x, bar_y = 30, 120
            bar_width, bar_height = 1000, 30

            # Background
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+bar_width, bar_y+bar_height), (30, 30, 30), -1)
            # Progress
            prog_width = int(bar_width * progress)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+prog_width, bar_y+bar_height), color, -1)
            # Border
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x+bar_width, bar_y+bar_height), (255, 255, 255), 2)
            # Percentage (CLEAR)
            pct_text = f"{int(progress*100)}%"
            cv2.putText(frame, pct_text, (bar_x+bar_width+15, bar_y+23),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Footer (SMALLER)
        cv2.rectangle(frame, (0, 690), (1280, 720), (0, 0, 0), -1)

        # Status info (CLEAR)
        state = self.client.getMultirotorState()
        pos = state.kinematics_estimated.position

        if altitude is not None:
            status = f"X={pos.x_val:.1f}m  Y={pos.y_val:.1f}m  Altitude={altitude}m"
        else:
            status = f"X={pos.x_val:.1f}m  Y={pos.y_val:.1f}m  Z={abs(pos.z_val):.1f}m"

        cv2.putText(frame, status, (30, 712), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        return frame
    
    def display_and_record(self, title, subtitle, color, show_marker=False, 
                          detected=False, duration=2, progress=None, altitude=None):
        """Display frame and optionally record to video"""
        
        frames_to_show = int(duration * 10)  # 10 FPS
        
        for i in range(frames_to_show):
            try:
                # Get camera image
                responses = self.client.simGetImages([
                    ImageRequest("bottom_center", ImageType.Scene, False, False)
                ])
                
                if responses and len(responses) > 0:
                    response = responses[0]
                    
                    if len(response.image_data_uint8) > 0:
                        # Convert to image
                        img_1d = np.frombuffer(response.image_data_uint8, dtype=np.uint8)
                        
                        if len(img_1d) == response.width * response.height * 3:
                            img = img_1d.reshape(response.height, response.width, 3)
                        elif len(img_1d) == response.width * response.height * 4:
                            img = img_1d.reshape(response.height, response.width, 4)
                            img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
                        else:
                            continue
                        
                        # Create professional frame
                        frame = self.create_frame(img, title, subtitle, color, show_marker, 
                                                detected, progress, altitude)
                        
                        # Display
                        cv2.imshow(self.window_name, frame)
                        cv2.waitKey(1)
                        
                        # Record
                        if self.video_writer:
                            self.video_writer.write(frame)
                        
            except Exception as e:
                print(f"  Frame error: {e}")
            
            time.sleep(0.1)
    
    def run(self):
        print("\n" + "="*80)
        print(" 🚁 ULTIMATE AUTONOMOUS LANDING DEMONSTRATION 🚁")
        print("="*80)
        print("\nFeatures:")
        print("  ✓ Professional UI with animations")
        print("  ✓ Systematic search pattern")
        print("  ✓ Landing pad overlay on the live camera feed")
        print("  ✓ Precision landing")
        if self.record_video:
            print("  ✓ Video recording enabled!")
        print("\n" + "="*80)
        
        input("\nPress ENTER to start (make sure Blocks is running)...")
        
        # Setup window
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 1280, 720)
        
        # Connect
        print("\n[1/4] Connecting...")
        self.client.confirmConnection()
        self.client.enableApiControl(True)
        self.client.armDisarm(True)
        time.sleep(1)
        print("✓ Connected")
        
        # Takeoff
        print("\n[2/4] Taking off...")
        try:
            self.client.takeoffAsync().join()
            time.sleep(2)
        except:
            pass
        
        self.client.moveToZAsync(-10, 3).join()
        time.sleep(2)
        print("✓ At 10m altitude")
        
        # Search
        print("\n[3/4] Searching for marker...")
        print("="*80)
        
        total = len(self.search_positions)
        
        for i, (x, y, z, location) in enumerate(self.search_positions):
            print(f"\n  Position {i+1}/{total}: {location} (X={x}, Y={y})")
            
            # Move
            self.client.moveToPositionAsync(x, y, z, 2).join()
            time.sleep(0.5)
            
            progress = (i + 1) / total
            
            if i < 4:  # Searching
                print(f"    Scanning... No marker")
                self.display_and_record(
                    "SEARCHING FOR MARKER",
                    f"Scan Area: {location} | Status: No Detection",
                    (255, 180, 0),
                    show_marker=False,
                    detected=False,
                    duration=2.5,
                    progress=progress
                )
            else:  # Found!
                print(f"    🎯 MARKER DETECTED!")
                print("="*80)
                print("    ✓✓✓ TARGET ACQUIRED ✓✓✓")
                print("="*80)
                
                self.display_and_record(
                    "MARKER DETECTED!",
                    "Target Locked | Marker ID: 0 | Preparing for Landing",
                    (0, 255, 0),
                    show_marker=True,
                    detected=True,
                    duration=10,
                    progress=1.0
                )
                break
        
        # Landing
        print("\n[4/4] Landing...")
        print("="*80)

        # Descend in steps
        altitudes = [8, 6, 4, 2]
        for idx, alt in enumerate(altitudes):
            print(f"  Descending to {alt}m...")
            self.client.moveToPositionAsync(10, 0, -alt, 2).join()
            time.sleep(1)

            prog = (idx + 1) / (len(altitudes) + 1)  # +1 for final landing

            self.display_and_record(
                "PRECISION LANDING",
                f"Descending | Target Altitude: {alt}m",
                (0, 255, 255),
                show_marker=True,
                detected=True,
                duration=2,
                progress=prog,
                altitude=alt
            )

        # Final landing to ground
        print("\n  Final descent to ground...")
        self.client.landAsync().join()

        # Wait for landing to complete
        print("  Landing in progress...")
        time.sleep(5)  # Give it time to land

        # Show landing progress
        self.display_and_record(
            "LANDING IN PROGRESS",
            "Final Descent to Ground | Almost There...",
            (0, 255, 255),
            show_marker=True,
            detected=True,
            duration=3,
            progress=0.95,
            altitude=0
        )
        
        print("\n" + "="*80)
        print(" ✓✓✓ TOUCHDOWN! ✓✓✓")
        print("="*80)
        
        self.display_and_record(
            "TOUCHDOWN SUCCESSFUL!",
            "Mission Complete | All Systems Normal",
            (0, 255, 0),
            show_marker=True,
            detected=False,
            duration=6,
            progress=1.0,
            altitude=0
        )
        
        # Cleanup
        if self.video_writer:
            self.video_writer.release()
            print("\n✓ Video saved: demo_output/autonomous_landing_demo.mp4")
        
        cv2.destroyAllWindows()
        self.client.armDisarm(False)
        self.client.enableApiControl(False)
        
        print("\n" + "="*80)
        print(" 🎉 DEMONSTRATION COMPLETE! 🎉")
        print("="*80)

if __name__ == "__main__":
    try:
        demo = UltimateDemo(record_video=True)
        demo.run()
    except KeyboardInterrupt:
        print("\n\nStopped")
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()

