import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import joblib
import numpy as np
import time

base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# 2. Cargar modelo (PKL)
modelo = joblib.load('modelo.pkl')

# Captura de video
cap = cv2.VideoCapture(0)
print("Iniciando traductor de señas estáticas... Presiona ESC para salir.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    
    timestamp_ms = int(time.time() * 1000)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    prediccion = ""

    if result.hand_landmarks:
        hand_landmarks = result.hand_landmarks[0]
        
        fila = []
        for lm in hand_landmarks:
            fila.extend([lm.x, lm.y, lm.z])

        if len(fila) == 63:
            entrada = np.array(fila).reshape(1, -1)
            prediccion = modelo.predict(entrada)[0]

        for lm in hand_landmarks:
            x = int(lm.x * frame.shape[1])
            y = int(lm.y * frame.shape[0])
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

    if prediccion:
        cv2.rectangle(frame, (0, 0), (250, 60), (0, 0, 0), -1)
        cv2.putText(frame, f"LETRA: {str(prediccion).upper()}", (10, 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

    cv2.imshow("Traductor de Señas (Frame a Frame)", frame)
    
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()