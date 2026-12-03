"""Aplicación Streamlit: dibujo en el aire con seguimiento de mano.

Ejecutar con::

    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st
from streamlit_webrtc import webrtc_streamer

from webrtc_processor import HandProcessor

st.set_page_config(
    page_title="Dibujo en el Aire con la Mano",
    page_icon="🖐️",
    layout="wide",
)

COLORES = {
    "Verde": (0, 255, 0),
    "Rojo": (0, 0, 255),
    "Azul": (255, 0, 0),
    "Amarillo": (0, 255, 255),
    "Cian": (255, 255, 0),
    "Magenta": (255, 0, 255),
    "Blanco": (255, 255, 255),
}

TRANSLATIONS = {
    "start": "INICIAR",
    "stop": "DETENER",
    "select_device": "Seleccionar dispositivo",
    "media_api_not_available": "La API de medios no está disponible en este navegador.",
    "device_ask_permission": "Permite el acceso a la cámara para comenzar.",
    "device_not_available": "No se encontró una cámara disponible.",
    "device_access_denied": "Permiso de cámara denegado. Habilítalo en tu navegador.",
    "select_camera": "Seleccionar cámara",
    "turn_camera_on": "Encender cámara",
    "turn_camera_off": "Apagar cámara",
}

st.title("🖐️ Dibujo en el Aire con Seguimiento de Mano")
st.caption(
    "Dibuja frente a la cámara usando el dedo índice. "
    "El trazo se queda flotando sobre el video en tiempo real."
)

with st.expander("¿Cómo se usa? Gestos disponibles", expanded=False):
    st.markdown(
        """
| Gesto | Acción |
|---|---|
| ☝️ Índice levantado | Dibujar (el pincel baja) |
| ✌️ Victoria (índice + medio) | Borrar lo que está debajo del dedo |
| 🖐️ Palma abierta | Pausa (el pincel se levanta) |
| ✊ Puño cerrado | Pausa |

1. Pulsa **INICIAR** y permite el acceso a la cámara.
2. Elige color y grosor del pincel en el panel derecho.
3. Levanta solo el índice y mueve la mano para dibujar.
4. Usa **Limpiar lienzo** o el gesto de victoria para borrar.
5. Descarga tu dibujo en PNG cuando termines.
"""
    )

col_video, col_controles = st.columns([3, 1.25], gap="large")

with col_video:
    ctx = webrtc_streamer(
        key="air-drawing-stream",
        video_processor_factory=HandProcessor,
        rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
        media_stream_constraints={
            "video": {
                "width": {"ideal": 640, "max": 640},
                "height": {"ideal": 480, "max": 480},
                "frameRate": {"ideal": 24, "max": 24},
            },
            "audio": False,
        },
        translations=TRANSLATIONS,
        async_processing=True,
    )

processor = ctx.video_processor if ctx else None

with col_controles:
    st.subheader("🎨 Pincel")

    color_name = st.selectbox("Color del trazo", list(COLORES), index=0)
    thickness = st.slider("Grosor del pincel", min_value=1, max_value=30, value=6)
    smoothing = st.slider(
        "Suavizado del trazo",
        min_value=0.0,
        max_value=0.9,
        value=0.5,
        step=0.05,
        help="Más suavizado = trazo más estable, pero con un poco más de retraso.",
    )
    show_landmarks = st.checkbox("Mostrar esqueleto de la mano", value=True)
    mirror = st.checkbox("Modo espejo (recomendado)", value=True)

    if processor is not None:
        processor.set_color(COLORES[color_name])
        processor.set_thickness(thickness)
        processor.set_smoothing(smoothing)
        processor.set_show_landmarks(show_landmarks)
        processor.set_mirror(mirror)

    st.divider()

    clear_clicked = st.button("🧹 Limpiar lienzo", use_container_width=True)
    if processor is not None and clear_clicked:
        processor.clear_canvas()

    if processor is None or not ctx.state.playing:
        st.info("Pulsa **INICIAR** para activar la cámara.")

    st.divider()

    @st.fragment(run_every=0.5)
    def render_estado(activo) -> None:
        st.subheader("📊 Estado en tiempo real")
        if activo is None:
            st.write("**Gesto:** esperando cámara…")
            st.write("**Lienzo:** sin iniciar")
            return

        status = activo.get_status()
        gestos = {
            "indice": "☝️ Índice (dibujar)",
            "victoria": "✌️ Victoria (borrar)",
            "palma": "🖐️ Palma (pausa)",
            "puño": "✊ Puño (pausa)",
            "pulgar": "👍 Pulgar",
            "desconocido": "—",
        }
        st.write(f"**Gesto:** {gestos.get(status['gesture'], status['gesture'])}")
        if status["drawing"]:
            st.success("Dibujando")
        elif status["erasing"]:
            st.warning("Borrando")
        else:
            st.write("**Modo:** pausa")

        st.write(f"**FPS:** {status['fps']:.1f}")
        st.write(f"**Trazos:** {status['strokes']}")
        st.write(
            "**Lienzo:** con dibujo" if status["has_drawing"] else "**Lienzo:** vacío"
        )

        if status["has_drawing"]:
            st.download_button(
                "⬇️ Descargar dibujo (PNG)",
                data=activo.snapshot_png(),
                file_name="dibujo_en_el_aire.png",
                mime="image/png",
                use_container_width=True,
            )

    render_estado(processor)
