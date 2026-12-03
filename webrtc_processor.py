"""Procesador de video que conecta la cámara del navegador con el dibujo.

``streamlit-webrtc`` crea una instancia de :class:`HandProcessor` por
sesión y llama a ``recv()`` con cada frame que llega desde el navegador.
Aquí se detecta la mano, se interpreta el gesto, se actualiza el lienzo
y se devuelve el frame anotado.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Any, Dict, Optional, Tuple

import av
import cv2
import numpy as np
from streamlit_webrtc import VideoProcessorBase

from drawing_logic import DrawingCanvas
from gesture_logic import detect_gesture, is_drawing_gesture, is_erasing_gesture
from hand_tracker import HandTracker
from visualization import draw_info

logger = logging.getLogger(__name__)

INDEX_TIP = 8


class HandProcessor(VideoProcessorBase):
    """Procesa cada frame: detecta la mano, dibuja y devuelve el video."""

    def __init__(self) -> None:
        self.tracker = HandTracker()
        self.canvas = DrawingCanvas()

        # El estado se comparte con el hilo de Streamlit (botones, panel de
        # estado y descarga del dibujo), por eso todo va protegido por lock.
        self._lock = threading.RLock()

        self._mirror = True
        self._smoothing = 0.5
        self._show_landmarks = True

        self._last_time = time.perf_counter()
        self._fps = 0.0

        self._gesture = "desconocido"
        self._drawing = False
        self._erasing = False
        self._prev_pos: Optional[Tuple[int, int]] = None
        self._smooth_pos: Optional[Tuple[float, float]] = None

    # ------------------------------------------------------------------
    # Configuración (se llama desde la interfaz de Streamlit)
    # ------------------------------------------------------------------
    def set_color(self, color: Tuple[int, int, int]) -> None:
        with self._lock:
            self.canvas.color = tuple(int(c) for c in color)

    def set_thickness(self, thickness: int) -> None:
        with self._lock:
            if thickness > 0:
                self.canvas.thickness = int(thickness)

    def set_smoothing(self, smoothing: float) -> None:
        with self._lock:
            self._smoothing = max(0.0, min(0.9, float(smoothing)))

    def set_show_landmarks(self, show: bool) -> None:
        with self._lock:
            self._show_landmarks = bool(show)

    def set_mirror(self, mirror: bool) -> None:
        with self._lock:
            self._mirror = bool(mirror)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def clear_canvas(self) -> None:
        with self._lock:
            self.canvas.clear()
            self._prev_pos = None
            self._smooth_pos = None

    def snapshot_png(self) -> bytes:
        """Devuelve el dibujo actual como PNG (fondo blanco)."""
        with self._lock:
            return self.canvas.to_png_bytes()

    # ------------------------------------------------------------------
    # Estado para la interfaz
    # ------------------------------------------------------------------
    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "gesture": self._gesture,
                "drawing": self._drawing,
                "erasing": self._erasing,
                "fps": self._fps,
                "has_drawing": self.canvas.has_content(),
                "strokes": self.canvas.strokes,
            }

    def get_current_gesture(self) -> str:
        with self._lock:
            return self._gesture

    def get_last_gesture(self) -> str:
        return self.get_current_gesture()

    def has_drawings(self) -> bool:
        with self._lock:
            return self.canvas.has_content()

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _update_fps(self) -> float:
        now = time.perf_counter()
        elapsed = now - self._last_time
        self._last_time = now
        if elapsed > 0:
            instant = 1.0 / elapsed
            self._fps = instant if self._fps == 0.0 else (0.85 * self._fps + 0.15 * instant)
        return self._fps

    @staticmethod
    def _index_tip_px(landmarks, width: int, height: int) -> Optional[Tuple[int, int]]:
        if not landmarks or len(landmarks) <= INDEX_TIP:
            return None
        x_norm, y_norm = landmarks[INDEX_TIP][0], landmarks[INDEX_TIP][1]
        x_px = int(max(0, min(width - 1, round(x_norm * width))))
        y_px = int(max(0, min(height - 1, round(y_norm * height))))
        return (x_px, y_px)

    def _smooth_to(self, point: Tuple[int, int]) -> Tuple[int, int]:
        """Suaviza la posición del dedo para reducir el temblor del trazo."""
        alpha = 1.0 - self._smoothing
        if self._smooth_pos is None:
            self._smooth_pos = (float(point[0]), float(point[1]))
        else:
            self._smooth_pos = (
                alpha * point[0] + (1.0 - alpha) * self._smooth_pos[0],
                alpha * point[1] + (1.0 - alpha) * self._smooth_pos[1],
            )
        return int(round(self._smooth_pos[0])), int(round(self._smooth_pos[1]))

    # ------------------------------------------------------------------
    # Loop de video
    # ------------------------------------------------------------------
    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")

        with self._lock:
            mirror = self._mirror
            show_landmarks = self._show_landmarks
        if mirror:
            img = cv2.flip(img, 1)

        height, width = img.shape[:2]
        fps = self._update_fps()

        try:
            annotated, landmarks = self.tracker.process_frame(img, draw=show_landmarks)
        except Exception:  # nunca dejamos caer el stream por un frame malo
            logger.exception("Error procesando el frame con MediaPipe")
            return av.VideoFrame.from_ndarray(img, format="bgr24")

        gesture = detect_gesture(landmarks) if landmarks is not None else "desconocido"
        tip = self._index_tip_px(landmarks, width, height)

        with self._lock:
            drawing = bool(tip) and is_drawing_gesture(gesture)
            erasing = bool(tip) and is_erasing_gesture(gesture)

            if drawing or erasing:
                curr_pos = self._smooth_to(tip) if drawing else tip
                self.canvas.update(
                    prev_pos=self._prev_pos,
                    curr_pos=curr_pos,
                    draw_active=True,
                    frame_shape=annotated.shape,
                    erase=erasing,
                )
                self._prev_pos = curr_pos
            else:
                # Lápiz levantado: el próximo trazo empieza de cero.
                self._prev_pos = None
                self._smooth_pos = None

            self._gesture = gesture
            self._drawing = drawing
            self._erasing = erasing

            combined = self.canvas.draw_on_frame(annotated)
            color = self.canvas.color
            thickness = self.canvas.thickness

        output = draw_info(
            combined,
            gesture,
            fps,
            drawing=drawing,
            erasing=erasing,
            color=color,
            thickness=thickness,
        )
        return av.VideoFrame.from_ndarray(output, format="bgr24")
