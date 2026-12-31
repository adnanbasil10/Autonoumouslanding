# Milestone 1: ArUco detection (August 2025)

The first stage of the project: generate normal and nested ArUco markers and detect them with a laptop webcam. The current simulation code is in the [repository root](../README.md).

A nested marker here is a 4×4 marker (`DICT_4X4_50`) placed in the centre of a 6×6 marker (`DICT_6X6_250`).

## Run

Run everything from this folder:

```bash
pip install -r requirements.txt
python generate_marker.py        # writes marker images and a test sheet to markers/
python test_detection.py         # checks detection on the images, no webcam needed
python detect_fractal_aruco.py   # live webcam detection: s = screenshot, h = help, q = quit
```

`test_setup.py` and `test_webcam.py` check the installation and camera. `quick_start.py` runs the steps in order.

## Known limits

- On the generated nested images, `test_detection.py` finds the outer 6×6 marker but **not** the inner 4×4 one. The inner marker has no white border separating it from the outer pattern.
- `autonomous_landing.py` in this folder is an early draft for a DJI Tello drone. It needs `pip install djitellopy` and has not been flown. Do not use it on real hardware without reviewing it first.
