#!/usr/bin/env python3
"""
run_demo.py
End-to-end demo: Webcam gestures -> Intent -> AI Planner (Structured Outputs) -> Safety -> AMBF skills.

Usage (three terminals):
  # Terminal A
  $ roscore

  # Terminal B
  $ ambf_simulator             # or ambf_simulator -l <index> / -a <ADF.yaml>

  # Terminal C
  $ cd ~/surgical-gesture-planner
  $ source .venv/bin/activate
  $ export OPENAI_API_KEY="YOUR_KEY"   # required for online planning; offline fallback still works
  $ python run_demo.py --arm-name PSM1 --camera 0

Hotkeys:
  - In the OpenCV window: press 'q' to quit.

Notes:
  - Ensure you've sourced both /opt/ros/noetic/setup.bash and ~/ambf/build/devel/setup.bash
    in the shell if you encounter AMBF client import/connection issues.
"""

from __future__ import annotations
import os
import sys
import time
import json
import argparse
from typing import Dict, Any

import cv2

# --- Local modules (Phase 1) ---
from perception.gesture_recognition import GestureRecognizer
from planner.intent_parser import IntentParser
from robot.safety_supervisor import SafetySupervisor
from robot.ambf_bridge import AMBFBridge
from robot.skills import SkillExecutor

# --- Phase 2 additions ---
from planner.scene import SceneState
from planner.ai_planner import AIPlanner
from planner.glue import PlannerGlue


def check_env_and_paths(args) -> None:
    """Basic environment sanity checks with actionable messages."""
    # Camera index check is deferred to capture open.
    # Check configuration files exist.
    missing = []
    for p in ["config/gestures.yaml", "config/safety.yaml"]:
        if not os.path.exists(p):
            missing.append(p)
    if missing:
        print("[FATAL] Missing config files:", ", ".join(missing))
        print("        Expected to find them under ./config/")
        sys.exit(1)

    # AMBF arm name is passed along; real validation happens after connecting.
    if not os.getenv("OPENAI_API_KEY"):
        print("[WARN] OPENAI_API_KEY not set. Online planning will fail; offline fallback will be used.")


def build_scene_state(safety: SafetySupervisor, arm_name: str) -> Dict[str, Any]:
    """
    Constructs a minimal SceneState dict. Extend this with real perception targets
    (e.g., vessel/tissue segmentation) as your project evolves.
    """
    # Example targets; in a real system, these would be computed from perception.
    targets = [
        {"name": "nearest_vessel", "xyz": [0.03, 0.00, -0.01]},
        {"name": "marked_region",  "xyz": [0.035, 0.005, -0.011]}
    ]
    no_go = safety.cfg.get("no_go_zones", [])

    scene = SceneState(
        arm=arm_name,
        targets=targets,
        no_go_zones=no_go
    ).model_dump()
    return scene


def draw_hud(frame, gesture_text: str) -> None:
    """Overlay simple HUD text on the frame."""
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 60), (0, 0, 0), thickness=-1)
    cv2.putText(frame, "Gesture-Guided Surgical Planner (press 'q' to quit)",
                (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, "Pinch=Clamp | OpenPalm=Retract | Fist=Stop | Point=MoveTo | OK=Cut",
                (10, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 255, 200), 1, cv2.LINE_AA)
    if gesture_text:
        cv2.putText(frame, f"Gesture: {gesture_text}",
                    (10, h - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2, cv2.LINE_AA)


def main():
    parser = argparse.ArgumentParser(description="Gesture→AI Planner→AMBF demo")
    parser.add_argument("--arm-name", type=str, default="PSM1",
                        help="AMBF object name for the surgical arm (default: PSM1)")
    parser.add_argument("--camera", type=int, default=0,
                        help="Webcam index for OpenCV (default: 0)")
    parser.add_argument("--headless", action="store_true",
                        help="Run without displaying the OpenCV window")
    parser.add_argument("--planner-model", type=str, default=os.getenv("PLANNER_MODEL", "gpt-4o-mini-2024-08"),
                        help="Override planner model via CLI (default: env PLANNER_MODEL or gpt-4o-mini-2024-08)")
    args = parser.parse_args()

    check_env_and_paths(args)

    # --- Initialize webcam ---
    print(f"[INIT] Opening webcam index {args.camera} ...")
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"[FATAL] Could not open camera index {args.camera}. Try --camera 1 (or correct device).")
        sys.exit(1)

    # --- Initialize gesture recognizer ---
    print("[INIT] Starting gesture recognizer (MediaPipe Hands)...")
    try:
        gesture_rec = GestureRecognizer()
    except Exception as e:
        print("[FATAL] Failed to initialize GestureRecognizer:", e)
        print("        Verify mediapipe is installed and your environment supports the Tasks API.")
        # MediaPipe Hand Landmarker provides 21 landmarks, world coords, and handedness. :contentReference[oaicite:1]{index=1}
        sys.exit(1)

    # --- Intent parser (gesture → canonical intent) ---
    print("[INIT] Loading intent mappings from config/gestures.yaml ...")
    intent_parser = IntentParser("config/gestures.yaml")

    # --- Safety supervisor (limits, no-go zones) ---
    print("[INIT] Loading safety configuration from config/safety.yaml ...")
    safety = SafetySupervisor("config/safety.yaml")

    # --- AMBF bridge & skills ---
    print(f"[INIT] Connecting to AMBF and resolving arm '{args.arm_name}' ...")
    try:
        bridge = AMBFBridge(arm_name=args.arm_name)
    except Exception as e:
        print("[FATAL] AMBFBridge failed to connect or resolve arm:", e)
        print("        Make sure roscore is running and the AMBF simulator is launched with your robot/world.")
        # AMBF Python client methods such as pose_command, set_joint_pos, and watchdog are described in the repo. :contentReference[oaicite:2]{index=2}
        sys.exit(1)
    skills = SkillExecutor(bridge)

    # --- AI Planner (OpenAI tool-calling with strict schema + fallback) ---
    print("[INIT] Initializing AI planner ...")
    planner = AIPlanner(api_key=os.getenv("OPENAI_API_KEY"))
    glue = PlannerGlue(skills, safety)

    # --- Main loop ---
    print("[RUN] Demo started. Show gestures to the camera.")
    last_gesture = None
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[ERR] Webcam frame grab failed.")
                break

            # Gesture inference
            out = gesture_rec.infer(frame)
            gesture = out.get("gesture_name", "none")

            # Draw HUD
            if not args.headless:
                draw_hud(frame, gesture_text=gesture if gesture != "none" else "")

            # For stability, only trigger on gesture transitions or keep a cooldown.
            trigger = (gesture != "none" and gesture != last_gesture)
            last_gesture = gesture

            if trigger:
                # Translate to canonical intent
                canonical = intent_parser.to_canonical(gesture, {"handedness": out.get("handedness")})
                print(f"[INTENT] {gesture} -> {canonical}")

                # Build scene state (extend/replace with real perception targets)
                scene_state = build_scene_state(safety, args.arm_name)

                # Request plan from AI (or fallback), then safety vet and execute
                try:
                    plan = planner.plan(canonical, scene_state)
                except Exception as e:
                    print("[ERR] Planner failed:", e)
                    plan = None

                if plan:
                    # Pretty-print the plan JSON
                    try:
                        print("[PLAN]\n" + plan.model_dump_json(indent=2))
                    except Exception:
                        print("[PLAN]", plan.model_dump())

                    # Execute via safety→skills
                    try:
                        glue.execute_plan(plan)
                        print("[EXEC] Plan execution completed.")
                    except Exception as e:
                        print("[ERR] Execution error:", e)

            # UI / Quit
            if not args.headless:
                cv2.imshow("Gesture Control", frame)
                k = cv2.waitKey(1) & 0xFF
                if k == ord('q'):
                    print("[INFO] Quit requested by user.")
                    break
            else:
                # In headless mode, avoid tight loops
                time.sleep(0.01)

    except KeyboardInterrupt:
        print("\n[INFO] KeyboardInterrupt received. Exiting loop.")
    finally:
        # Cleanup resources
        try:
            bridge.cleanup()
        except Exception:
            pass
        cap.release()
        if not args.headless:
            cv2.destroyAllWindows()
        print("[CLEANUP] Resources released. Goodbye.")


if __name__ == "__main__":
    main()
