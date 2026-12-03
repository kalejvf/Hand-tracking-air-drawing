import numpy as np
import pytest

av = pytest.importorskip("av")

from webrtc_processor import HandProcessor


def _frame(width=640, height=480):
    return av.VideoFrame.from_ndarray(
        np.zeros((height, width, 3), dtype=np.uint8), format="bgr24"
    )


def _hand_index_only(tip_x=0.3, tip_y=0.3):
    pts = [(0.5, 0.6, 0.0) for _ in range(21)]
    pts[0] = (0.5, 0.9, 0.0)
    pts[5] = (0.5, 0.5, 0.0)
    pts[6] = (0.5, 0.55, 0.0)
    pts[8] = (tip_x, tip_y, 0.0)
    return pts


def _hand_palm():
    pts = [(0.5, 0.6, 0.0) for _ in range(21)]
    pts[0] = (0.5, 0.9, 0.0)
    pts[5] = (0.45, 0.55, 0.0)
    pts[8] = (0.45, 0.25, 0.0)
    pts[10] = (0.50, 0.55, 0.0)
    pts[12] = (0.50, 0.25, 0.0)
    pts[14] = (0.55, 0.56, 0.0)
    pts[16] = (0.55, 0.26, 0.0)
    pts[18] = (0.60, 0.57, 0.0)
    pts[20] = (0.60, 0.27, 0.0)
    return pts


class FakeTracker:
    """Sustituye a MediaPipe con una secuencia de landmarks prefabricada."""

    def __init__(self, sequence):
        self.sequence = list(sequence)
        self.calls = 0

    def process_frame(self, frame, draw=True):
        self.calls += 1
        landmarks = self.sequence.pop(0) if len(self.sequence) > 1 else self.sequence[0]
        return frame, landmarks


class ExplodingTracker:
    def process_frame(self, frame, draw=True):
        raise RuntimeError("fallo simulado de MediaPipe")


def test_recv_es_un_metodo_de_instancia():
    # Este era el bug principal: recv estaba fuera de la clase y
    # streamlit-webrtc recibía NotImplementedError.
    assert "recv" in HandProcessor.__dict__
    processor = HandProcessor()
    assert callable(processor.recv)


def test_flujo_completo_dibuja_y_pausa():
    processor = HandProcessor()
    processor.set_smoothing(0.0)
    processor.tracker = FakeTracker(
        [
            _hand_index_only(0.30, 0.30),
            _hand_index_only(0.45, 0.30),
            _hand_index_only(0.60, 0.30),
            _hand_palm(),
        ]
    )

    out = processor.recv(_frame())
    assert out.width == 640 and out.height == 480
    status = processor.get_status()
    assert status["gesture"] == "indice"
    assert status["drawing"] is True
    assert status["has_drawing"] is True

    for _ in range(2):
        processor.recv(_frame())

    processor.recv(_frame())  # palma -> pausa
    status = processor.get_status()
    assert status["gesture"] == "palma"
    assert status["drawing"] is False
    assert status["has_drawing"] is True
    assert status["strokes"] == 1


def test_limpiar_lienzo_y_descargar_png():
    processor = HandProcessor()
    processor.tracker = FakeTracker([_hand_index_only(0.5, 0.4)])
    processor.recv(_frame())

    assert processor.has_drawings()
    data = processor.snapshot_png()
    assert data.startswith(b"\x89PNG")

    processor.clear_canvas()
    assert not processor.has_drawings()
    assert processor.get_status()["strokes"] == 0


def test_un_error_del_tracker_no_tumba_el_stream():
    processor = HandProcessor()
    processor.tracker = ExplodingTracker()

    out = processor.recv(_frame())
    assert out.width == 640
    assert processor.get_status()["drawing"] is False


def test_landmarks_ausentes_no_rompen():
    processor = HandProcessor()
    processor.tracker = FakeTracker([None])
    processor.recv(_frame())
    status = processor.get_status()
    assert status["gesture"] == "desconocido"
    assert status["has_drawing"] is False
