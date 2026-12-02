import numpy as np


class DrawingCanvas:
    def __init__(self):
        self.canvas = None
        self.color = (0, 255, 0)
        self.thickness = 5
        self.has_drawings = False

    def set_color(self, color):
        self.color = color

    def set_thickness(self, thickness):
        self.thickness = thickness

    def update(self, frame, landmarks, gesture):
        if self.canvas is None:
            self.canvas = np.zeros_like(frame)

    def overlay(self, frame):
        if self.canvas is None:
            return frame
        mask = np.any(self.canvas > 0, axis=-1)
        output = frame.copy()
        output[mask] = self.canvas[mask]
        return output

    def clear(self):
        if self.canvas is not None:
            self.canvas.fill(0)
        self.has_drawings = False