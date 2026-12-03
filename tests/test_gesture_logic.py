import numpy as np
import pytest

from drawing_logic import DrawingCanvas
from gesture_logic import detect_gesture, is_drawing_gesture, is_erasing_gesture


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
    assert detect_gesture(None) == "desconocido"
    assert detect_gesture([(0.1, 0.2, 0.0)] * 10) == "desconocido"


def test_detect_gesture_accepts_mediapipe_objects():
    """Los landmarks de MediaPipe son objetos, no tuplas.

    Este era el bug que rompía la app: ``landmarks[8][1]`` lanzaba
    ``TypeError`` porque ``NormalizedLandmark`` no es subscriptable.
    """
    mp = pytest.importorskip("mediapipe")
    from mediapipe.framework.formats import landmark_pb2

    lms = landmark_pb2.NormalizedLandmarkList()
    for _ in range(21):
        lm = lms.landmark.add()
        lm.x, lm.y, lm.z = 0.5, 0.5, 0.0

    lms.landmark[6].y = 0.45
    lms.landmark[8].y = 0.20
    lms.landmark[10].y = 0.45
    lms.landmark[12].y = 0.50
    lms.landmark[14].y = 0.46
    lms.landmark[16].y = 0.50
    lms.landmark[18].y = 0.48
    lms.landmark[20].y = 0.50

    assert detect_gesture(list(lms.landmark)) == "indice"
    assert detect_gesture(landmark_pb2.NormalizedLandmarkList().landmark) == "desconocido"


def test_gesture_helpers():
    assert is_drawing_gesture("indice")
    assert not is_drawing_gesture("palma")
    assert is_erasing_gesture("victoria")
    assert not is_erasing_gesture("indice")


def test_drawing_canvas_accumulates_and_clears():
    canvas = DrawingCanvas(color=(255, 0, 0), thickness=4)
    frame = np.zeros((200, 200, 3), dtype=np.uint8)

    canvas.update(None, (20, 20), draw_active=True, frame_shape=frame.shape)
    canvas.update((20, 20), (100, 100), draw_active=True, frame_shape=frame.shape)
    out = canvas.draw_on_frame(frame)
    assert np.any(out > 0)
    assert canvas.has_content()
    assert canvas.strokes == 1

    canvas.clear()
    out_after_clear = canvas.draw_on_frame(frame)
    assert np.count_nonzero(out_after_clear) == 0
    assert not canvas.has_content()
    assert canvas.strokes == 0


def test_drawing_canvas_does_not_draw_when_inactive():
    canvas = DrawingCanvas()
    frame = np.zeros((120, 160, 3), dtype=np.uint8)

    canvas.update(None, (50, 50), draw_active=False, frame_shape=frame.shape)
    assert not canvas.has_content()


def test_drawing_canvas_eraser_removes_strokes():
    canvas = DrawingCanvas(color=(0, 255, 0), thickness=6)
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    canvas.update((20, 100), (180, 100), draw_active=True, frame_shape=frame.shape)
    assert canvas.has_content()

    canvas.update((0, 100), (200, 100), draw_active=True, frame_shape=frame.shape, erase=True)
    assert not canvas.has_content()


def test_drawing_canvas_exports_png_with_white_background():
    canvas = DrawingCanvas(color=(0, 0, 255), thickness=8)
    frame = np.zeros((100, 150, 3), dtype=np.uint8)
    canvas.update((10, 10), (140, 90), draw_active=True, frame_shape=frame.shape)

    data = canvas.to_png_bytes()
    assert data.startswith(b"\x89PNG")
    assert len(data) > 100
