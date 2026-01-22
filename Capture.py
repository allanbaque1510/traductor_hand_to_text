import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import os
import time

# --- CONFIGURACIÓN ---
PALABRA = "buenosnoches"
FRAMES_POR_SECUENCIA = 20
NUM_MUESTRAS = 30
TIEMPO_PREPARACION = 3 

# --- CONFIGURACIÓN MEDIAPIPE ---
# Asegúrate de tener el archivo 'hand_landmarker.task' en tu carpeta
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,  # Necesario para palabras que usan ambas manos
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# Crear carpeta si no existe
ruta_salida = f"datos_secuencias/{PALABRA}"
os.makedirs(ruta_salida, exist_ok=True)

cap = cv2.VideoCapture(0)
print(f"Iniciando grabación de la palabra: '{PALABRA}'")

for contador in range(NUM_MUESTRAS):
    # --- CUENTA REGRESIVA VISUAL ---
    for i in range(TIEMPO_PREPARACION, 0, -1):
        ret, frame = cap.read()
        if not ret: break
        cv2.putText(frame, f"PREPARATE PARA: {PALABRA}", (50, 200), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.putText(frame, f"Iniciando en: {i}", (180, 320), 
                    cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 10)
        cv2.imshow("Grabador de Palabras", frame)
        cv2.waitKey(1000)

    secuencia = []
    print(f"Grabando muestra {contador + 1}...")

    # --- CAPTURA DE LA SECUENCIA (20 frames) ---
    for f_idx in range(FRAMES_POR_SECUENCIA):
        ret, frame = cap.read()
        if not ret: break

        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detección con timestamp
        timestamp_ms = int(time.time() * 1000)
        result = detector.detect_for_video(mp_image, timestamp_ms)

        frame_landmarks = []

        # Lógica de 126 puntos (2 manos x 21 puntos x 3 ejes)
        if result.hand_landmarks:
            manos = result.hand_landmarks
            for i in range(2):
                if i < len(manos):
                    for lm in manos[i]:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])
                        # Dibujar puntos en pantalla
                        px, py = int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])
                        cv2.circle(frame, (px, py), 3, (0, 255, 0), -1)
                else:
                    # Si solo detecta una mano, la otra se llena con ceros
                    frame_landmarks.extend([0]*63)
        else:
            # Si no detecta nada, toda la fila es cero
            frame_landmarks = [0] * 126

        secuencia.append(frame_landmarks)

        # UI de grabación en el frame
        cv2.rectangle(frame, (0,0), (640, 40), (255, 0, 0), -1)
        cv2.putText(frame, f"GRABANDO '{PALABRA.upper()}' | Muestra {contador+1}/30", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.imshow("Grabador de Palabras", frame)
        cv2.waitKey(1)

    # Guardar como archivo de numpy
    nombre_archivo = f"{ruta_salida}/{PALABRA}_{contador}.npz"
    np.savez(nombre_archivo, datos=np.array(secuencia), etiqueta=PALABRA)
    print(f"Muestra {contador+1} guardada exitosamente.")

print(f"\n✅ Grabación de '{PALABRA}' completa.")
cap.release()
cv2.destroyAllWindows()