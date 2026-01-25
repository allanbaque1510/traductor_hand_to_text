from PIL import Image
import customtkinter as ctk
import threading

class TrainingDialog(ctk.CTkToplevel):
    def __init__(self, parent, trainer, controller):
        super().__init__(parent)
        self.controller = controller
        self.trainer = trainer
        self.WIDTH = 700
        self.HEIGHT = 600
        
        # Configuración de ventana
        self.overrideredirect(True)
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.WIDTH // 2)
        y = (self.winfo_screenheight() // 2) - (self.HEIGHT // 2)
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")
        
        self.attributes('-topmost', True)
        self.grab_set()
        self.focus_force()
        
        self.configure(fg_color="#151b26")
        
        # UI
        self.create_ui()
        
        # Iniciar entrenamiento automáticamente
        self.after(500, self.start_training)
    
    def create_ui(self):
        # Barra de título
        title_bar = ctk.CTkFrame(self, height=45, fg_color="#0a0f1a")
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        
        title_bar.bind("<ButtonPress-1>", self._start_move)
        title_bar.bind("<B1-Motion>", self._do_move)
        
        title = ctk.CTkLabel(title_bar, text="🧠 Model Training", 
                            font=("Segoe UI", 14, "bold"))
        title.pack(side="left", padx=20)
        title.bind("<ButtonPress-1>", self._start_move)
        title.bind("<B1-Motion>", self._do_move)
        
        # Cuerpo
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Estado
        image_base = ctk.CTkImage(
            Image.open("icons/upload_data.png"),
            size=(20, 20),
        )
        self.status_label = ctk.CTkLabel(
            body,
            image=image_base,
            text="Preparando entrenamiento...",
            font=("Segoe UI", 16, "bold"),
            text_color="#9ca3af",
            compound="left",
            padx=10
        )
        self.status_label.pack(pady=(10, 20))
        
        # Barra de progreso
        self.progress = ctk.CTkProgressBar(
            body,
            height=12,
            corner_radius=6,
            progress_color="#10b981"
        )
        self.progress.pack(fill="x", pady=(0, 10))
        self.progress.set(0)
        
        # Porcentaje
        self.percent_label = ctk.CTkLabel(
            body,
            text="0%",
            font=("Segoe UI", 16, "bold"),
            text_color="#10b981"
        )
        self.percent_label.pack(pady=10)
        
        # Log
        self.log_text = ctk.CTkTextbox(
            body,
            height=250,
            fg_color="#0a0f1a",
            font=("Consolas", 12)
        )
        self.log_text.pack(fill="both", expand=True, pady=(10, 20))
        
        # Botón cerrar (deshabilitado al inicio)
        self.close_btn = ctk.CTkButton(
            body,
            text="Close",
            state="disabled",
            command=self._close
        )
        self.close_btn.pack()
    
    def update_progress(self, percent, message, img="upload_data"):
        """Actualiza el progreso del entrenamiento"""
        image_base = ctk.CTkImage(
            Image.open("icons/" + img + ".png"),
            size=(20, 20),
        )
        self.progress.set(percent / 100)
        self.percent_label.configure(text=f"{percent}%")
        self.status_label.configure(text=message, image=image_base)
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")
        self.update()
    
    def start_training(self):
        """Inicia el entrenamiento en un hilo separado"""
        def train():
            try:
                # Cargar datos
                self.update_progress(0, "Cargando datos de entrenamiento...", "upload_data")
                success = self.trainer.load_data(callback=self.update_progress)
                
                if not success:
                    self.update_progress(0, "Error: No hay datos para entrenar", "close")
                    self.close_btn.configure(state="normal")
                    return
                
                # Entrenar
                self.update_progress(50, "Iniciando entrenamiento...", "train_load")
                self.trainer.train(
                    epochs=50,
                    batch_size=16,
                    callback=self.update_progress
                )
                
                # Guardar
                self.update_progress(95, "Guardando modelo...", "save")
                self.trainer.save_model(
                    model_path="modelo_lstm_trained.h5",
                    encoder_path="etiquetas_encoder_trained.pkl"
                )
                
                self.update_progress(100, "Entrenamiento completado!", "done")
                
                # Mostrar resumen
                summary = self.trainer.get_summary()
                self.log_text.insert("end", f"\n{summary}\n")
                self.log_text.see("end")
                
                self.close_btn.configure(state="normal")
                
            except Exception as e:
                self.update_progress(0, f"❌ Error: {str(e)}", "close")
                self.close_btn.configure(state="normal")
        
        # Ejecutar en hilo separado
        thread = threading.Thread(target=train, daemon=True)
        thread.start()
    
    def _close(self):
        self.controller.load_neural_core()
        self.grab_release()
        self.destroy()
    
    def _start_move(self, event):
        self._x, self._y = event.x, event.y
    
    def _do_move(self, event):
        x = self.winfo_pointerx() - self._x
        y = self.winfo_pointery() - self._y
        self.geometry(f"+{x}+{y}")