import cv2
import mediapipe as mp
import joblib
import numpy as np

# Cargar modelo
modelo = joblib.load('modelo.pkl')

# Inicializar MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Captura de video
cap = cv2.VideoCapture(0)
print("Iniciando traductor... Presiona ESC para salir.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    prediccion = ""

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            # Extraer coordenadas
            fila = []
            for lm in handLms.landmark:
                fila.extend([lm.x, lm.y, lm.z])

            # Predecir solo si hay 63 puntos
            if len(fila) == 63:
                prediccion = modelo.predict([fila])[0]

    # Mostrar predicción en pantalla
    if prediccion:
        cv2.putText(frame, f"Letra: {prediccion.upper()}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

    cv2.imshow("Traductor en vivo", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cap.release()
cv2.destroyAllWindows()
