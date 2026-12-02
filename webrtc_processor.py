import threading
import time
import av
import cv2
from streamlit_webrtc import VideoProcessorBase

from drawing_logic import DrawingCanvas
from gesture_logic import detect_gesture
from hand_tracker import HandTracker
from visualization import draw_info


class HandProcessor(VideoProcessorBase):
    def __init__(self):
        self.tracker = HandTracker()
        self.canvas = DrawingCanvas()
        self._lock = threading.Lock()
        self._last_time = time.perf_counter()
        self._fps = 0.0
        self._last_gesture = "NINGUNO"

    def set_color(self, color):
        with self._lock:
            self.canvas.set_color(color)

    def set_thickness(self, thickness):
        with self._lock:
            self.canvas.set_thickness(thickness)

    def clear_canvas(self):
        with self._lock:
            self.canvas.clear()

    def get_last_gesture(self):
        with self._lock:
            return self._last_gesture

    def has_drawings(self):
        with self._lock:
            return bool(getattr(self.canvas, "has_drawings", False))

    def _update_fps(self):
        now = time.perf_counter()
        elapsed = now - self._last_time
        self._last_time = now
        if elapsed > 0:
            instant_fps = 1.0 / elapsed
            self._fps = instant_fps if self._fps == 0.0 else (0.85 * self._fps + 0.15 * instant_fps)
        return self._fps

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1) #Esta es la línea que voltea el video en espejo
        fps = self._update_fps()

        landmarks = self.tracker.process_frame(img)
        gesture = detect_gesture(landmarks)

        with self._lock:
            self._last_gesture = gesture
            self.canvas.update(img, landmarks, gesture)
            combined = self.canvas.overlay(img)

        output_img = draw_info(combined, gesture, fps)
        if output_img is None:
            output_img = combined

        return av.VideoFrame.from_ndarray(output_img, format="bgr24")