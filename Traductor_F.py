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
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# --- CARGAR MODELO Y CODIFICADOR ---
model = load_model("modelo_lstm.h5")
encoder = joblib.load("etiquetas_encoder_unificado.pkl")
etiquetas_letras = set("abcdefghijklmnopqrstuvwxyz")

# --- VARIABLES DE ESTADO ---
FRAMES_POR_SECUENCIA = 20
secuencia = deque(maxlen=FRAMES_POR_SECUENCIA)
texto = ""
palabra_actual = ""
prediccion_actual = ""

cap = cv2.VideoCapture(0)
print("Traductor unificado iniciado. Presiona ESC para salir.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break

    # 1. Preparar imagen para MediaPipe
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    
    # 2. Detección (Requiere timestamp en modo VIDEO)
    timestamp_ms = int(time.time() * 1000)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    frame_landmarks = []

    # 3. Extraer puntos (63 dimensiones)
    if result.hand_landmarks:
        mano = result.hand_landmarks[0]
        for lm in mano:
            frame_landmarks.extend([lm.x, lm.y, lm.z])
        
        # (Opcional) Aquí podrías dibujar los puntos manualmente si lo deseas
    else:
        frame_landmarks = [0] * 63

    secuencia.append(frame_landmarks)

    # 4. Procesar Predicción
    if len(secuencia) == FRAMES_POR_SECUENCIA:
        # Validar que al menos la mitad de los frames tengan una mano detectada
        frames_validos = sum(1 for f in secuencia if any(x != 0 for x in f))
        
        if frames_validos >= FRAMES_POR_SECUENCIA // 2:
            entrada = np.expand_dims(np.array(secuencia), axis=0)
            pred = model.predict(entrada, verbose=0)[0]
            clase = np.argmax(pred)

            # --- VALIDACIÓN DE ETIQUETA ---
            if clase < len(encoder.classes_):
                etiqueta = encoder.inverse_transform([clase])[0]

                # Lógica de construcción de texto
                if etiqueta != prediccion_actual:
                    prediccion_actual = etiqueta
                    print(f"🔤 Detectado: {etiqueta}")

                    if etiqueta.lower() in etiquetas_letras:
                        palabra_actual += etiqueta
                    else:
                        # Si es una palabra completa o espacio, añadir al texto
                        texto += " " + palabra_actual + " " + etiqueta
                        palabra_actual = ""
            else:
                # Si el modelo predice algo fuera de rango, lo ignoramos para evitar crash
                pass
        else:
            prediccion_actual = ""

    # 5. Mostrar resultado en pantalla
    # Dibujamos un fondo oscuro para que el texto se lea mejor
    cv2.rectangle(frame, (0, 0), (640, 60), (0, 0, 0), -1)
    cv2.putText(frame, f"Texto: {texto} {palabra_actual}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    cv2.imshow("Traductor Unificado", frame)

    if cv2.waitKey(1) & 0xFF == 27: # ESC
        break

cap.release()
cv2.destroyAllWindows()