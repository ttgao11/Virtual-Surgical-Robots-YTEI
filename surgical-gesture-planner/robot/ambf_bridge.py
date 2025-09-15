import time
from typing import List, Dict, Optional
from ambf_client import Client


DEFAULT_ARM_NAME = "PSM1"   # change to match your ADF/model object name

class AMBFBridge:
    def __init__(self, arm_name:str=DEFAULT_ARM_NAME):
        self.client = Client()
        self.client.connect()
        names = self.client.get_obj_names()
        if arm_name not in names:
            raise RuntimeError(f"Could not find arm '{arm_name}' in AMBF objects: {names}")
        self.arm = self.client.get_obj_handle(arm_name)

    def move_linear_pose(self, px, py, pz, roll, pitch, yaw, sleep_s=0.01):
        # Use pose_command (cartesian) then small sleeps to issue deterministically.
        self.arm.pose_command(px, py, pz, roll, pitch, yaw)
        time.sleep(sleep_s)

    def set_joint_positions(self, q_radians: List[float]):
        # Set individual joints by index
        for idx, val in enumerate(q_radians):
            self.arm.set_joint_pos(idx, val)

    def open_gripper(self):
        # Example: last joint index controls gripper in some models
        j = self.arm.get_num_joints() - 1
        self.arm.set_joint_pos(j, 0.6)

    def close_gripper(self):
        j = self.arm.get_num_joints() - 1
        self.arm.set_joint_pos(j, 0.0)

    def clamp(self):
        # Alias to close_gripper for demonstration
        self.close_gripper()

    def set_wrench(self, fx, fy, fz, nx, ny, nz, repeat_ms=1, duration_s=0.2):
        # Watchdog will clear wrench if not updated; run loop briefly
        t_end = time.time() + duration_s
        while time.time() < t_end:
            self.arm.wrench_command(fx, fy, fz, nx, ny, nz)
            time.sleep(repeat_ms/1000.0)

    def cleanup(self):
        self.client.clean_up()
