import cv2


def draw_info(frame, gesture, fps):
    """Dibuja el gesto actual y los FPS en la esquina superior izquierda sin estorbar."""
    if frame is None:
        return None

    output = frame.copy()
    gesture_text = f"Gesto: {gesture}" if gesture else "Gesto: Ninguno"
    fps_text = f"FPS: {fps:.1f}" if fps is not None else "FPS: 0.0"

    # Pequeño panel semitransparente en la esquina superior izquierda
    overlay = output.copy()
    cv2.rectangle(overlay, (10, 10), (260, 72), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.55, output, 0.45, 0, output)

    cv2.putText(
        output,
        gesture_text,
        (20, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        output,
        fps_text,
        (20, 62),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 180),
        2,
        cv2.LINE_AA,
    )

    return output