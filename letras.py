import cv2
import mediapipe as mp
import numpy as np
import os
import time

# CONFIGURACIÓN
LETRA = "b"  # Cambia esta letra manualmente cada vez
FRAMES_POR_SECUENCIA = 20
NUM_MUESTRAS = 30
TIEMPO_PREPARACION = 3  # segundos para prepararte antes de grabar

# Inicializar MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2)
mp_draw = mp.solutions.drawing_utils

# Carpeta de salida
ruta_salida = f"datos_secuencias/{LETRA}"
os.makedirs(ruta_salida, exist_ok=True)

cap = cv2.VideoCapture(0)
print(f"Iniciando grabación de la letra: '{LETRA}'")
print("El sistema te dará 3 segundos para prepararte antes de grabar.")

contador = 0

while contador < NUM_MUESTRAS:
    print(f"\nPreparándote para grabar muestra {contador+1}/{NUM_MUESTRAS}...")
    time.sleep(TIEMPO_PREPARACION)

    secuencia = []
    frames_grabados = 0

    while frames_grabados < FRAMES_POR_SECUENCIA:
        ret, frame = cap.read()
        if not ret:
            break

        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(img_rgb)

        frame_landmarks = []

        if result.multi_hand_landmarks:
            manos = result.multi_hand_landmarks
            for i in range(2):
                if i < len(manos):
                    for lm in manos[i].landmark:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])
                else:
                    frame_landmarks.extend([0]*63)
            for handLms in manos:
                mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
        else:
            frame_landmarks = [0] * 126

        secuencia.append(frame_landmarks)
        frames_grabados += 1

        mensaje = f"Grabando muestra {contador+1}/{NUM_MUESTRAS}... Frame {frames_grabados}/{FRAMES_POR_SECUENCIA}"
        cv2.putText(frame, mensaje, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        cv2.imshow("Grabación de letra (2 manos)", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            cap.release()
            cv2.destroyAllWindows()
            exit()

    np.savez(f"{ruta_salida}/{LETRA}_{contador}.npz", datos=np.array(secuencia), etiqueta=LETRA)
    print(f"Muestra {contador+1} guardada.")
    contador += 1

print("\n✅ Grabación completa.")
cap.release()
cv2.destroyAllWindows()
