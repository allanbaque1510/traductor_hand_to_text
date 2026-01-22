import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from tensorflow.keras.models import load_model
import joblib
from collections import deque
import time

# --- CONFIGURACIÓN DE MEDIAPIPE TASKS ---
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO, # Optimizado para webcam
    num_hands=1,
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# --- CARGAR MODELO Y ENCODER ---
model = load_model("modelo_lstm_1.h5")
encoder = joblib.load("etiquetas_encoder.pkl")

FRAMES_POR_SECUENCIA = 20
secuencia = deque(maxlen=FRAMES_POR_SECUENCIA)
cap = cv2.VideoCapture(0)
prediccion_actual = ""

print("Traductor iniciado. Presiona ESC para salir.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    
    timestamp_ms = int(time.time() * 1000)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    frame_landmarks = []

    # 3. Procesar resultados (Ahora ajustado a 63 dimensiones para tu modelo)
    if result.hand_landmarks:
        # Tomamos solo la primera mano detectada
        mano_principal = result.hand_landmarks[0]
        for lm in mano_principal:
            frame_landmarks.extend([lm.x, lm.y, lm.z])
    else:
        # Si no hay mano, enviamos 63 ceros (21 puntos * 3 coordenadas)
        frame_landmarks = [0] * 63

    secuencia.append(frame_landmarks)

    # 4. Predicción con LSTM
    if len(secuencia) == FRAMES_POR_SECUENCIA:
        frames_validos = sum(1 for f in secuencia if any(x != 0 for x in f))
        
        if frames_validos >= FRAMES_POR_SECUENCIA // 2:
            entrada = np.expand_dims(np.array(secuencia), axis=0)
            pred = model.predict(entrada, verbose=0)[0]
            pred_clase = np.argmax(pred)
            
            if pred_clase < len(encoder.classes_):
                prediccion_actual = encoder.inverse_transform([pred_clase])[0]
            else:
                prediccion_actual = f"ID {pred_clase} (Sin etiqueta)"
                print(f"Advertencia: El modelo predijo el índice {pred_clase}, pero el encoder solo llega hasta {len(encoder.classes_)-1}")
        else:
            prediccion_actual = ""

    # 5. Visualización
    if prediccion_actual:
        cv2.putText(frame, f"Palabra: {prediccion_actual}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 3)

    cv2.imshow("Traductor con Tasks API", frame)
    if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()