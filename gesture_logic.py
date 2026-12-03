"""Clasificación de gestos a partir de los 21 landmarks de la mano.

Los landmarks pueden venir como tuplas ``(x, y, z)`` (lo que entrega
``hand_tracker``) o como objetos ``NormalizedLandmark`` de MediaPipe.
Ambos formatos se aceptan para que el módulo sea fácil de probar.
"""

from __future__ import annotations

from math import hypot
from typing import Any, List, Sequence, Tuple

WRIST = 0
THUMB_TIP, THUMB_IP, THUMB_MCP = 4, 3, 2
INDEX_TIP, INDEX_PIP, INDEX_MCP = 8, 6, 5
MIDDLE_TIP, MIDDLE_PIP = 12, 10
RING_TIP, RING_PIP = 16, 14
PINKY_TIP, PINKY_PIP = 20, 18

GESTURE_LABELS = {
    "indice": "Índice levantado (dibujar)",
    "victoria": "Victoria (borrar)",
    "palma": "Palma abierta (pausa)",
    "puño": "Puño (pausa)",
    "desconocido": "Gesto no reconocido",
}


def _point(landmark: Any) -> Tuple[float, float, float]:
    """Normaliza un landmark a una tupla ``(x, y, z)``."""
    if isinstance(landmark, (tuple, list)):
        x, y = float(landmark[0]), float(landmark[1])
        z = float(landmark[2]) if len(landmark) > 2 else 0.0
        return x, y, z
    return float(landmark.x), float(landmark.y), float(landmark.z)


def _distance(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:
    return hypot(a[0] - b[0], a[1] - b[1])


def _finger_extended(
    landmarks: Sequence[Any], tip_idx: int, pip_idx: int
) -> bool:
    """True si el dedo está extendido.

    Se compara la punta con la articulación PIP. Además de la comparación
    vertical (mano derecha hacia arriba) se usa la distancia a la muñeca,
    que funciona aunque la mano esté inclinada o girada.
    """
    tip = _point(landmarks[tip_idx])
    pip = _point(landmarks[pip_idx])
    wrist = _point(landmarks[WRIST])

    if tip[1] < pip[1] - 0.01:
        return True
    return _distance(tip, wrist) > _distance(pip, wrist) * 1.10


def _thumb_extended(landmarks: Sequence[Any]) -> bool:
    """True si el pulgar está separado de la palma."""
    tip = _point(landmarks[THUMB_TIP])
    ip = _point(landmarks[THUMB_IP])
    index_mcp = _point(landmarks[INDEX_MCP])
    return abs(tip[0] - index_mcp[0]) > abs(ip[0] - index_mcp[0]) + 0.02


def detect_gesture(landmarks: Sequence[Any]) -> str:
    """Clasifica el gesto de la mano.

    Retorna uno de: ``"indice"``, ``"victoria"``, ``"palma"``, ``"puño"``
    o ``"desconocido"``.
    """
    if not landmarks or len(landmarks) != 21:
        return "desconocido"

    index_up = _finger_extended(landmarks, INDEX_TIP, INDEX_PIP)
    middle_up = _finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP)
    ring_up = _finger_extended(landmarks, RING_TIP, RING_PIP)
    pinky_up = _finger_extended(landmarks, PINKY_TIP, PINKY_PIP)
    thumb_up = _thumb_extended(landmarks)

    if index_up and middle_up and not ring_up and not pinky_up:
        return "victoria"

    if index_up and not middle_up and not ring_up and not pinky_up:
        return "indice"

    if index_up and middle_up and ring_up and pinky_up:
        return "palma"

    if not index_up and not middle_up and not ring_up and not pinky_up:
        return "puño"

    if thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
        return "pulgar"

    return "desconocido"


def is_drawing_gesture(gesture: str) -> bool:
    return gesture == "indice"


def is_erasing_gesture(gesture: str) -> bool:
    return gesture == "victoria"
