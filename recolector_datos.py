import cv2
import mediapipe as mp
import csv
import os
import time

# Inicializar MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Crear archivo CSV si no existe
archivo = 'datos.csv'
if not os.path.isfile(archivo):
    with open(archivo, mode='w', newline='') as f:
        csv_writer = csv.writer(f)
        header = [f"{coord}{i}" for i in range(21) for coord in ['x', 'y', 'z']] + ['label']
        csv_writer.writerow(header)

# Captura de video
cap = cv2.VideoCapture(0)
print("Presiona A, B, C, D o E para guardar la seña correspondiente.")
print("Presiona ESC para salir.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            # Extraer landmarks
            fila = []
            for lm in handLms.landmark:
                fila.extend([lm.x, lm.y, lm.z])

            # Esperar entrada de tecla
            key = cv2.waitKey(10)
            if 97 <= key <= 122:  # letras a-z (minúsculas)
                label = chr(key)
                fila.append(label)
                with open(archivo, mode='a', newline='') as f:
                    csv_writer = csv.writer(f)
                    csv_writer.writerow(fila)
                print(f"Seña '{label.upper()}' guardada.")

    cv2.imshow("Recolector de señas", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cap.release()
cv2.destroyAllWindows()
