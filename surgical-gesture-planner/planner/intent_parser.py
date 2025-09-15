import yaml
from typing import Dict

class IntentParser:
    def __init__(self, cfg_path: str):
        with open(cfg_path, "r") as f:
            self.cfg = yaml.safe_load(f)

    def to_canonical(self, gesture_name: str, extras: Dict) -> Dict:
        m = self.cfg["mappings"].get(gesture_name, None)
        if not m:
            return {"action": "noop", "target_hint": "none", "extras": extras}
        return {"action": m["action"], "target_hint": m["target_hint"], "extras": extras}
