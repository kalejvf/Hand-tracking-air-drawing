import numpy as np
from drawing_logic import DrawingCanvas
from gesture_logic import detect_gesture


def _base_hand_fist():
    """Genera 21 landmarks simulando un puño cerrado."""
    pts = [(0.5, 0.5, 0.0) for _ in range(21)]
    pts[0] = (0.5, 0.85, 0.0)
    pts[4] = (0.52, 0.60, 0.0)
    pts[3] = (0.50, 0.62, 0.0)
    pts[5] = (0.48, 0.55, 0.0)

    pts[6] = (0.48, 0.45, 0.0)
    pts[8] = (0.48, 0.52, 0.0)
    pts[10] = (0.52, 0.45, 0.0)
    pts[12] = (0.52, 0.52, 0.0)
    pts[14] = (0.56, 0.46, 0.0)
    pts[16] = (0.56, 0.53, 0.0)
    pts[18] = (0.60, 0.48, 0.0)
    pts[20] = (0.60, 0.55, 0.0)
    return pts


def test_detect_gesture_index():
    pts = _base_hand_fist()
    pts[6] = (0.48, 0.45, 0.0)
    pts[8] = (0.48, 0.25, 0.0)
    assert detect_gesture(pts) == "indice"


def test_detect_gesture_fist():
    pts = _base_hand_fist()
    assert detect_gesture(pts) == "puño"


def test_detect_gesture_open_palm():
    pts = [(0.5, 0.5, 0.0) for _ in range(21)]
    pts[5] = (0.45, 0.55, 0.0)
    pts[3] = (0.40, 0.60, 0.0)
    pts[4] = (0.30, 0.55, 0.0)

    for pip_idx, tip_idx, x_val in [(6, 8, 0.45), (10, 12, 0.50), (14, 16, 0.55), (18, 20, 0.60)]:
        pts[pip_idx] = (x_val, 0.45, 0.0)
        pts[tip_idx] = (x_val, 0.20, 0.0)

    assert detect_gesture(pts) == "palma"


def test_detect_gesture_victory():
    pts = _base_hand_fist()
    pts[6] = (0.48, 0.45, 0.0)
    pts[8] = (0.48, 0.22, 0.0)
    pts[10] = (0.52, 0.45, 0.0)
    pts[12] = (0.52, 0.22, 0.0)
    assert detect_gesture(pts) == "victoria"


def test_detect_gesture_unknown_invalid_length():
    assert detect_gesture([]) == "desconocido"
    assert detect_gesture([(0.1, 0.2, 0.0)] * 10) == "desconocido"


def test_drawing_canvas_accumulates_and_clears():
    canvas = DrawingCanvas(color=(255, 0, 0), thickness=4)
    frame = np.zeros((200, 200, 3), dtype=np.uint8)

    canvas.update((20, 20), (100, 100), draw_active=True, frame_shape=frame.shape)
    out = canvas.draw_on_frame(frame)
    assert np.any(out > 0)

    canvas.clear()
    out_after_clear = canvas.draw_on_frame(frame)
    assert np.count_nonzero(out_after_clear) == 0 