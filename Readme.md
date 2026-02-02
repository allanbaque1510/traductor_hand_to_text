# 🦾 Live Translate - AI Training System (HuevOS)

Sistema de traducción de lenguaje de señas en tiempo real basado en redes neuronales **LSTM** y detección de puntos clave (Landmarks).

---

## 🛠 Configuración del Entorno
Se recomienda el uso de **Python 3.10.7** para garantizar la estabilidad de las librerías de Visión Artificial.

### 1. Preparar el entorno virtual
```bash
# Crear entorno virtual
py -3.10 -m venv venv

# Activar entorno
# WINDOWS:
.\venv\Scripts\activate
# LINUX/MAC:
source ./venv/Scripts/activate
```
### 2. Instalar dependencias
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Ejecutar proyecto
```bash
python main.py
```


# FLUJO DE ENTRENAMIENTO : 
## FASE 1: RECOLECCIÓN DE DATOS ✅
* Paso 1.1: Decide qué entrenar
    - Letras individuales o Palabras

## FASE 2: ENTRENAMIENTO ✅
* Paso 2.1: Entrenar el modelo
    - python entrenar_modelo.py
    - Resultado esperado:
        1. modelo_lstm.h5 (modelo entrenado)
        2. etiquetas_encoder_unificado.pkl (codificador de etiquetas)

