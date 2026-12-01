from typing import List, Tuple

Landmark = Tuple[float, float, float]


def _finger_extended(landmarks: List[Landmark], tip_idx: int, pip_idx: int) -> bool:
    """Devuelve True si el dedo está extendido comparando punta (tip) vs articulación PIP."""
    return landmarks[tip_idx][1] < landmarks[pip_idx][1]


def detect_gesture(landmarks: List[Landmark]) -> str:
    """
    Clasifica el gesto de la mano a partir de 21 landmarks normalizados (x, y, z).
    Retorna: 'indice', 'puño', 'palma', 'victoria' o 'desconocido'.
    """
    if not landmarks or len(landmarks) != 21:
        return "desconocido"

    index_up = _finger_extended(landmarks, 8, 6)
    middle_up = _finger_extended(landmarks, 12, 10)
    ring_up = _finger_extended(landmarks, 16, 14)
    pinky_up = _finger_extended(landmarks, 20, 18)

    thumb_tip_x = landmarks[4][0]
    thumb_ip_x = landmarks[3][0]
    index_mcp_x = landmarks[5][0]
    thumb_up = abs(thumb_tip_x - index_mcp_x) > abs(thumb_ip_x - index_mcp_x)

    extended_count = sum([thumb_up, index_up, middle_up, ring_up, pinky_up])

    if index_up and not middle_up and not ring_up and not pinky_up:
        return "indice"

    if index_up and middle_up and not ring_up and not pinky_up:
        return "victoria"

    if extended_count >= 4 and index_up and middle_up and ring_up and pinky_up:
        return "palma"

    if not index_up and not middle_up and not ring_up and not pinky_up:
        return "puño"

    return "desconocido" 