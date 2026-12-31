# Autonomous UAV Landing on ArUco Markers

A simulated quadrotor finds a printed landing pad with its downward camera, centres itself over it and lands. Marker detection uses OpenCV ArUco. Flight runs in [Microsoft AirSim](https://github.com/microsoft/AirSim) through a small RPC client included in this repo.

This is a **simulation** project. It has not been flown on a physical drone.

![ArucoDetector output on a warped image of the landing pad](docs/detection_example.png)

*`ArucoDetector` output on a synthetic, perspective-warped view of the landing pad. All five markers are found.*

## How it works

The landing pad has a large centre marker (ID 0) and four smaller corner markers (IDs 1 to 4), all from the `DICT_6X6_250` dictionary. The code calls this layout "fractal". Landing is guided by marker 0.

`autonomous_landing.py` runs these steps:

1. **Take off** and climb to 10 m.
2. **Search** up to nine waypoints on a 20 m × 20 m grid until marker 0 is seen.
3. **Align** by moving in proportion to the marker's offset from the image centre, until the offset is under 10% on both axes.
4. **Descend** in 0.5 m steps, correcting position at each step. If the marker leaves the view, the drone descends vertically.
5. **Land** with AirSim's land command.

## Repository layout

| Path | Purpose |
| --- | --- |
| `autonomous_landing.py` | Main closed-loop mission |
| `drone_controller.py` | Search, alignment and descent logic |
| `aruco_detector.py` | Marker detection, offset and pose helpers |
| `airsim_client.py` | Minimal AirSim client over msgpack-rpc (no `airsim` package needed) |
| `generate_markers.py` | Creates the landing pad images in `markers/` |
| `webcam_detection_demo.py` | Live detection from a webcam, no simulator needed |
| `ultimate_demo.py` | Scripted visualisation in AirSim Blocks (see below) |
| `settings.json` | AirSim settings: one multirotor, 640×480 front and bottom cameras |
| `milestone-1-aruco-detection/` | First milestone (August 2025): nested-marker detection experiments |

## Setup

```bash
git clone https://github.com/adnanbasil10/Autonoumouslanding.git
cd Autonoumouslanding
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

### Try detection without a simulator

```bash
python generate_markers.py        # optional, the images are already in markers/
python webcam_detection_demo.py   # needs a webcam
```

Show `markers/fractal_aruco_landing_pad_colored.png` to the camera, on paper or on a phone. The distance shown on screen is a rough value based on marker size, not a calibrated measurement.

### Run in AirSim

The simulator is not included because of its size.

1. Download the **Blocks** environment for Windows from the [AirSim releases page](https://github.com/microsoft/AirSim/releases) and extract it.
2. Copy `settings.json` to `Documents/AirSim/settings.json`.
3. Start `Blocks.exe`.
4. Run one of the scripts:

```bash
python ultimate_demo.py        # scripted visualisation, works in stock Blocks
python autonomous_landing.py   # closed-loop landing, needs the pad in the scene
```

Stock Blocks has no landing pad. For `autonomous_landing.py`, use an Unreal project with the AirSim plugin and put `markers/fractal_aruco_landing_pad.png` on a flat, upward-facing plane inside the search area.

## Scripted demo

![Four frames from the scripted demo recording](docs/ultimate_demo_frames.png)

`ultimate_demo.py` shows what the mission looks like when no pad can be placed in the scene. It flies a fixed path and **draws the pad onto the live camera feed**. It does not run the detector, so its "Marker detected" screen is part of the script. The frames above come from a recording of this demo.

## Limitations

- Landing accuracy has not been measured.
- Alignment uses a fixed proportional gain with no velocity or yaw control.
- Below about 1 m the centre marker can fill the camera view and be lost, so the last part of the descent is open loop.
- `estimate_pose` assumes an uncalibrated camera and is not used by the mission.

## Requirements

Python 3.8 or newer. The version pins in `requirements.txt` matter: `msgpack-rpc-python` does not work with msgpack 1.x, and the milestone scripts expect the OpenCV 4 ArUco output format.
