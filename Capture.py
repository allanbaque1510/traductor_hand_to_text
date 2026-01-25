import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import os
import time

class DataCapture:
    """Clase para capturar datos de entrenamiento de señas"""
    
    def __init__(self, hand_model_path='hand_landmarker.task'):
        # Configuración MediaPipe
        base_options = python.BaseOptions(model_asset_path=hand_model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,  # Para soportar palabras con ambas manos
            min_hand_detection_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        # Configuración de captura
        self.FRAMES_POR_SECUENCIA = 20
        self.NUM_MUESTRAS = 30
        self.TIEMPO_PREPARACION = 3
        
        # Estado actual
        self.is_capturing = False
        self.current_sample = 0
        self.current_frame = 0
        self.current_sequence = []
        self.countdown = 0
        self.mode = "Letter"  # "Letter" o "Word"
        self.target = ""
        
    def start_capture(self, target, mode="Letter", num_samples=30):
        """
        Inicia el proceso de captura
        
        Args:
            target: Letra o palabra a capturar
            mode: "Letter" o "Word"
            num_samples: Número de muestras a capturar
        """
        self.target = target
        self.mode = mode
        self.NUM_MUESTRAS = num_samples
        self.current_sample = 0
        self.current_frame = 0
        self.countdown = self.TIEMPO_PREPARACION
        self.is_capturing = True
        
        # Crear carpeta de salida
        ruta_salida = f"datos_secuencias/{self.target}"
        os.makedirs(ruta_salida, exist_ok=True)
        
        return True
    
    def process_frame(self, frame):
        """
        Procesa un frame durante la captura
        
        Args:
            frame: Frame de OpenCV (BGR)
            
        Returns:
            tuple: (frame_procesado, estado, info)
        """
        if not self.is_capturing:
            return frame, "idle", {}
        
        # Si estamos en countdown
        if self.countdown > 0:
            return self._draw_countdown(frame)
        
        # Si ya terminamos todas las muestras
        if self.current_sample >= self.NUM_MUESTRAS:
            self.is_capturing = False
            return frame, "completed", {
                'total_samples': self.NUM_MUESTRAS,
                'target': self.target
            }
        
        # Procesar el frame actual
        return self._capture_frame(frame)
    
    def _draw_countdown(self, frame):
        """Dibuja el countdown antes de iniciar captura"""
        text_prep = f"PREPARATE PARA: {self.target.upper()}"
        text_count = f"Iniciando en: {self.countdown}"
        
        cv2.putText(frame, text_prep, (50, 200), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.putText(frame, text_count, (180, 320), 
                    cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 10)
        
        self.countdown -= 1
        
        if self.countdown < 0:
            self.countdown = 0
            self.current_frame = 0
            self.current_sequence = []
        
        return frame, "countdown", {'countdown': self.countdown + 1}
    
    def _capture_frame(self, frame):
        """Captura un frame de la secuencia"""
        # Convertir a RGB para MediaPipe
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detectar manos
        timestamp_ms = int(time.time() * 1000)
        result = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        frame_landmarks = []
        
        # Extraer landmarks (126 puntos: 2 manos x 21 puntos x 3 coordenadas)
        if result.hand_landmarks:
            manos = result.hand_landmarks
            for i in range(2):
                if i < len(manos):
                    for lm in manos[i]:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])
                        # Dibujar puntos en el frame
                        px = int(lm.x * frame.shape[1])
                        py = int(lm.y * frame.shape[0])
                        cv2.circle(frame, (px, py), 3, (0, 255, 0), -1)
                else:
                    # Segunda mano no detectada, rellenar con ceros
                    frame_landmarks.extend([0] * 63)
        else:
            # No se detectaron manos, rellenar todo con ceros
            frame_landmarks = [0] * 126
        
        self.current_sequence.append(frame_landmarks)
        
        # Dibujar UI de captura
        cv2.rectangle(frame, (0, 0), (frame.shape[1], 50), (255, 0, 0), -1)
        text = f"GRABANDO '{self.target.upper()}' | Muestra {self.current_sample + 1}/{self.NUM_MUESTRAS} | Frame {self.current_frame + 1}/{self.FRAMES_POR_SECUENCIA}"
        cv2.putText(frame, text, (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        self.current_frame += 1
        
        # Si completamos la secuencia de frames
        if self.current_frame >= self.FRAMES_POR_SECUENCIA:
            self._save_sequence()
            self.current_sample += 1
            self.current_frame = 0
            self.current_sequence = []
            
            # Si no hemos terminado todas las muestras, reiniciar countdown
            if self.current_sample < self.NUM_MUESTRAS:
                self.countdown = self.TIEMPO_PREPARACION
        
        info = {
            'sample': self.current_sample + 1,
            'total_samples': self.NUM_MUESTRAS,
            'frame': self.current_frame,
            'total_frames': self.FRAMES_POR_SECUENCIA,
            'target': self.target,
            'hands_detected': len(result.hand_landmarks) if result.hand_landmarks else 0
        }
        
        return frame, "capturing", info
    
    def _save_sequence(self):
        """Guarda la secuencia actual en disco"""
        ruta_salida = f"datos_secuencias/{self.target}"
        nombre_archivo = f"{ruta_salida}/{self.target}_{self.current_sample}.npz"
        
        np.savez(
            nombre_archivo, 
            datos=np.array(self.current_sequence), 
            etiqueta=self.target
        )
        
        print(f"✓ Muestra {self.current_sample + 1} guardada: {nombre_archivo}")
    
    def stop_capture(self):
        """Detiene la captura"""
        self.is_capturing = False
        self.current_sample = 0
        self.current_frame = 0
        self.current_sequence = []
        self.countdown = 0
    
    def get_progress(self):
        """Retorna el progreso actual de la captura"""
        if not self.is_capturing:
            return 0.0
        
        total_frames = self.NUM_MUESTRAS * self.FRAMES_POR_SECUENCIA
        completed_frames = (self.current_sample * self.FRAMES_POR_SECUENCIA) + self.current_frame
        
        return completed_frames / total_frames if total_frames > 0 else 0.0