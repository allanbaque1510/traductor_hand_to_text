import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import csv
import os
import time

# --- CONFIGURACIÓN DE MEDIAPIPE TASKS ---
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# --- CONFIGURACIÓN DEL CSV ---
archivo = 'datos.csv'
if not os.path.isfile(archivo):
    with open(archivo, mode='w', newline='') as f:
        csv_writer = csv.writer(f)
        # Cabecera: x0, y0, z0, ..., x20, y20, z20, label
        header = [f"{coord}{i}" for i in range(21) for coord in ['x', 'y', 'z']] + ['label']
        csv_writer.writerow(header)

# Captura de video
cap = cv2.VideoCapture(0)
print("--- MODO RECOLECTOR ---")
print("1. Coloca tu mano frente a la cámara.")
print("2. Presiona una tecla (A-Z) para guardar esa seña.")
print("3. Presiona ESC para salir.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break

    # Preparar imagen
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    
    # Detección
    timestamp_ms = int(time.time() * 1000)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    fila_puntos = []

    if result.hand_landmarks:
        mano = result.hand_landmarks[0]
        
        # Dibujar y extraer puntos
        for lm in mano:
            # Dibujar puntos en pantalla para saber que está detectando
            px, py = int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])
            cv2.circle(frame, (px, py), 4, (255, 0, 255), -1)
            
            # Guardar en la lista temporal
            fila_puntos.extend([lm.x, lm.y, lm.z])

    # Mostrar instrucciones en el frame
    cv2.putText(frame, "Presiona A-Z para capturar", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Recolector de Datos", frame)

    # Lógica de teclado
    key = cv2.waitKey(1)
    if key == 27: # ESC
        break
    elif 97 <= key <= 122: # Si presionas cualquier letra a-z
        if len(fila_puntos) == 63:
            letra = chr(key).upper()
            datos_completos = fila_puntos + [letra]
            
            with open(archivo, mode='a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(datos_completos)
            
            print(f"✅ Seña '{letra}' guardada en {archivo}")
        else:
            print("⚠️ No se guardó: No se detecta la mano claramente.")

cap.release()
cv2.destroyAllWindows()