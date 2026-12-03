import threading
import time

import av
import cv2
import numpy as np
from streamlit_webrtc import VideoProcessorBase

from drawing_logic import DrawingCanvas
from gesture_logic import detect_gesture
from hand_tracker import HandTracker
from visualization import draw_info

VALID_GESTURES = {"indice", "victoria", "palma", "puño"}


class HandProcessor(VideoProcessorBase):
    def __init__(self):
        self.tracker = HandTracker()
        self.canvas = DrawingCanvas()
        self._lock = threading.Lock()
        self._last_time = time.perf_counter()
        self._fps = 0.0
        self._current_gesture = "NINGUNO"
        self._last_gesture = "NINGUNO"
        self._prev_pos = None
        self._has_drawings = False

    def set_color(self, color):
        with self._lock:
            self.canvas.color = color

    def set_thickness(self, thickness):
        with self._lock:
            if thickness > 0:
                self.canvas.thickness = thickness

    def clear_canvas(self):
        with self._lock:
            self.canvas.clear()
            self._prev_pos = None
            self._has_drawings = False

    def get_current_gesture(self):
        with self._lock:
            return self._current_gesture

    def get_last_gesture(self):
        with self._lock:
            return self._last_gesture

    def has_drawings(self):
        with self._lock:
            return self._has_drawings

    def _update_fps(self):
        now = time.perf_counter()
        elapsed = now - self._last_time
        self._last_time = now
        if elapsed > 0:
            instant_fps = 1.0 / elapsed
            self._fps = instant_fps if self._fps == 0.0 else (0.85 * self._fps + 0.15 * instant_fps)
        return self._fps

    @staticmethod
    def _index_tip_px(landmarks, width: int, height: int):
        if not landmarks or len(landmarks) <= 8:
            return None
        x_norm, y_norm = landmarks[8][0], landmarks[8][1]
        x_px = int(max(0, min(width - 1, round(x_norm * width))))
        y_px = int(max(0, min(height - 1, round(y_norm * height))))
        return (x_px, y_px)

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)
        fps = self._update_fps()

        frame_drawn, raw_landmarks = self.tracker.process_frame(img)
        if frame_drawn is not None:
            img = frame_drawn

        height, width = img.shape[:2]

        landmarks = None
        if raw_landmarks is not None:
            landmarks = [(lm.x, lm.y, lm.z) for lm in raw_landmarks]

        raw_gesture = detect_gesture(landmarks) if landmarks is not None else "desconocido"
        has_valid_gesture = raw_gesture in VALID_GESTURES
        gesture = raw_gesture if has_valid_gesture else "NINGUNO"

        curr_pos = self._index_tip_px(landmarks, width, height)
        draw_active = (raw_gesture == "indice") and (curr_pos is not None)

        with self._lock:
            self._current_gesture = gesture
            if has_valid_gesture:
                self._last_gesture = raw_gesture

            if draw_active:
                self.canvas.update(
                    prev_pos=self._prev_pos,
                    curr_pos=curr_pos,
                    draw_active=True,
                    frame_shape=img.shape,
                    color=self.canvas.color,
                    thickness=self.canvas.thickness,
                )
                self._prev_pos = curr_pos
            else:
                self._prev_pos = None

            combined = self.canvas.draw_on_frame(img)
            self._has_drawings = bool(
                self.canvas.canvas is not None and np.any(self.canvas.canvas > 0)
            )

        output_img = draw_info(combined, gesture, fps)
        if output_img is None:
            output_img = combined

        return av.VideoFrame.from_ndarray(output_img, format="bgr24")