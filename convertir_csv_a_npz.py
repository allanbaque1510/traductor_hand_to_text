import pandas as pd
import numpy as np
import os

# Leer el CSV
df = pd.read_csv("datos.csv")

# Crear carpeta de salida
carpeta_salida = "datos_secuencias"
os.makedirs(carpeta_salida, exist_ok=True)

# Agrupar por letra
agrupado = df.groupby("label")

frames_por_secuencia = 20

for letra, grupo in agrupado:
    grupo = grupo.drop(columns=["label"]).reset_index(drop=True)

    # Asegurarse de tener al menos una secuencia completa
    num_secuencias = len(grupo) // frames_por_secuencia
    if num_secuencias == 0:
        print(f"No hay suficientes muestras para '{letra}'. Saltando.")
        continue

    ruta_letra = os.path.join(carpeta_salida, letra)
    os.makedirs(ruta_letra, exist_ok=True)

    for i in range(num_secuencias):
        inicio = i * frames_por_secuencia
        fin = inicio + frames_por_secuencia
        secuencia = grupo.iloc[inicio:fin].to_numpy()
        
        # Expandir cada frame de (63,) a (20, 63)
        if secuencia.shape == (frames_por_secuencia, 63):
            np.savez(
                f"{ruta_letra}/{letra}_{i}.npz",
                datos=secuencia,
                etiqueta=letra
            )

    print(f"{num_secuencias} secuencias creadas para la letra '{letra}'")

print("Conversión completa.")
