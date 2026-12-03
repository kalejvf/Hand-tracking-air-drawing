# 🖐️ Dibujo en el aire con seguimiento de mano

Aplicación que detecta tu mano con la cámara web y te permite **dibujar en
el aire**: el trazo queda flotando sobre el video en tiempo real. Está hecha
con **Python + MediaPipe + Streamlit + streamlit-webrtc**.

## Integrantes y responsabilidades

| Integrante | Responsabilidad | Archivos | Rama |
|---|---|---|---|
| Vanessa Serratos | Detección de manos y landmarks. Módulo que recibe un frame y devuelve landmarks + frame anotado. | `hand_tracker.py` | `feature/hand-tracker` |
| Azul Chagoya | Lógica de gestos, lógica del lienzo y pruebas. Clasificación de gestos, manejo del lienzo y pruebas unitarias. | `gesture_logic.py`, `drawing_logic.py`, `tests/` | `feature/gesture-drawing-logic` |
| Anette Moya | Interfaz Streamlit, WebRTC, visualización e integración. Aplicación interactiva en el navegador. | `app.py`, `webrtc_processor.py`, `visualization.py` | `feature/streamlit-interface` |

## Gestos

| Gesto | Acción |
|---|---|
| ☝️ Índice levantado | Dibujar |
| ✌️ Victoria (índice + medio) | Borrar lo que hay bajo el dedo |
| 🖐️ Palma abierta | Pausa (el pincel se levanta) |
| ✊ Puño cerrado | Pausa |

El panel derecho permite cambiar color, grosor y suavizado del trazo, limpiar
el lienzo y descargar el dibujo en PNG.

## Requisitos

- **Python 3.11** (recomendado; MediaPipe no tiene wheels para 3.13+).
- Cámara web.
- Navegador moderno (Chrome, Edge o Firefox).
- Dependencias de Python (ver [`requirements.txt`](requirements.txt)):
  `streamlit`, `streamlit-webrtc`, `opencv-python`, `mediapipe`, `numpy` y
  `pytest` para las pruebas.

## Instalación

```bash
python -m venv venv
venv\Scripts\activate            # Windows
pip install -r requirements.txt
```

## Ejecución

```bash
streamlit run app.py
```

Se abre en `http://localhost:8501`. Pulsa **INICIAR** y acepta el permiso de
cámara del navegador.

> Si el puerto 8501 está ocupado por una instancia vieja, usa
> `streamlit run app.py --server.port 8503` o cierra la otra ventana.

### Prueba sin Streamlit

Para verificar que la cámara y MediaPipe funcionan en tu equipo:

```bash
python probar_camara.py
```

Usa el mismo procesador que la app, así que si ahí dibuja, en la web también.

## Despliegue en Streamlit Community Cloud

Para publicar la app gratis desde GitHub:

1. Entra a <https://share.streamlit.io> e inicia sesión con GitHub.
2. **Create app** → **Deploy a public app from GitHub**.
3. Elige el repositorio `kalejvf/Hand-tracking-air-drawing`, rama `main` y
   archivo principal `app.py`.
4. En **Advanced settings** elige **Python 3.11**. Ojo: Community Cloud
   **ignora** `runtime.txt`; la versión solo se elige en ese diálogo y no se
   puede cambiar después (si ya desplegaste con otra, hay que borrar la app
   y volver a crearla).
5. Pulsa **Deploy**. La app queda en una URL del tipo
   `https://hand-tracking-air-drawing.streamlit.app`.

Detalles del despliegue:

- `packages.txt` instala `libgl1`, que OpenCV necesita en Linux.
- MediaPipe necesita Python 3.11 o 3.12; con 3.13 o 3.14 no hay wheels y el
  despliegue falla.
- **Cámara en la nube:** Streamlit Community Cloud puede necesitar un servidor
  TURN para que el video conecte. La app acepta estas credenciales como
  secrets (App settings → Secrets):

  ```toml
  TURN_URL = "turn:..."
  TURN_USERNAME = "..."
  TURN_PASSWORD = "..."
  ```

  Si usas Cloudflare Realtime TURN, basta con:

  ```toml
  CLOUDFLARE_TURN_KEY_ID = "..."
  CLOUDFLARE_TURN_KEY_API_TOKEN = "..."
  ```

  `streamlit-webrtc` las detecta automáticamente. En local no hace falta
  TURN: se usa el STUN de Google.

## Cómo funciona

```
Navegador (cámara)
      │  WebRTC
      ▼
streamlit-webrtc  ──►  HandProcessor.recv(frame)      [webrtc_processor.py]
                              │
                              ├─ HandTracker.process_frame  → 21 landmarks  [hand_tracker.py]
                              ├─ detect_gesture             → índice/victoria/palma/puño  [gesture_logic.py]
                              ├─ DrawingCanvas.update       → trazo acumulado  [drawing_logic.py]
                              └─ draw_info                  → HUD con gesto y FPS  [visualization.py]
                              │
                              ▼
                        frame anotado de vuelta al navegador
```

Puntos clave:

- `hand_tracker.py` entrega los landmarks como tuplas `(x, y, z)` normalizadas,
  así el resto del código no depende de los objetos protobuf de MediaPipe.
- `webrtc_processor.recv()` es el método que llama `streamlit-webrtc` por cada
  frame. Todo el estado compartido con la interfaz está protegido con un lock.
- El lienzo es una imagen negra del tamaño del video; sus píxeles se copian
  sobre el frame, por eso el dibujo no tapa la mano.
- El frame se refleja (modo espejo) para que dibujar resulte natural.

## Funciones implementadas

- Detección de una mano en tiempo real con MediaPipe (21 landmarks, modelo
  ligero `model_complexity=0`).
- Dibujo activado con el dedo índice y **suavizado** del trazo para reducir el
  temblor de la mano.
- Borrado con el gesto de victoria y botón **Limpiar lienzo**.
- Pausa automática del pincel con palma abierta o puño.
- Color del trazo (7 opciones), grosor (1–30) y nivel de suavizado (0–0.9).
- Modo espejo y opción de mostrar u ocultar el esqueleto de la mano.
- HUD dentro del video con el gesto actual y los FPS.
- Panel de estado en vivo (se actualiza cada 0.5 s) con gesto, modo, FPS,
  número de trazos y estado del lienzo.
- Descarga del dibujo como **PNG con fondo blanco**.
- Programa de prueba local sin Streamlit: `probar_camara.py`.
- 19 pruebas automatizadas (`pytest`).

## Limitaciones conocidas

- Trabaja con **una sola mano** a la vez (`max_num_hands=1`).
- Necesita buena iluminación y que la mano se vea completa dentro del encuadre.
- La clasificación de gestos usa geometría simple en 2D: si la mano está muy
  girada o inclinada puede confundir el índice con la victoria o la palma.
- El dibujo vive en memoria de la sesión: al recargar la página o detener la
  cámara se pierde (conviene descargarlo en PNG).
- No incluye deshacer/rehacer ni guardado de proyectos.
- El borrador usa un radio fijo (no ajustable desde la interfaz).
- WebRTC requiere `localhost` o HTTPS para acceder a la cámara.
- Rendimiento aproximado de 20–30 FPS en CPU, sin uso de GPU.
- MediaPipe no se instala en Python 3.13 o superior.

## Estructura del proyecto

```
app.py                 Interfaz Streamlit (video, controles, estado, descarga)
webrtc_processor.py    Procesador de video: gestos + lienzo + HUD
hand_tracker.py        Detección de mano con MediaPipe
gesture_logic.py       Clasificación de gestos
drawing_logic.py       Lienzo, trazos, borrador y exportación PNG
visualization.py       Panel de estado sobre el video
probar_camara.py       Prueba local de cámara sin Streamlit
tests/                 Pruebas unitarias y de integración
```

## Pruebas

```bash
python -m pytest tests -q
```

Cubren la clasificación de gestos (con tuplas **y** con objetos de MediaPipe),
el lienzo, el borrador, la exportación PNG, el flujo completo del procesador
con landmarks simulados y la construcción de la página de Streamlit.

## Solución de problemas

- **La cámara no abre**: ciérrala en Teams/Zoom/Meet y vuelve a intentar.
  En Windows, `probar_camara.py` usa DirectShow por compatibilidad.
- **Se ve negro o no pasa nada al pulsar INICIAR**: revisa que el navegador
  tenga permiso de cámara y que estés en `localhost` (WebRTC exige contexto
  seguro; `localhost` cuenta como seguro).
- **El puerto está ocupado**: `streamlit run app.py --server.port 8503`.
- **Va lento**: baja la resolución a 480p, cierra otras apps y no uses
  `--server.runOnSave`. Con `model_complexity=0` MediaPipe ya usa el modelo
  ligero.
- **El trazo tiembla**: sube el *suavizado* en el panel derecho.
- **Error al instalar MediaPipe**: usa Python 3.11 o 3.12.
