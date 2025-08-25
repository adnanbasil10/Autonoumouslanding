# 🚁 Fractal ArUco Marker Detection System
## Final Year Project - 20% Milestone Demo

> **Innovation**: Instead of normal ArUco or e-ArUco, we use **Fractal ArUco markers** (nested markers) for high-precision UAV landing.

---

## 📋 Project Overview

This is the **20% milestone demo** of our final year project based on the paper "Embedded ArUco: a novel approach for high precision UAV landing". 

### 🎯 What We're Proving
- ✅ **Laptop webcam can detect ArUco markers** (both normal and fractal)
- ✅ **Real-time detection** with bounding boxes and marker IDs
- ✅ **Screenshot capability** for documentation
- ✅ **Works with nested/fractal markers** (our innovation)

### 🔬 Our Innovation: Fractal ArUco Markers
- **Normal ArUco**: Single marker with one ID
- **e-ArUco**: Enhanced markers with embedded data
- **Fractal ArUco**: **Nested markers** (small marker inside big marker) ✨

---

## 🛠️ Installation & Setup

### Step 1: Install Python Dependencies
```bash
pip install opencv-contrib-python numpy
```

### Step 2: Download the Project
```bash
# Clone or download the project files
# Make sure you have these files:
# - detect_fractal_aruco.py
# - generate_marker.py
# - README.md
```

### Step 3: Generate Test Markers
```bash
python generate_marker.py
```
This creates:
- 📄 Normal ArUco markers (6x6)
- 🌀 Fractal ArUco markers (nested)
- 📋 Test sheet with all markers

### Step 4: Run Detection System
```bash
python detect_fractal_aruco.py
```

---

## 🎮 How to Use

### Running the Detection System
1. **Start the program**: `python detect_fractal_aruco.py`
2. **Point your webcam** at the generated markers
3. **Watch real-time detection**:
   - 🟢 **Green boxes**: Fractal markers (4x4)
   - 🔵 **Blue boxes**: Normal markers (6x6)
4. **Controls**:
   - Press `s` to save screenshot
   - Press `q` to quit
   - Press `h` to hide/show help

### Testing with Markers
1. **Print the test sheet** from `markers/test_sheet.png`
2. **Show markers on phone** (open the PNG files)
3. **Point webcam** at different markers
4. **Observe detection** in real-time

---

## 📁 Project Structure

```
Fractal ArUco Project/
├── detect_fractal_aruco.py    # Main detection script
├── generate_marker.py         # Marker generation script
├── README.md                  # This file
├── markers/                   # Generated markers
│   ├── normal_marker_id0.png
│   ├── fractal_marker_outer0_inner1.png
│   └── test_sheet.png
└── screenshots/               # Saved screenshots
```

---

## 💻 Code Explanation (Simple)

### #1 Main Detection Script (`detect_fractal_aruco.py`)

#### # Class Structure
```python
class FractalArUcoDetector:
    # This class handles everything for detecting markers
```

#### # Initialization
```python
def __init__(self):
    # Set up two types of ArUco dictionaries
    self.aruco_dict_4x4 = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)  # For small nested markers
    self.aruco_dict_6x6 = cv2.aruco.Dictionary_get(cv2.aruco.DICT_6X6_250)  # For normal markers
    
    # Open webcam
    self.cap = cv2.VideoCapture(0)
```

#### # Marker Detection
```python
def detect_markers(self, frame):
    # Convert to grayscale (easier to detect)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect 4x4 markers (fractal/nested) - GREEN
    corners_4x4, ids_4x4, rejected_4x4 = self.detector_4x4.detectMarkers(gray)
    
    # Detect 6x6 markers (normal) - BLUE
    corners_6x6, ids_6x6, rejected_6x6 = self.detector_6x6.detectMarkers(gray)
```

#### # Drawing Results
```python
def draw_markers(self, frame, corners_4x4, ids_4x4, corners_6x6, ids_6x6):
    # Draw fractal markers in GREEN
    if ids_4x4 is not None:
        cv2.aruco.drawDetectedMarkers(frame, corners_4x4, ids_4x4, (0, 255, 0))
    
    # Draw normal markers in BLUE
    if ids_6x6 is not None:
        cv2.aruco.drawDetectedMarkers(frame, corners_6x6, ids_6x6, (255, 0, 0))
```

### #2 Marker Generation Script (`generate_marker.py`)

#### # Normal Marker Generation
```python
def generate_normal_marker(self, marker_id=0, size=200):
    # Create a simple 6x6 ArUco marker
    marker = cv2.aruco.drawMarker(self.aruco_dict_6x6, marker_id, size)
    # Add white border for better detection
```

#### # Fractal Marker Generation
```python
def generate_fractal_marker(self, outer_id=0, inner_id=1):
    # Create outer marker (6x6)
    outer_marker = cv2.aruco.drawMarker(self.aruco_dict_6x6, outer_id, outer_size)
    
    # Create inner marker (4x4)
    inner_marker = cv2.aruco.drawMarker(self.aruco_dict_4x4, inner_id, inner_size)
    
    # Place inner marker in center of outer marker
    fractal_marker[center_y:center_y+inner_size, center_x:center_x+inner_size] = inner_marker
```

---

## 🎯 Key Features Explained

### # Real-time Detection
- **Webcam input**: Captures video from laptop camera
- **Frame processing**: Each frame is analyzed for markers
- **Multiple dictionaries**: Detects both 4x4 and 6x6 markers simultaneously

### # Visual Feedback
- **Color coding**: Green for fractal, Blue for normal markers
- **ID display**: Shows marker IDs on screen
- **Bounding boxes**: Draws rectangles around detected markers

### # User Interaction
- **Screenshot saving**: Press 's' to save current frame
- **Help system**: Press 'h' to toggle help text
- **Clean exit**: Press 'q' to quit gracefully

---

## 🔬 Technical Details

### # ArUco Parameters (Optimized for Detection)
```python
# These parameters make detection more robust
self.aruco_params.minMarkerPerimeterRate = 0.03  # Detect small markers
self.aruco_params.maxMarkerPerimeterRate = 4.0   # Detect large markers
self.aruco_params.adaptiveThreshConstant = 7     # Better thresholding
self.aruco_params.errorCorrectionRate = 0.6      # Error correction
```

### # Marker Types Used
- **DICT_4X4_50**: 4x4 markers, 50 different IDs (for nested markers)
- **DICT_6X6_250**: 6x6 markers, 250 different IDs (for normal markers)

---

## 🎓 Presentation Tips

### # What to Show
1. **Run the detection**: `python detect_fractal_aruco.py`
2. **Show normal markers**: Point webcam at normal ArUco markers
3. **Show fractal markers**: Point webcam at nested markers
4. **Demonstrate features**: Save screenshots, show different IDs

### # Key Points to Emphasize
- ✅ **Real-time detection** works perfectly
- ✅ **Both marker types** are detected simultaneously
- ✅ **Our innovation** (fractal markers) works as expected
- ✅ **Ready for next milestone** (drone integration)

### # Technical Highlights
- **Dual dictionary detection**: 4x4 + 6x6 simultaneously
- **Optimized parameters**: Better detection accuracy
- **Clean code structure**: Easy to understand and modify
- **Error handling**: Robust and user-friendly

---

## 🚀 Next Steps (Future Milestones)

### # 40% Milestone: Drone Integration
- Integrate with ROS (Robot Operating System)
- Connect to PX4 flight controller
- Basic drone control with marker detection

### # 60% Milestone: Landing Algorithm
- Implement landing zone detection
- Position estimation from markers
- Basic landing sequence

### # 80% Milestone: Precision Landing
- High-precision position control
- Multiple marker fusion
- Landing accuracy testing

### # 100% Milestone: Final Demo
- Complete UAV landing system
- Performance evaluation
- Documentation and presentation

---

## 🐛 Troubleshooting

### # Common Issues
1. **Webcam not working**: Check if another app is using the camera
2. **No markers detected**: Ensure good lighting and clear markers
3. **Import errors**: Make sure `opencv-contrib-python` is installed
4. **Permission errors**: Run with appropriate permissions

### # Performance Tips
- **Good lighting**: Ensure markers are well-lit
- **Clear markers**: Use high-quality printed markers
- **Stable camera**: Keep camera steady for better detection
- **Appropriate distance**: Not too close, not too far

---

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Ensure all dependencies are installed correctly
3. Verify marker quality and lighting conditions
4. Check console output for error messages

---

**🎉 Congratulations! You've successfully completed the 20% milestone of your Fractal ArUco UAV Landing Project!**
