"""Seguimiento de manos con MediaPipe.

Este módulo encapsula MediaPipe y entrega los 21 landmarks en un formato
sencillo: una lista de tuplas ``(x, y, z)`` con coordenadas normalizadas
(0.0 a 1.0) respecto al ancho y alto del frame. Así el resto del proyecto
no depende de los objetos protobuf de la librería.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

import cv2
import mediapipe as mp

Landmark = Tuple[float, float, float]
Landmarks = List[Landmark]


class HandTracker:
    """Detecta una mano por frame y devuelve sus landmarks normalizados."""

    def __init__(
        self,
        max_num_hands: int = 1,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.5,
        model_complexity: int = 0,
    ) -> None:
        self._mp_hands = mp.solutions.hands
        self.hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=model_complexity,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._drawing = mp.solutions.drawing_utils
        self._connections = self._mp_hands.HAND_CONNECTIONS

    def process_frame(
        self, frame, draw: bool = True
    ) -> Tuple["cv2.Mat", Optional[Landmarks]]:
        """Procesa un frame BGR y devuelve ``(frame_anotado, landmarks)``.

        ``landmarks`` es ``None`` cuando no se detecta ninguna mano.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.hands.process(rgb)
        rgb.flags.writeable = True

        landmarks: Optional[Landmarks] = None
        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            landmarks = [(lm.x, lm.y, lm.z) for lm in hand.landmark]
            if draw:
                self._drawing.draw_landmarks(frame, hand, self._connections)

        return frame, landmarks

    def close(self) -> None:
        """Libera el grafo de MediaPipe."""
        self.hands.close()
