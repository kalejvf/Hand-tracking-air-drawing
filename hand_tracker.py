import cv2
import mediapipe as mp

class HandTracker:
    def __init__(self, max_hands=2, detection_conf=0.7, tracking_conf=0.6):
        # Inicializamos el módulo de manos de MediaPipe
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf
        )

    def process_frame(self, frame):
        """
        Recibe un frame BGR de OpenCV.
        Devuelve el frame anotado y una lista con las coordenadas de los landmarks.
        """
        # MediaPipe necesita imágenes en formato RGB, OpenCV usa BGR
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Procesar la imagen para encontrar manos
        results = self.hands.process(rgb_frame)
        
        landmarks_list = []

        # Si se detectan manos, extraemos los puntos y dibujamos
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Dibujar los puntos y conexiones en el frame original
                self.mp_draw.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # Extraer los 21 puntos (x, y, z) de esta mano
                hand_points = []
                for lm in hand_landmarks.landmark:
                    # Guardamos las coordenadas normalizadas (de 0 a 1)
                    hand_points.append((lm.x, lm.y, lm.z))
                
                landmarks_list.append(hand_points)

        return frame, landmarks_list