import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
import joblib
from collections import deque

# Cargar modelo y codificador
model = load_model("modelo_lstm_1.h5")
encoder = joblib.load("etiquetas_encoder.pkl")

# Configuración
FRAMES_POR_SECUENCIA = 20
secuencia = deque(maxlen=FRAMES_POR_SECUENCIA)

# Inicializar MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2)
mp_draw = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)
print("Traductor iniciado. Presiona ESC para salir.")

prediccion_actual = ""

while True:
    ret, frame = cap.read()
    if not ret:
        break

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    frame_landmarks = []

    manos_detectadas = result.multi_hand_landmarks is not None

    if manos_detectadas:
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

    # Solo predecir si al menos 50% de los frames tienen mano (no todos ceros)
    if len(secuencia) == FRAMES_POR_SECUENCIA:
        frames_validos = sum(any(x != 0 for x in frame) for frame in secuencia)
        if frames_validos >= FRAMES_POR_SECUENCIA // 2:
            entrada = np.expand_dims(np.array(secuencia), axis=0)  # (1, 20, 126)
            pred = model.predict(entrada)[0]
            pred_clase = np.argmax(pred)
            palabra = encoder.inverse_transform([pred_clase])[0]
            prediccion_actual = palabra
        else:
            prediccion_actual = ""

    # Mostrar predicción
    if prediccion_actual:
        cv2.putText(frame, f"Palabra: {prediccion_actual}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 3)

    cv2.imshow("Traductor", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
