import streamlit as st
from streamlit_webrtc import webrtc_streamer

from webrtc_processor import HandProcessor

st.set_page_config(page_title="Dibujo en el Aire con Seguimiento de Mano", layout="wide")

st.title("Dibujo en el Aire con Seguimiento de Mano")
st.markdown(
    """
    **Instrucciones:**
1. Pulsa **INICIAR** para activar la cámara y comenzar a procesar el video.
2. Usa los controles de color y grosor del pincel para configurar el trazo.
3. Pulsa **Limpiar lienzo** para borrar el dibujo sin cortar la transmisión.
    """
)

COLORS_BGR = {
    "Verde": (0, 255, 0),
    "Rojo": (0, 0, 255),
    "Azul": (255, 0, 0),
    "Amarillo": (0, 255, 255),
    "Blanco": (255, 255, 255),
}

col_video, col_controls = st.columns([3, 1], gap="large")

with col_controls:
    st.subheader("Controles del pincel")
    color_name = st.selectbox("Color del trazo", list(COLORS_BGR.keys()), index=0)
    thickness = st.slider("Grosor del pincel", min_value=1, max_value=25, value=5)
    clear_clicked = st.button("Limpiar lienzo", use_container_width=True)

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
        translations={
            "start": "INICIAR",
            "stop": "DETENER",
            "select_device": "SELECCIONAR DISPOSITIVO",
            "media_api_not_available": "La API de medios no está disponible en este navegador.",
            "device_not_available": "No se encontró una cámara o dispositivo disponible.",
            "permission_denied": "Permiso de cámara denegado. Habilítalo en tu navegador.",
        },
        async_processing=True,
    )

processor = ctx.video_processor if ctx else None

if processor is not None:
    processor.set_color(COLORS_BGR[color_name])
    processor.set_thickness(thickness)
    if clear_clicked:
        processor.clear_canvas()


@st.fragment(run_every=0.5)
def render_live_status(active_processor):
    st.subheader("Estado en tiempo real")
    if active_processor is not None:
        st.write(f"**Último gesto:** `{active_processor.get_last_gesture()}`")
        st.write(
            f"**Estado del lienzo:** {'Con trazos' if active_processor.has_drawings() else 'Vacío'}"
        )
    else:
        st.write("**Último gesto:** `Esperando cámara...`")
        st.write("**Estado del lienzo:** `Sin iniciar`")


with col_controls:
    st.divider()
    render_live_status(processor)