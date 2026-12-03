"""Lienzo donde se acumulan los trazos dibujados en el aire.

El lienzo es una imagen BGR del mismo tamaño que el video. Los píxeles
en negro (0, 0, 0) se consideran transparentes al mezclar el lienzo con
el frame de la cámara, por lo que el dibujo se ve "encima" del video sin
tapar los landmarks de la mano.
"""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np

Point = Tuple[int, int]
Color = Tuple[int, int, int]


class DrawingCanvas:
    def __init__(
        self,
        color: Color = (0, 255, 0),
        thickness: int = 5,
        eraser_thickness: int = 45,
    ) -> None:
        self.canvas: Optional[np.ndarray] = None
        self.color: Color = color
        self.thickness: int = thickness
        self.eraser_thickness: int = eraser_thickness
        self.strokes: int = 0

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _ensure_canvas(self, shape: Tuple[int, int, int]) -> None:
        height, width = shape[0], shape[1]
        if (
            self.canvas is None
            or self.canvas.shape[0] != height
            or self.canvas.shape[1] != width
        ):
            self.canvas = np.zeros((height, width, 3), dtype=np.uint8)
            self.strokes = 0

    # ------------------------------------------------------------------
    # API principal
    # ------------------------------------------------------------------
    def update(
        self,
        prev_pos: Optional[Point],
        curr_pos: Optional[Point],
        draw_active: bool,
        frame_shape: Optional[Tuple[int, int, int]] = None,
        color: Optional[Color] = None,
        thickness: Optional[int] = None,
        erase: bool = False,
    ) -> None:
        """Pinta un segmento entre ``prev_pos`` y ``curr_pos``.

        Si ``draw_active`` es False no se dibuja nada (el lápiz está
        levantado). Con ``erase=True`` el segmento borra lo ya dibujado.
        """
        if color is not None:
            self.color = color
        if thickness is not None and thickness > 0:
            self.thickness = thickness

        if frame_shape is not None:
            self._ensure_canvas(frame_shape)
        elif self.canvas is None and curr_pos is not None:
            self.canvas = np.zeros((480, 640, 3), dtype=np.uint8)

        if self.canvas is None or not draw_active or curr_pos is None:
            return

        start_point = prev_pos if prev_pos is not None else curr_pos

        if erase:
            cv2.line(
                self.canvas,
                start_point,
                curr_pos,
                (0, 0, 0),
                self.eraser_thickness,
                lineType=cv2.LINE_AA,
            )
            return

        if prev_pos is None:
            self.strokes += 1

        cv2.line(
            self.canvas,
            start_point,
            curr_pos,
            self.color,
            self.thickness,
            lineType=cv2.LINE_AA,
        )
        # Punto en la punta para que los trazos cortos no se pierdan.
        cv2.circle(
            self.canvas,
            curr_pos,
            max(1, self.thickness // 2),
            self.color,
            -1,
            lineType=cv2.LINE_AA,
        )

    def draw_on_frame(self, frame: np.ndarray) -> np.ndarray:
        """Superpone el lienzo sobre el frame sin tapar los landmarks."""
        if frame is None:
            return frame

        self._ensure_canvas(frame.shape)
        assert self.canvas is not None

        mask = np.any(self.canvas > 0, axis=-1)
        output = frame.copy()
        output[mask] = self.canvas[mask]
        return output

    def has_content(self) -> bool:
        if self.canvas is None:
            return False
        return bool(np.any(self.canvas))

    def snapshot(self) -> Optional[np.ndarray]:
        """Copia del lienzo tal cual (fondo negro = transparente)."""
        if self.canvas is None:
            return None
        return self.canvas.copy()

    def to_png_bytes(self, background: int = 255) -> bytes:
        """Exporta el dibujo como PNG con fondo blanco."""
        if self.canvas is None:
            height, width = 480, 640
            canvas = np.zeros((height, width, 3), dtype=np.uint8)
        else:
            canvas = self.canvas

        output = np.full_like(canvas, background)
        mask = np.any(canvas > 0, axis=-1)
        output[mask] = canvas[mask]

        ok, buffer = cv2.imencode(".png", output)
        if not ok:
            raise RuntimeError("No se pudo codificar el dibujo como PNG")
        return buffer.tobytes()

    def clear(self) -> None:
        """Borra todo el contenido del lienzo."""
        if self.canvas is not None:
            self.canvas.fill(0)
        self.strokes = 0
