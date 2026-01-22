import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
import joblib
from collections import deque

# Configuración
FRAMES_POR_SECUENCIA = 20
secuencia = deque(maxlen=FRAMES_POR_SECUENCIA)
texto = ""
palabra_actual = ""

# Cargar modelo y codificador
model = load_model("modelo_lstm.h5")
encoder = joblib.load("etiquetas_encoder_unificado.pkl")
etiquetas_letras = set("abcdefghijklmnopqrstuvwxyz")

# Inicializar MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)
print("Traductor en vivo iniciado. Presiona ESC para salir.")

prediccion_actual = ""

while True:
    ret, frame = cap.read()
    if not ret:
        break

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    frame_landmarks = []

    if result.multi_hand_landmarks:
        mano = result.multi_hand_landmarks[0]  # solo una mano
        for lm in mano.landmark:
            frame_landmarks.extend([lm.x, lm.y, lm.z])
        mp_draw.draw_landmarks(frame, mano, mp_hands.HAND_CONNECTIONS)
    else:
        frame_landmarks = [0] * 63  # sin mano

    # Solo agregar si es del tamaño correcto
    if len(frame_landmarks) == 63:
        secuencia.append(frame_landmarks)

    # Procesar predicción
    if len(secuencia) == FRAMES_POR_SECUENCIA:
        frames_validos = sum(any(x != 0 for x in frame) for frame in secuencia)
        if frames_validos >= FRAMES_POR_SECUENCIA // 2:
            entrada = np.expand_dims(np.array(secuencia), axis=0)  # (1, 20, 63)
            pred = model.predict(entrada)[0]
            clase = np.argmax(pred)
            etiqueta = encoder.inverse_transform([clase])[0]

            if etiqueta != prediccion_actual:
                prediccion_actual = etiqueta
                print(f"🔤 Detectado: {etiqueta}")

                if etiqueta in etiquetas_letras:
                    palabra_actual += etiqueta
                else:
                    texto += " " + etiqueta
                    palabra_actual = ""

    # Mostrar resultado
    cv2.putText(frame, f"Texto: {texto} {palabra_actual}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    cv2.imshow("Traductor en vivo unificado", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cap.release()
cv2.destroyAllWindows()
