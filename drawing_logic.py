from typing import Optional, Tuple
import cv2
import numpy as np

Point = Tuple[int, int]


class DrawingCanvas:
    def __init__(self, color: Tuple[int, int, int] = (0, 255, 0), thickness: int = 5) -> None:
        self.canvas: Optional[np.ndarray] = None
        self.color: Tuple[int, int, int] = color
        self.thickness: int = thickness

    def _ensure_canvas(self, shape: Tuple[int, int, int]) -> None:
        height, width = shape[0], shape[1]
        if self.canvas is None or self.canvas.shape[0] != height or self.canvas.shape[1] != width:
            self.canvas = np.zeros((height, width, 3), dtype=np.uint8)

    def update(
        self,
        prev_pos: Optional[Point],
        curr_pos: Optional[Point],
        draw_active: bool,
        frame_shape: Optional[Tuple[int, int, int]] = None,
        color: Optional[Tuple[int, int, int]] = None,
        thickness: Optional[int] = None,
    ) -> None:
        """Dibuja una línea entre prev_pos y curr_pos cuando draw_active es True."""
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
        cv2.line(self.canvas, start_point, curr_pos, self.color, self.thickness)

    def draw_on_frame(self, frame: np.ndarray) -> np.ndarray:
        """Superpone el lienzo acumulado sobre el frame sin tapar los landmarks."""
        if frame is None:
            return frame

        self._ensure_canvas(frame.shape)
        assert self.canvas is not None

        mask = np.any(self.canvas > 0, axis=-1)
        output = frame.copy()
        output[mask] = self.canvas[mask]
        return output

    def clear(self) -> None:
        """Borra todo el contenido del lienzo."""
        if self.canvas is not None:
            self.canvas.fill(0) 