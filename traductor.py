import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from tensorflow.keras.models import load_model
import joblib
from collections import deque
import time

class SignDetector:
    """
    Clase para detectar y reconocer lenguaje de señas usando MediaPipe y LSTM
    """
    def __init__(self, model_path="modelo_lstm_1.h5", 
                 encoder_path="etiquetas_encoder.pkl",
                 hand_model_path="hand_landmarker.task"):
        """
        Inicializa el detector de señas
        
        Args:
            model_path: Ruta al modelo LSTM entrenado
            encoder_path: Ruta al encoder de etiquetas
            hand_model_path: Ruta al modelo de MediaPipe Hand Landmarker
        """
        # Configuración de MediaPipe Tasks
        base_options = python.BaseOptions(model_asset_path=hand_model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        # Cargar modelo y encoder
        self.model = load_model(model_path)
        self.encoder = joblib.load(encoder_path)
        
        # Configuración de secuencias
        self.FRAMES_POR_SECUENCIA = 20
        self.secuencia = deque(maxlen=self.FRAMES_POR_SECUENCIA)
        
        # Estado actual
        self.prediccion_actual = ""
        self.confianza_actual = 0.0
        self.hand_detected = False
        
    def procesar_frame(self, frame):
        """
        Procesa el flujo de video para detectar hasta 2 manos (126 parámetros).
        """
        # 1. Preparación del Buffer de imagen
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        timestamp_ms = int(time.time() * 1000)
        
        # 2. Ejecución del detector
        result = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        # Inicializamos el input neural (debe ser de 126: 2 manos * 21 puntos * 3 coordenadas)
        neural_input = []
        self.hand_detected = False
        
        if result.hand_landmarks:
            self.hand_detected = True
            manos_detectadas = result.hand_landmarks
            
            # Iteramos por los 2 slots de manos requeridos por el modelo
            for i in range(2):
                if i < len(manos_detectadas):
                    # Extraemos coordenadas de la mano presente
                    for lm in manos_detectadas[i]:
                        neural_input.extend([lm.x, lm.y, lm.z])
                else:
                    # Zero-padding: Si falta la segunda mano, rellenamos con 63 ceros
                    neural_input.extend([0] * 63)
            
            # Feedback visual en tu escritorio hacker
            frame = self._dibujar_landmarks(frame, result)
        else:
            # Silencio total: 126 dimensiones en cero
            neural_input = [0] * 126
        
        # 3. Gestión de la secuencia (Memoria del sistema)
        self.secuencia.append(neural_input)
        
        # 4. Disparar inferencia cuando el buffer esté lleno
        if len(self.secuencia) == self.FRAMES_POR_SECUENCIA:
            self._predecir()
        
        return frame, self.prediccion_actual, self.confianza_actual, self.hand_detected
    
    def _predecir(self):
        """
        Realiza la predicción con el modelo LSTM
        """
        # Verificar que tengamos suficientes frames válidos
        frames_validos = sum(1 for f in self.secuencia if any(x != 0 for x in f))
        
        if frames_validos >= self.FRAMES_POR_SECUENCIA // 2:
            entrada = np.expand_dims(np.array(self.secuencia), axis=0)
            pred = self.model.predict(entrada, verbose=0)[0]
            pred_clase = np.argmax(pred)
            self.confianza_actual = float(pred[pred_clase])
            
            if pred_clase < len(self.encoder.classes_):
                self.prediccion_actual = self.encoder.inverse_transform([pred_clase])[0]
            else:
                self.prediccion_actual = ""
        else:
            self.prediccion_actual = ""
            self.confianza_actual = 0.0
    
    def _dibujar_landmarks(self, frame, result):
        """
        Dibuja los landmarks de la mano en el frame
        
        Args:
            frame: Frame BGR de OpenCV
            result: Resultado de MediaPipe Hand Landmarker
            
        Returns:
            frame: Frame con landmarks dibujados
        """
        if result.hand_landmarks:
            h, w, _ = frame.shape

            for mano in result.hand_landmarks:
                # Dibujar puntos
                for lm in mano:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 255), -1)
                
                # Dibujar conexiones (opcional - puedes personalizarlo)
                conexiones = [
                    (0, 1), (1, 2), (2, 3), (3, 4),  # Pulgar
                    (0, 5), (5, 6), (6, 7), (7, 8),  # Índice
                    (0, 9), (9, 10), (10, 11), (11, 12),  # Medio
                    (0, 13), (13, 14), (14, 15), (15, 16),  # Anular
                    (0, 17), (17, 18), (18, 19), (19, 20),  # Meñique
                    (5, 9), (9, 13), (13, 17)  # Palm
                ]
                
                for conexion in conexiones:
                    pt1 = mano[conexion[0]]
                    pt2 = mano[conexion[1]]
                    x1, y1 = int(pt1.x * w), int(pt1.y * h)
                    x2, y2 = int(pt2.x * w), int(pt2.y * h)
                    cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        return frame
    
    def reset_secuencia(self):
        """
        Reinicia la secuencia de frames
        """
        self.secuencia.clear()
        self.prediccion_actual = ""
        self.confianza_actual = 0.0
    
    def get_prediccion(self):
        """
        Obtiene la predicción actual y su confianza
        
        Returns:
            tuple: (prediccion, confianza)
        """
        return self.prediccion_actual, self.confianza_actual
    
    def is_hand_detected(self):
        """
        Verifica si hay una mano detectada en el último frame
        
        Returns:
            bool: True si hay mano detectada
        """
        return self.hand_detected