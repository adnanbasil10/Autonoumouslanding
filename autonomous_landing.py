"""
Autonomous Drone Landing on Fractal ArUco Markers
Main execution script for the complete autonomous landing demonstration

This script orchestrates the entire process:
1. Connect to AirSim
2. Take off
3. Search for ArUco markers
4. Align with the center marker
5. Execute precision landing
"""

import sys
import time
import cv2
import airsim_client as airsim
from drone_controller import DroneController

def main():
    """Main execution function"""
    
    print("="*70)
    print(" AUTONOMOUS DRONE LANDING ON FRACTAL ARUCO MARKERS")
    print("="*70)
    print()
    
    # Initialize drone controller
    drone = DroneController(vehicle_name="Drone1")
    
    try:
        # Step 1: Connect to AirSim
        print("\n[STEP 1/6] Connecting to AirSim...")
        print("-" * 70)
        drone.connect()
        time.sleep(1)
        
        # Step 2: Take off
        print("\n[STEP 2/6] Taking Off...")
        print("-" * 70)
        drone.takeoff()
        time.sleep(2)
        
        # Step 3: Move to search altitude
        print("\n[STEP 3/6] Moving to Search Altitude...")
        print("-" * 70)
        drone.move_to_search_altitude()
        drone.hover(duration=2)
        
        # Step 4: Search for markers
        print("\n[STEP 4/6] Searching for ArUco Markers...")
        print("-" * 70)
        marker_found = drone.search_pattern(duration=60)
        
        if not marker_found:
            print("\n✗ MISSION FAILED: Marker not found")
            print("Please ensure:")
            print("  1. The fractal ArUco marker is placed in the Unreal environment")
            print("  2. The marker is visible from the drone's camera")
            print("  3. The marker is within the search area")
            drone.land()
            drone.disconnect()
            return False
        
        # Step 5: Align with marker
        print("\n[STEP 5/6] Aligning with Marker Center...")
        print("-" * 70)
        aligned = drone.align_with_marker(max_iterations=30)
        
        if not aligned:
            print("\n✗ MISSION FAILED: Could not align with marker")
            drone.land()
            drone.disconnect()
            return False
        
        # Hover before landing
        drone.hover(duration=2)
        
        # Step 6: Precision landing
        print("\n[STEP 6/6] Executing Precision Landing...")
        print("-" * 70)
        landing_success = drone.precision_landing()
        
        if landing_success:
            print("\n" + "="*70)
            print(" ✓ MISSION COMPLETE: SUCCESSFUL AUTONOMOUS LANDING!")
            print("="*70)
            print("\nThe drone has successfully:")
            print("  ✓ Taken off autonomously")
            print("  ✓ Searched for and found the fractal ArUco marker")
            print("  ✓ Aligned with the center marker")
            print("  ✓ Executed precision landing on the marker")
            print("\n" + "="*70)
        else:
            print("\n✗ MISSION FAILED: Landing unsuccessful")
        
        # Cleanup
        time.sleep(2)
        drone.disconnect()
        
        return landing_success
        
    except KeyboardInterrupt:
        print("\n\n⚠ Mission interrupted by user")
        print("Executing emergency landing...")
        drone.land()
        drone.disconnect()
        return False
        
    except Exception as e:
        print(f"\n\n✗ ERROR: {str(e)}")
        print("Executing emergency landing...")
        try:
            drone.land()
            drone.disconnect()
        except:
            pass
        return False

if __name__ == "__main__":
    print("\nMake sure:")
    print("  1. Unreal Engine with AirSim is running")
    print("  2. The fractal ArUco marker is placed in the environment")
    print("  3. The drone has a clear view of the landing area")
    print("\nPress Ctrl+C at any time to abort the mission\n")
    
    input("Press ENTER to start the autonomous landing mission...")
    
    success = main()
    
    if success:
        print("\n🎉 Demonstration complete!")
    else:
        print("\n⚠ Mission did not complete successfully. Check the logs above.")
    
    print("\nPress ENTER to exit...")
    input()

