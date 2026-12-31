"""
Simplified AirSim Client
Works without the problematic airsim package installation
"""

import msgpackrpc
import numpy as np
import time
from enum import Enum

def decode_keys(value):
    """msgpack can return dict keys as bytes; convert them to str, recursively"""
    if isinstance(value, dict):
        return {k.decode() if isinstance(k, bytes) else k: decode_keys(v) for k, v in value.items()}
    return value

class ImageType(Enum):
    Scene = 0
    DepthPlanner = 1
    DepthPerspective = 2
    DepthVis = 3
    DisparityNormalized = 4
    Segmentation = 5
    SurfaceNormals = 6
    Infrared = 7

class ImageRequest:
    def __init__(self, camera_name, image_type, pixels_as_float=False, compress=False):
        self.camera_name = camera_name
        self.image_type = image_type.value if isinstance(image_type, ImageType) else image_type
        self.pixels_as_float = pixels_as_float
        self.compress = compress

class ImageResponse:
    def __init__(self, response_dict):
        # Keys might be bytes or strings depending on msgpack version
        def get_key(d, key):
            """Get value from dict with key as string or bytes"""
            if key in d:
                return d[key]
            elif key.encode() in d:
                return d[key.encode()]
            return None

        self.image_data_uint8 = bytes(get_key(response_dict, 'image_data_uint8') or b'')
        self.height = get_key(response_dict, 'height') or 0
        self.width = get_key(response_dict, 'width') or 0
        self.image_type = get_key(response_dict, 'image_type') or 0
        self.pixels_as_float = get_key(response_dict, 'pixels_as_float') or False
        self.compress = get_key(response_dict, 'compress') or True

class Vector3r:
    def __init__(self, x_val=0.0, y_val=0.0, z_val=0.0):
        self.x_val = x_val
        self.y_val = y_val
        self.z_val = z_val

class Quaternionr:
    def __init__(self, x_val=0.0, y_val=0.0, z_val=0.0, w_val=1.0):
        self.x_val = x_val
        self.y_val = y_val
        self.z_val = z_val
        self.w_val = w_val

class Pose:
    def __init__(self, position=None, orientation=None):
        self.position = position if position else Vector3r()
        self.orientation = orientation if orientation else Quaternionr()

class KinematicsState:
    def __init__(self, state_dict):
        pos = state_dict.get('position', {'x_val': 0, 'y_val': 0, 'z_val': 0})
        self.position = Vector3r(pos['x_val'], pos['y_val'], pos['z_val'])
        
        ori = state_dict.get('orientation', {'x_val': 0, 'y_val': 0, 'z_val': 0, 'w_val': 1})
        self.orientation = Quaternionr(ori['x_val'], ori['y_val'], ori['z_val'], ori['w_val'])

class MultirotorState:
    def __init__(self, state_dict):
        kin = state_dict.get('kinematics_estimated', {})
        self.kinematics_estimated = KinematicsState(kin)

class MultirotorClient:
    def __init__(self, ip="127.0.0.1", port=41451, timeout_value=3600):
        self.client = msgpackrpc.Client(msgpackrpc.Address(ip, port), timeout=timeout_value)
        
    def confirmConnection(self):
        """Confirm connection to AirSim"""
        # Use ping instead - confirmConnection doesn't exist in all versions
        try:
            return self.client.call('ping')
        except:
            # If ping doesn't work, try getServerVersion
            return self.client.call('getServerVersion')
    
    def enableApiControl(self, is_enabled, vehicle_name=""):
        """Enable/disable API control"""
        return self.client.call('enableApiControl', is_enabled, vehicle_name)
    
    def armDisarm(self, arm, vehicle_name=""):
        """Arm or disarm the vehicle"""
        return self.client.call('armDisarm', arm, vehicle_name)
    
    def takeoffAsync(self, timeout_sec=20, vehicle_name=""):
        """Takeoff async"""
        return self.client.call('takeoff', timeout_sec, vehicle_name)
    
    def landAsync(self, timeout_sec=60, vehicle_name=""):
        """Land async"""
        return self.client.call('land', timeout_sec, vehicle_name)
    
    def hoverAsync(self, vehicle_name=""):
        """Hover in place"""
        return self.client.call('hover', vehicle_name)
    
    def moveToPositionAsync(self, x, y, z, velocity, timeout_sec=3e+38, 
                           drivetrain=0, yaw_mode={'is_rate': False, 'yaw_or_rate': 0}, 
                           lookahead=-1, adaptive_lookahead=1, vehicle_name=""):
        """Move to position"""
        return self.client.call('moveToPosition', x, y, z, velocity, timeout_sec,
                               drivetrain, yaw_mode, lookahead, adaptive_lookahead, vehicle_name)
    
    def moveToZAsync(self, z, velocity, timeout_sec=3e+38,
                    yaw_mode={'is_rate': False, 'yaw_or_rate': 0},
                    lookahead=-1, adaptive_lookahead=1, vehicle_name=""):
        """Move to Z position"""
        return self.client.call('moveToZ', z, velocity, timeout_sec,
                               yaw_mode, lookahead, adaptive_lookahead, vehicle_name)
    
    def moveByVelocityZAsync(self, vx, vy, z, duration,
                            drivetrain=0, yaw_mode={'is_rate': False, 'yaw_or_rate': 0},
                            vehicle_name=""):
        """Move by velocity in Z"""
        return self.client.call('moveByVelocityZ', vx, vy, z, duration,
                               drivetrain, yaw_mode, vehicle_name)
    
    def getMultirotorState(self, vehicle_name=""):
        """Get multirotor state"""
        state_dict = decode_keys(self.client.call('getMultirotorState', vehicle_name))
        return MultirotorState(state_dict)
    
    def simGetImages(self, requests, vehicle_name="", external=False):
        """Get images from simulation"""
        request_dicts = []
        for req in requests:
            request_dicts.append({
                'camera_name': req.camera_name,
                'image_type': req.image_type,
                'pixels_as_float': req.pixels_as_float,
                'compress': req.compress
            })

        # simGetImages takes request_dicts, vehicle_name, and external flag
        responses = self.client.call('simGetImages', request_dicts, vehicle_name, external)

        return [ImageResponse(r) for r in responses]
    
    def reset(self):
        """Reset simulation"""
        return self.client.call('reset')

# For compatibility
class VehicleClient:
    pass

# Wrapper class to make join() work
class AsyncTask:
    def __init__(self, result):
        self.result = result
    
    def join(self):
        return self.result

# Monkey patch the client methods to return AsyncTask
original_client = MultirotorClient

class MultirotorClient(original_client):
    def takeoffAsync(self, timeout_sec=20, vehicle_name=""):
        result = super().takeoffAsync(timeout_sec, vehicle_name)
        return AsyncTask(result)
    
    def landAsync(self, timeout_sec=60, vehicle_name=""):
        result = super().landAsync(timeout_sec, vehicle_name)
        return AsyncTask(result)
    
    def hoverAsync(self, vehicle_name=""):
        result = super().hoverAsync(vehicle_name)
        return AsyncTask(result)
    
    def moveToPositionAsync(self, x, y, z, velocity, timeout_sec=3e+38,
                           drivetrain=0, yaw_mode={'is_rate': False, 'yaw_or_rate': 0},
                           lookahead=-1, adaptive_lookahead=1, vehicle_name=""):
        result = super().moveToPositionAsync(x, y, z, velocity, timeout_sec,
                                            drivetrain, yaw_mode, lookahead, 
                                            adaptive_lookahead, vehicle_name)
        return AsyncTask(result)
    
    def moveToZAsync(self, z, velocity, timeout_sec=3e+38,
                    yaw_mode={'is_rate': False, 'yaw_or_rate': 0},
                    lookahead=-1, adaptive_lookahead=1, vehicle_name=""):
        result = super().moveToZAsync(z, velocity, timeout_sec,
                                      yaw_mode, lookahead, adaptive_lookahead, vehicle_name)
        return AsyncTask(result)
    
    def moveByVelocityZAsync(self, vx, vy, z, duration,
                            drivetrain=0, yaw_mode={'is_rate': False, 'yaw_or_rate': 0},
                            vehicle_name=""):
        result = super().moveByVelocityZAsync(vx, vy, z, duration,
                                              drivetrain, yaw_mode, vehicle_name)
        return AsyncTask(result)

