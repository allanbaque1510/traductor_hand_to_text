import numpy as np
import os
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.utils import to_categorical
from sklearn.preprocessing import LabelEncoder
import joblib

# Leer los datos de las secuencias
carpeta = "datos_secuencias"
X, y = [], []

for palabra in os.listdir(carpeta):
    ruta_palabra = os.path.join(carpeta, palabra)
    for archivo in os.listdir(ruta_palabra):
        if archivo.endswith(".npz"):
            datos = np.load(os.path.join(ruta_palabra, archivo))
            secuencia = datos["datos"]

            # Validar que tenga la forma correcta (20, 126)
            if secuencia.shape == (20, 126):
                X.append(secuencia)
                y.append(datos["etiqueta"])
            else:
                print(f"Secuencia inválida en: {archivo} - shape: {secuencia.shape}")

X = np.array(X)  # (num_muestras, 20, 126)
y = np.array(y)

# Codificar etiquetas
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)
y_categ = to_categorical(y_encoded)

# Guardar el codificador
joblib.dump(encoder, "etiquetas_encoder.pkl")

# Crear modelo LSTM
model = Sequential()
model.add(LSTM(128, return_sequences=True, activation='relu', input_shape=(X.shape[1], X.shape[2])))
model.add(LSTM(64, return_sequences=False, activation='relu'))
model.add(Dense(64, activation='relu'))
model.add(Dense(y_categ.shape[1], activation='softmax'))

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Entrenar modelo
model.fit(X, y_categ, epochs=30, batch_size=8, validation_split=0.2)

# Guardar modelo
model.save("modelo_lstm.h5")
print("Modelo LSTM guardado como modelo_lstm.h5")
