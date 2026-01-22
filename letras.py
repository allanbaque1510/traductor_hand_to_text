import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import os
import time

LETRA = "b"  # Cambia la letra aquí
FRAMES_POR_SECUENCIA = 20
NUM_MUESTRAS = 30
TIEMPO_PREPARACION = 3 

# --- CONFIGURACIÓN MEDIAPIPE ---
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# Carpeta de salida
ruta_salida = f"datos_secuencias/{LETRA}"
os.makedirs(ruta_salida, exist_ok=True)

cap = cv2.VideoCapture(0)
print(f"Preparado para grabar letra: '{LETRA}'")

for contador in range(NUM_MUESTRAS):
    for i in range(TIEMPO_PREPARACION, 0, -1):
        ret, frame = cap.read()
        cv2.putText(frame, f"PREPARATE: {i}", (150, 250), 
                    cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 10)
        cv2.imshow("Grabacion de Secuencias", frame)
        cv2.waitKey(1000)

    secuencia = []
    print(f"Grabando muestra {contador + 1}...")

    for f_idx in range(FRAMES_POR_SECUENCIA):
        ret, frame = cap.read()
        if not ret: break

        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        timestamp_ms = int(time.time() * 1000)
        result = detector.detect_for_video(mp_image, timestamp_ms)

        frame_landmarks = []

        # Lógica de 126 puntos (2 manos)
        if result.hand_landmarks:
            manos = result.hand_landmarks
            for i in range(2):
                if i < len(manos):
                    for lm in manos[i]:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])
                    # Dibujar puntos en pantalla
                    for lm in manos[i]:
                        px, py = int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])
                        cv2.circle(frame, (px, py), 3, (0, 255, 0), -1)
                else:
                    # Rellenar con ceros si falta la segunda mano
                    frame_landmarks.extend([0]*63)
        else:
            # Rellenar con ceros si no hay ninguna mano
            frame_landmarks = [0] * 126

        secuencia.append(frame_landmarks)

        # UI de grabación
        cv2.rectangle(frame, (0,0), (640, 40), (0,255,0), -1)
        cv2.putText(frame, f"GRABANDO MUESTRA {contador+1} | Frame {f_idx+1}", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,0), 2)
        cv2.imshow("Grabacion de Secuencias", frame)
        cv2.waitKey(1)

    # Guardar datos
    nombre_archivo = f"{ruta_salida}/{LETRA}_{contador}.npz"
    np.savez(nombre_archivo, datos=np.array(secuencia), etiqueta=LETRA)
    print(f"Guardado: {nombre_archivo}")

print("\n✅ Proceso terminado.")
cap.release()
cv2.destroyAllWindows()