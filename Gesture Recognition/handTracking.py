import cv2
import mediapipe as mp

class HandTracker:
    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.7):
        self.max_hands = max_hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=self.max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils

    def get_landmarks(self, frame, draw=True):
        """
        Process a frame and return a list of hand landmarks.
        Each hand is a list of 21 landmarks, each with x, y, z.
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        all_hands = []

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                # Convert landmarks to a simple list of dicts
                hand = [{"x": lm.x, "y": lm.y, "z": lm.z} for lm in hand_landmarks.landmark]
                all_hands.append(hand)

        return all_hands

    def release(self):
        """Release any resources (if needed)."""
        self.hands.close()


# Quick prototype to test hand tracking
if __name__ == "__main__":
    from cameraStream import Camera

    cam = Camera()
    tracker = HandTracker()

    while True:
        frame = cam.get_frame()
        hands = tracker.get_landmarks(frame)

        # Show number of hands detected
        if hands:
            cam.show(frame, overlay_text=f"Hands detected: {len(hands)}")
        else:
            cam.show(frame, overlay_text="No hands")

        if not cam.is_running():
            break

    tracker.release()
    cam.release()