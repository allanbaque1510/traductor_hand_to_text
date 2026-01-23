se uso python 3.10.7

py -3.10 -m venv venv
* WINDOWS: .\venv\Scripts\activate
* LINUX: source C:/ProyectoPython/venv/Scripts/activate
pip install --upgrade pip
pip install -r requirements.txt



OBSERVACION:
 - UNA SOLA MANO:
    * traductor.py -> funciona a una mano
    * modelo_lstm.py -> esto genera el archivo de conocimiento de las señas, pero esto es solo para una sola mano

- Diccionario archivos:
 * modelo_lstm.h5: El archivo con el conocimiento de las señas.
 * etiquetas_encoder_unificado.pkl: El diccionario que traduce los números de la IA a palabras humanas.

Orden de entreno:
1. recolector_datos.py -> este es para tomar los frames de las letras, solo permite guardar una sola señal, por eso es por letras
2. letras.py -> graba la señal de la letra en movimiento, aqui se pueden usar dos manos o mas

Orden de entreno 2:
1. Capture.py -> para capturar palabras con ambas manos
2. (opcional) convertir_csv_a_npz.py -> este en el caso de que haya informacion previa en datos.csv para agregarla en el colector
3. entrenar_modelo.py -> esto recolecta la data que esta en la carpeta datos_secuencias y guarda el "etiquetas_encoder_unificado.pkl"


Observaciones de la IA : 

* recolector_datos.py ❌ (NO usar - está desactualizado)

    Qué hace: Captura frames individuales y los guarda en CSV
    Problema: Genera datos en formato CSV con 63 dimensiones (1 mano)
    Por qué no usarlo: No genera secuencias de 20 frames, solo frames sueltos

* letras.py ✅ (Usar para LETRAS individuales)
    Qué hace: Graba 30 muestras de 20 frames para UNA letra
    Formato: 126 dimensiones (2 manos) → Archivos .npz
    Usar cuando: Quieras entrenar letras del abecedario (A-Z)

* Capture.py ✅ (Usar para PALABRAS completas)
    Qué hace: Graba 30 muestras de 20 frames para UNA palabra
    Formato: 126 dimensiones (2 manos) → Archivos .npz
    Usar cuando: Quieras entrenar palabras como "hola", "buenosnoches", etc.

* convertir_csv_a_npz.py ⚠️ (Solo si usaste el recolector viejo)
    Qué hace: Convierte datos del CSV antiguo a formato .npz
    Usar solo si: Ya tienes un datos.csv viejo que quieres aprovechar

* modelo_lstm.py ❌ (NO usar - solo acepta 126 dimensiones)
    Problema: Solo entrena con datos de 126 dimensiones (2 manos)
    Limitación: No es flexible

* entrenar_modelo.py ✅ USAR ESTE
    - Ventaja: Acepta TANTO 63 como 126 dimensiones
    - Qué hace:
        Lee todas las secuencias de datos_secuencias/
        Detecta automáticamente si son 63 o 126 dimensiones
        Filtra secuencias inválidas
        Entrena el modelo LSTM
        Guarda modelo_lstm.h5 y etiquetas_encoder_unificado.pkl




# FLUJO DE ENTRENAMIENTO : 
## FASE 1: RECOLECCIÓN DE DATOS ✅
* Paso 1.1: Decide qué entrenar
    - Opción A: Letras individuales → Usa letras.py
    - Opción B: Palabras completas → Usa Capture.py 

## FASE 2: ENTRENAMIENTO ✅
* Paso 2.1: Entrenar el modelo
    - bashpython entrenar_modelo.py
    - Resultado esperado:
        1. modelo_lstm.h5 (modelo entrenado)
        2. etiquetas_encoder_unificado.pkl (codificador de etiquetas)

## FASE 3: PREDICCIÓN (TKINTER) ⚠️ Necesita ajustes
* Paso 3.1: Modificar traductor.py para que acepte 63 o 126 dimensiones
    - Problema actual:
        - <!-- python# En traductor.py, línea ~70 -->
        - frame_landmarks = [0] * 63  # Solo acepta 1 mano
    
    - Solución: Necesitas modificar la clase SignDetector para que:
        - Detecte automáticamente si el modelo fue entrenado con 63 o 126 dimensiones
        - Ajuste el número de puntos según corresponda

* Paso 3.2: Usar la clase en tu main.py