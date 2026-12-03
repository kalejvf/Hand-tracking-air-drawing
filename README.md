# 🖐️ Dibujo en el aire con seguimiento de mano

Aplicación que detecta tu mano con la cámara web y te permite **dibujar en
el aire**: el trazo queda flotando sobre el video en tiempo real. Está hecha
con **Python + MediaPipe + Streamlit + streamlit-webrtc**.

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
> `streamlit run app.py --server.port 8502` o cierra la otra ventana.

### Prueba sin Streamlit

Para verificar que la cámara y MediaPipe funcionan en tu equipo:

```bash
python probar_camara.py
```

Usa el mismo procesador que la app, así que si ahí dibuja, en la web también.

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
- **El puerto está ocupado**: `streamlit run app.py --server.port 8502`.
- **Va lento**: baja la resolución a 480p, cierra otras apps y no uses
  `--server.runOnSave`. Con `model_complexity=0` MediaPipe ya usa el modelo
  ligero.
- **El trazo tiembla**: sube el *suavizado* en el panel derecho.
- **Error al instalar MediaPipe**: usa Python 3.11 o 3.12.
