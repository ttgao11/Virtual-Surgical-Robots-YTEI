import math
from typing import Dict, List
from robot.ambf_bridge import AMBFBridge

class SkillExecutor:
    def __init__(self, bridge: AMBFBridge, speed_limit_rad_s: float = 0.8):
        self.bridge = bridge
        self.speed_limit = speed_limit_rad_s

    def execute_step(self, step: Dict):
        skill = step["skill"]
        p = step.get("params", {})

        if skill == "move_linear":
            tgt = p.get("target", [0,0,0]); speed = p.get("speed", 0.02)
            # For simplicity, we keep fixed RPY; in practice you may plan via waypoints
            self.bridge.move_linear_pose(tgt[0], tgt[1], tgt[2], 0.0, 0.0, 0.0)
        elif skill == "orient_tool":
            rpy = p.get("rpy", [0,0,0])
            # Keep current position; you could read current pose via get_pos/get_rpy if needed
            # (AMBF provides get_pos/get_rpy)
            pass
        elif skill == "open_gripper":
            self.bridge.open_gripper()
        elif skill == "close_gripper":
            self.bridge.close_gripper()
        elif skill == "clamp":
            self.bridge.clamp()
        elif skill == "retract":
            # naive retract: small move along direction
            direction = p.get("direction", [0,0,1]); dist = p.get("distance", 0.01)
            # transform to a simple absolute target offsetting along direction (demo)
            # NOTE: for realism, query current pose and add offset.
            pass
        elif skill == "cut":
            path = p.get("path", [])
            for wp in path:
                self.bridge.move_linear_pose(wp["x"], wp["y"], wp["z"], 0,0,0)
        else:
            print(f"[WARN] Unknown skill: {skill}")
