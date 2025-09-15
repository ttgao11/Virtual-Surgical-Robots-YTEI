from __future__ import annotations
def sample_scene() -> dict:
    return {
        "arm": "PSM1",
        "observation_pose": [0.04, 0.0, -0.01],
        "targets": [
            {"name":"nearest_vessel", "xyz":[0.03, 0.0, -0.01]},
            {"name":"marked_region",  "xyz":[0.035, 0.005, -0.011]}
        ],
        "no_go_zones": [
            {"shape":"sphere","center":[0.02,0.00,-0.01],"radius":0.015}
        ]
    }

def sample_intent(action="clamp", target="nearest_vessel") -> dict:
    return {"action": action, "target_hint": target, "extras": {"handedness":"Right"}}
