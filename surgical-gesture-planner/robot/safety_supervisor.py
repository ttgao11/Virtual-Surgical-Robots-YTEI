import yaml, math
from typing import Dict, List

class SafetySupervisor:
    def __init__(self, cfg_path: str):
        with open(cfg_path, "r") as f:
            self.cfg = yaml.safe_load(f)

    def check_clearance(self, target_xyz) -> bool:
        for zone in self.cfg.get("no_go_zones", []):
            if zone["shape"] == "sphere":
                cx,cy,cz = zone["center"]; r = zone["radius"]
                dx = target_xyz[0]-cx; dy=target_xyz[1]-cy; dz=target_xyz[2]-cz
                d = (dx*dx+dy*dy+dz*dz)**0.5
                if d < (r + self.cfg["limits"]["min_clearance_m"]):
                    return False
        return True

    def limit_speed(self, speed) -> float:
        return min(speed, self.cfg["limits"]["speed_limit_rad_s"])

    def check_force(self, fN: float) -> bool:
        return fN <= self.cfg["limits"]["max_tip_force_N"]

    def vet_plan(self, plan: Dict) -> Dict:
        # Walk steps, adjust speeds, block unsafe targets
        allowed_steps = []
        for st in plan["steps"]:
            if st["skill"] == "move_linear":
                tgt = st.get("params", {}).get("target", [0,0,0])
                if not self.check_clearance(tgt):
                    print("[SAFETY] Move blocked: no-go clearance.")
                    continue
                speed = st.get("params", {}).get("speed", 0.02)
                st["params"]["speed"] = self.limit_speed(speed)
            allowed_steps.append(st)
        plan["steps"] = allowed_steps
        return plan
