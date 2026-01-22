import numpy as np
import os
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.utils import to_categorical
from sklearn.preprocessing import LabelEncoder
import joblib

# Leer las secuencias
carpeta = "datos_secuencias"
X, y = [], []

for etiqueta in os.listdir(carpeta):
    ruta_etiqueta = os.path.join(carpeta, etiqueta)
    for archivo in os.listdir(ruta_etiqueta):
        if archivo.endswith(".npz"):
            datos = np.load(os.path.join(ruta_etiqueta, archivo))
            secuencia = datos["datos"]
            # Detectar si es una secuencia válida (20 frames, 63 o 126 valores)
            # # Validar que tenga 20 frames y que cada frame tenga la misma cantidad de coordenadas que las demás
            if secuencia.shape == (20, 63) or secuencia.shape == (20, 126):
                X.append(secuencia)
                y.append(etiqueta)
            else:
                print(f"❌ Secuencia inválida en {archivo} con forma {secuencia.shape}")

# Detectar forma dominante
formas = [seq.shape for seq in X]
forma_deseada = max(set(formas), key=formas.count)  # la forma más común (probablemente 20x63 o 20x126)

# Filtrar solo las secuencias válidas
X_filtrado = []
y_filtrado = []

for i, seq in enumerate(X):
    if seq.shape == forma_deseada:
        X_filtrado.append(seq)
        y_filtrado.append(y[i])
    else:
        print(f"⚠️  Secuencia descartada: {y[i]} con shape {seq.shape}")

# Convertir a arrays
X = np.array(X_filtrado)
y = np.array(y_filtrado)
print(f"✅ Se cargaron {len(X)} secuencias con forma {X.shape[1:]}")


# Codificar etiquetas
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)
y_categ = to_categorical(y_encoded)

# Guardar el codificador
joblib.dump(encoder, "etiquetas_encoder_unificado.pkl")

# Crear modelo LSTM
input_shape = (X.shape[1], X.shape[2])
model = Sequential()
model.add(LSTM(128, return_sequences=True, activation='relu', input_shape=input_shape))
model.add(LSTM(64, activation='relu'))
model.add(Dense(64, activation='relu'))
model.add(Dense(y_categ.shape[1], activation='softmax'))

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Entrenar modelo
model.fit(X, y_categ, epochs=30, batch_size=8, validation_split=0.2)

# Guardar modelo
model.save("modelo_lstm.h5")
print("✅ Modelo guardado como modelo_lstm.h5")
