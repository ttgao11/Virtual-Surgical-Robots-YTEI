import cv2

class Camera:
    def __init__(self, camera_id=0, window_name="Gesture Recognition"):
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            raise RuntimeError("❌ Could not open webcam")
        self.window_name = window_name

    def get_frame(self):
        """Capture a single frame from the webcam."""
        ret, frame = self.cap.read()
        if not ret:
            raise RuntimeError("❌ Failed to capture frame")
        # Flip horizontally for a mirror view
        frame = cv2.flip(frame, 1)
        return frame

    def show(self, frame, overlay_text=None):
        """Display frame in a window, optionally with overlay text."""
        if overlay_text:
            cv2.putText(
                frame, overlay_text, (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
            )
        cv2.imshow(self.window_name, frame)

    def is_running(self):
        """Check if the ESC key has been pressed to quit."""
        return cv2.waitKey(1) & 0xFF != 27

    def release(self):
        """Release camera and close OpenCV windows."""
        self.cap.release()
        cv2.destroyAllWindows()


# Quick test to ensure camera is working
if __name__ == "__main__":
    cam = Camera()
    while True:
        frame = cam.get_frame()
        cam.show(frame, overlay_text="Camera OK")
        if not cam.is_running():
            break
    cam.release()