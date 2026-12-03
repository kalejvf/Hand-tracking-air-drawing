"""HUD que se dibuja sobre el video: gesto, modo y FPS."""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np

Color = Tuple[int, int, int]

_GREEN = (80, 240, 120)
_ORANGE = (0, 165, 255)
_GRAY = (200, 200, 200)
_WHITE = (255, 255, 255)


def draw_info(
    frame: np.ndarray,
    gesture: str,
    fps: float,
    drawing: bool = False,
    erasing: bool = False,
    color: Color = (0, 255, 0),
    thickness: int = 5,
) -> np.ndarray:
    """Dibuja un panel con el estado actual en la esquina superior izquierda."""
    if frame is None:
        return frame

    output = frame.copy()
    panel_width, panel_height = 300, 122

    overlay = output.copy()
    cv2.rectangle(overlay, (10, 10), (panel_width, panel_height), (25, 25, 25), -1)
    cv2.addWeighted(overlay, 0.65, output, 0.35, 0, output)

    if drawing:
        estado, estado_color = "DIBUJANDO", _GREEN
    elif erasing:
        estado, estado_color = "BORRANDO", _ORANGE
    else:
        estado, estado_color = "EN PAUSA", _GRAY

    cv2.putText(
        output,
        estado,
        (22, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        estado_color,
        2,
        cv2.LINE_AA,
    )

    gesto_texto = f"Gesto: {gesture or 'ninguno'}"
    cv2.putText(
        output,
        gesto_texto,
        (22, 68),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        _WHITE,
        1,
        cv2.LINE_AA,
    )

    cv2.putText(
        output,
        f"FPS: {fps:.1f}",
        (22, 92),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 180),
        1,
        cv2.LINE_AA,
    )

    # Muestra el color del pincel y su grosor.
    cv2.circle(output, (225, 60), 12, color, -1, lineType=cv2.LINE_AA)
    cv2.circle(output, (225, 60), 12, _WHITE, 1, lineType=cv2.LINE_AA)
    cv2.putText(
        output,
        f"grosor {thickness}",
        (243, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        _WHITE,
        1,
        cv2.LINE_AA,
    )

    cv2.putText(
        output,
        "indice = dibujar | victoria = borrar | palma = pausa",
        (22, 114),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.36,
        _GRAY,
        1,
        cv2.LINE_AA,
    )

    return output
