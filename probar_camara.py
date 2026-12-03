"""Prueba local de la cámara y del dibujo, sin Streamlit.

Sirve para comprobar que la cámara y MediaPipe funcionan en tu equipo
antes de abrir la app web. Usa exactamente el mismo procesador que la
aplicación, así que si aquí se dibuja, en Streamlit también.

    python probar_camara.py

Teclas: ``c`` limpia el lienzo, ``q`` o ``Esc`` sale.
"""

from __future__ import annotations

import sys

import av
import cv2

from webrtc_processor import HandProcessor


def abrir_camara() -> cv2.VideoCapture:
    """Abre la cámara con el backend más compatible en Windows."""
    if sys.platform == "win32":
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
    else:
        cap = cv2.VideoCapture(0)
    return cap


def main() -> int:
    cap = abrir_camara()
    if not cap.isOpened():
        print("No se pudo abrir la cámara. Revisa que no esté en uso por otra app.")
        return 1

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    processor = HandProcessor()
    print("Cámara lista. Dibuja con el índice. 'c' = limpiar, 'q' = salir.")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Se perdió la señal de la cámara.")
                break

            video_frame = av.VideoFrame.from_ndarray(frame, format="bgr24")
            salida = processor.recv(video_frame).to_ndarray(format="bgr24")

            estado = processor.get_status()
            cv2.putText(
                salida,
                f"gesto: {estado['gesture']} | trazos: {estado['strokes']} | "
                f"{estado['fps']:.0f} fps",
                (10, salida.shape[0] - 12),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
                cv2.LINE_AA,
            )

            cv2.imshow("Dibujo en el aire - prueba local (q para salir)", salida)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla in (ord("q"), 27):
                break
            if tecla == ord("c"):
                processor.clear_canvas()
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
