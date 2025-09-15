import cv2
import numpy as np
from typing import Dict, Optional, Tuple

# Using the Task API (MediaPipe Hand Landmarker)
# Docs: ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe.framework.formats import landmark_pb2

GESTURE_NONE = "none"

class GestureRecognizer:
    def __init__(self, num_hands: int = 1, min_hand_detection_confidence: float = 0.6):
        base_options = python.BaseOptions(model_asset_path=None)  # use default bundled model
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=num_hands,
            min_hand_detection_confidence=min_hand_detection_confidence,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.last_landmarks_image = None
        self.last_world_landmarks = None

    def infer(self, frame_bgr: np.ndarray) -> Dict:
        """Returns dict with fields:
           - gesture_name (pinch/open_palm/fist/point/okay/none)
           - handedness ('Left'/'Right'/None)
           - landmarks_img (21 x,y)
           - landmarks_world (21 x,y,z in meters)
        """
        mp_image = mp_image_from_bgr(frame_bgr)
        result = self.detector.detect(mp_image)
        if not result.hand_landmarks:
            return {"gesture_name": GESTURE_NONE, "handedness": None, "landmarks_img": [], "landmarks_world": []}

        # Take first hand for 1-hand control
        hand_landmarks = result.hand_landmarks[0]
        handedness = result.handedness[0][0].category_name if result.handedness else None

        lms_img = [(lm.x, lm.y) for lm in hand_landmarks]
        lms_world = []
        if result.hand_world_landmarks:
            hw = result.hand_world_landmarks[0]
            lms_world = [(lm.x, lm.y, lm.z) for lm in hw]

        gesture_name = classify_gesture_simple(hand_landmarks)  # heuristic classifier

        return {
            "gesture_name": gesture_name,
            "handedness": handedness,
            "landmarks_img": lms_img,
            "landmarks_world": lms_world,
        }

def mp_image_from_bgr(bgr):
    from mediapipe.tasks.python.vision.core.vision_task_running_mode import VisionTaskRunningMode
    # The HandLandmarker expects MP Image
    from mediapipe import Image
    # Convert BGR to RGB
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return Image(image_format=ImageFormat.SRGB, data=rgb)


# --- Simple, deterministic gesture classification using landmark geometry ---
# MediaPipe provides 21 canonical landmarks; we use distances/angles to detect
# pinch/ok/fist/open-palm/point. See hand landmarker docs for landmark semantics.
# Docs mention output formats and world coordinates. 
# (We keep rules transparent for reproducibility.) 
def classify_gesture_simple(hand_landmarks: landmark_pb2.NormalizedLandmarkList) -> str:
    pts = [(lm.x, lm.y) for lm in hand_landmarks]
    # Indexed fingers: thumb tip=4, index tip=8, middle tip=12, ring tip=16, pinky tip=20
    def dist(i,j): 
        dx = pts[i][0]-pts[j][0]; dy = pts[i][1]-pts[j][1]; 
        return (dx*dx+dy*dy)**0.5

    thumb_tip, index_tip = 4, 8
    middle_tip, ring_tip, pinky_tip = 12, 16, 20

    # Pinch: thumb-index close, others not strongly extended
    if dist(thumb_tip, index_tip) < 0.045:
        return "pinch"

    # Fist: all fingertips near wrist (landmark 0) — very rough
    wrist = 0
    if all(dist(t, wrist) < 0.25 for t in [thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip]):
        return "fist"

    # Open palm: tips far from wrist and fairly aligned
    if all(dist(t, wrist) > 0.35 for t in [index_tip, middle_tip, ring_tip, pinky_tip]):
        return "open_palm"

    # Point: index extended, others curled
    if dist(index_tip, wrist) > 0.40 and dist(middle_tip, wrist) < 0.30:
        return "point"

    # OK: thumb-index close AND middle/others extended
    if dist(thumb_tip, index_tip) < 0.06 and dist(middle_tip, wrist) > 0.35:
        return "okay"

    return GESTURE_NONE


def webcam_loop(debug_window: bool = True):
    cap = cv2.VideoCapture(0)
    rec = GestureRecognizer()
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        out = rec.infer(frame)
        if debug_window:
            cv2.putText(frame, f"Gesture: {out['gesture_name']}", (10,30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,255,0), 2)
            cv2.imshow("Gesture Debug", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    webcam_loop()
