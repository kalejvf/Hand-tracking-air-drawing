import gradio as gr
import cv2
import numpy as np
from hand_tracker import HandTracker

tracker = HandTracker()

# Creamos un "lienzo" en blanco para guardar el trazo
canvas = np.zeros((480, 640, 3), dtype=np.uint8)
prev_point = None

def procesar_frame(imagen_rgb):
    global canvas, prev_point
    
    if imagen_rgb is None:
        return None
        
    # Gradio envía la imagen en RGB, OpenCV usa BGR
    imagen_bgr = cv2.cvtColor(imagen_rgb, cv2.COLOR_RGB2BGR)
    
    # Ajustar el tamaño del lienzo a la resolución real de tu cámara
    h, w, _ = imagen_bgr.shape
    if canvas.shape[0] != h or canvas.shape[1] != w:
        canvas = np.zeros((h, w, 3), dtype=np.uint8)

    # Procesar la mano con TU clase
    frame_anotado, landmarks_list = tracker.process_frame(imagen_bgr)
    
    # Si hay manos detectadas
    if landmarks_list and len(landmarks_list) > 0:
        try:
            # Tomamos la primera mano
            hand_landmarks = landmarks_list[0]
            
            # Sacamos las coordenadas del punto 8
            x = hand_landmarks[8][0]
            y = hand_landmarks[8][1]
            
            current_point = (int(x), int(y))
            
            # Si ya teníamos un punto anterior, dibujamos la línea
            if prev_point is not None:
                cv2.line(canvas, prev_point, current_point, (0, 255, 0), 5) 
            
            prev_point = current_point
            
        except Exception as e:
            print(f"Error dibujando: {e}")
    else:
        # Si no hay mano, reseteamos
        prev_point = None
    
    # Mezclar el lienzo con la imagen de la cámara (efecto de superposición)
    # El frame original de la cámara + el lienzo verde
    frame_con_dibujo = cv2.addWeighted(frame_anotado, 1, canvas, 1, 0)

    # Regresar a RGB para Gradio
    return cv2.cvtColor(frame_con_dibujo, cv2.COLOR_BGR2RGB)

# --- Interfaz Gradio ---
with gr.Blocks(title="Proyecto Final: Air Drawing") as demo:
    gr.Markdown("# 🖐️ Proyecto Final: Air Drawing")
    gr.Markdown("Usa tu dedo índice para dibujar en el aire.")
    
    with gr.Row():
        with gr.Column():
            webcam_input = gr.Image(sources=["webcam"], streaming=True, label="Cámara")
        with gr.Column():
            image_output = gr.Image(label="Resultado (Hand Tracking)")
            
    # Botón para borrar el lienzo
    btn_clear = gr.Button("Limpiar Dibujo")
    
    def limpiar():
        global canvas, prev_point
        canvas[:] = (0, 0, 0) # Pinta todo de negro
        prev_point = None
        return None
        
    btn_clear.click(fn=limpiar, inputs=None, outputs=image_output)

    # Conectar la cámara a la función
    webcam_input.stream(fn=procesar_frame, inputs=webcam_input, outputs=image_output)

if __name__ == "__main__":
    demo.launch()