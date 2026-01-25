import numpy as np
import os
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import json
from datetime import datetime

class ModelTrainer:
    """Clase para entrenar modelos LSTM de reconocimiento de señas"""
    
    def __init__(self, data_folder="datos_secuencias"):
        self.data_folder = data_folder
        self.X = []
        self.y = []
        self.encoder = None
        self.model = None
        self.training_history = None
        self.stats = {
            "total_sequences": 0,
            "classes": [],
            "samples_per_class": {},
            "input_shape": None,
            "training_time": 0,
            "final_accuracy": 0,
            "final_val_accuracy": 0
        }
    
    def load_data(self, callback=None):
        """
        Carga las secuencias desde la carpeta de datos
        
        Args:
            callback: Función opcional para reportar progreso (porcentaje, mensaje)
        
        Returns:
            bool: True si se cargaron datos correctamente
        """
        self.X = []
        self.y = []
        
        if not os.path.exists(self.data_folder):
            if callback:
                callback(0, f"❌ No existe la carpeta {self.data_folder}")
            return False
        
        etiquetas = os.listdir(self.data_folder)
        total_etiquetas = len(etiquetas)
        
        if total_etiquetas == 0:
            if callback:
                callback(0, "❌ No hay datos de entrenamiento")
            return False
        
        for idx, etiqueta in enumerate(etiquetas):
            ruta_etiqueta = os.path.join(self.data_folder, etiqueta)
            
            if not os.path.isdir(ruta_etiqueta):
                continue
            
            archivos = [f for f in os.listdir(ruta_etiqueta) if f.endswith(".npz")]
            
            for archivo in archivos:
                try:
                    datos = np.load(os.path.join(ruta_etiqueta, archivo))
                    secuencia = datos["datos"]
                    
                    # Validar forma (20 frames x [63 o 126] landmarks)
                    if secuencia.shape[0] == 20 and secuencia.shape[1] in [63, 126]:
                        self.X.append(secuencia)
                        self.y.append(etiqueta)
                    else:
                        print(f"⚠️  Forma inválida en {archivo}: {secuencia.shape}")
                except Exception as e:
                    print(f"❌ Error cargando {archivo}: {e}")
            
            # Reportar progreso
            if callback:
                progress = int(((idx + 1) / total_etiquetas) * 50)  # 50% para carga
                callback(progress, f"Cargando datos: {etiqueta} ({len(archivos)} muestras)")
        
        if len(self.X) == 0:
            if callback:
                callback(0, "❌ No se cargaron secuencias válidas")
            return False
        
        # Detectar y estandarizar forma
        formas = [seq.shape for seq in self.X]
        forma_deseada = max(set(formas), key=formas.count)
        
        X_filtrado = []
        y_filtrado = []
        
        for i, seq in enumerate(self.X):
            if seq.shape == forma_deseada:
                X_filtrado.append(seq)
                y_filtrado.append(self.y[i])
        
        self.X = np.array(X_filtrado)
        self.y = np.array(y_filtrado)
        
        # Actualizar estadísticas
        unique, counts = np.unique(self.y, return_counts=True)
        self.stats["total_sequences"] = len(self.X)
        self.stats["classes"] = unique.tolist()
        self.stats["samples_per_class"] = dict(zip(unique, counts.tolist()))
        self.stats["input_shape"] = self.X.shape[1:]
        
        if callback:
            callback(50, f"✅ Cargadas {len(self.X)} secuencias de {len(unique)} clases")
        
        return True
    
    def prepare_data(self):
        """Prepara los datos para entrenamiento"""
        # Codificar etiquetas
        self.encoder = LabelEncoder()
        y_encoded = self.encoder.fit_transform(self.y)
        y_categ = to_categorical(y_encoded)
        
        return self.X, y_categ
    
    def build_model(self, input_shape, num_classes):
        """
        Construye el modelo LSTM mejorado
        
        Args:
            input_shape: (timesteps, features)
            num_classes: Número de clases a predecir
        """
        model = Sequential([
            # Primera capa LSTM con Dropout
            LSTM(128, return_sequences=True, activation='relu', input_shape=input_shape),
            Dropout(0.3),
            BatchNormalization(),
            
            # Segunda capa LSTM
            LSTM(64, return_sequences=False, activation='relu'),
            Dropout(0.3),
            BatchNormalization(),
            
            # Capas densas
            Dense(64, activation='relu'),
            Dropout(0.2),
            Dense(32, activation='relu'),
            
            # Capa de salida
            Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def train(self, epochs=50, batch_size=16, validation_split=0.2, callback=None):
        """
        Entrena el modelo
        
        Args:
            epochs: Número de épocas
            batch_size: Tamaño del batch
            validation_split: Porcentaje para validación
            callback: Función para reportar progreso (epoch, logs)
        
        Returns:
            dict: Historia del entrenamiento
        """
        if len(self.X) == 0:
            return None
        
        X, y_categ = self.prepare_data()
        
        # Construir modelo
        input_shape = (X.shape[1], X.shape[2])
        num_classes = y_categ.shape[1]
        self.build_model(input_shape, num_classes)
        
        # Callbacks de Keras
        early_stopping = EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001,
            verbose=1
        )
        
        # Callback personalizado para reportar progreso
        class ProgressCallback:
            def __init__(self, callback_func):
                self.callback = callback_func
                self.total_epochs = epochs
            
            def on_epoch_end(self, epoch, logs=None):
                if self.callback:
                    progress = 50 + int(((epoch + 1) / self.total_epochs) * 50)
                    acc = logs.get('accuracy', 0) * 100
                    val_acc = logs.get('val_accuracy', 0) * 100
                    loss = logs.get('loss', 0)
                    
                    message = f"Época {epoch + 1}/{self.total_epochs} - Acc: {acc:.1f}% - Val: {val_acc:.1f}% - Loss: {loss:.4f}"
                    self.callback(progress, message)
        
        progress_cb = ProgressCallback(callback)
        
        # Entrenar
        start_time = datetime.now()
        
        history = self.model.fit(
            X, y_categ,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=[early_stopping, reduce_lr],
            verbose=0
        )
        
        # Simular callbacks de época
        for epoch in range(len(history.history['loss'])):
            logs = {
                'accuracy': history.history['accuracy'][epoch],
                'val_accuracy': history.history['val_accuracy'][epoch],
                'loss': history.history['loss'][epoch]
            }
            progress_cb.on_epoch_end(epoch, logs)
        
        end_time = datetime.now()
        training_time = (end_time - start_time).total_seconds()
        
        # Actualizar estadísticas
        self.stats["training_time"] = training_time
        self.stats["final_accuracy"] = float(history.history['accuracy'][-1] * 100)
        self.stats["final_val_accuracy"] = float(history.history['val_accuracy'][-1] * 100)
        self.stats["total_epochs"] = len(history.history['loss'])
        
        self.training_history = history.history
        
        return history.history
    
    def save_model(self, model_path="modelo_lstm_trained.h5", encoder_path="etiquetas_encoder_trained.pkl"):
        """Guarda el modelo y el encoder"""
        if self.model is None:
            return False
        
        # Guardar modelo
        self.model.save(model_path)
        
        # Guardar encoder
        joblib.dump(self.encoder, encoder_path)
        
        # Guardar estadísticas
        stats_path = model_path.replace('.h5', '_stats.json')
        with open(stats_path, 'w') as f:
            json.dump(self.stats, f, indent=4)
        
        return True
    
    def get_summary(self):
        """Retorna un resumen del entrenamiento"""
        if self.stats["total_sequences"] == 0:
            return "No hay datos cargados"
        
        summary = f"""
╔══════════════════════════════════════════╗
║     RESUMEN DEL ENTRENAMIENTO          ║
╚══════════════════════════════════════════╝

📊 DATOS:
  • Total de secuencias: {self.stats['total_sequences']}
  • Clases: {len(self.stats['classes'])}
  • Forma de entrada: {self.stats['input_shape']}

📈 DISTRIBUCIÓN:
"""
        for clase, count in self.stats['samples_per_class'].items():
            summary += f"  • {clase}: {count} muestras\n"
        
        if self.stats.get('final_accuracy'):
            summary += f"""
🎯 RESULTADOS:
  • Precisión entrenamiento: {self.stats['final_accuracy']:.2f}%
  • Precisión validación: {self.stats['final_val_accuracy']:.2f}%
  • Épocas completadas: {self.stats.get('total_epochs', 0)}
  • Tiempo de entrenamiento: {self.stats['training_time']:.1f}s
"""
        
        return summary