import customtkinter as ctk
from PIL import Image
import cv2
from datetime import datetime
from components.modal_dialog import  show_error, show_info, show_warning


class TrainAIFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Variables de estado
        self.training_mode = "Letter"  # "Letter" o "Word"
        self.target_text = ""
        self.is_recording = False
        self.recorded_samples = 0
        self.current_sessions = []
        
        # Grid configuration
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        
        # Contenedor principal izquierdo
        self.create_main_panel()
        
        # Panel derecho (estadísticas y sesiones)
        self.create_right_panel()
        
    def create_main_panel(self):
        """Panel principal con controles de entrenamiento y cámara"""
        main_panel = ctk.CTkFrame(self, fg_color="transparent")
        main_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        main_panel.grid_rowconfigure(1, weight=1)
        main_panel.grid_columnconfigure(0, weight=1)
        
        # Panel superior - Controles
        self.create_controls_panel(main_panel)
        
        # Panel central - Cámara
        self.create_camera_panel(main_panel)
        
        # Panel inferior - Botón de entrenamiento
        self.create_training_button(main_panel)
        
    def create_controls_panel(self, parent):
        """Controles superiores: modo de entrenamiento y texto objetivo"""
        controls = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=12, height=120)
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        controls.grid_propagate(False)
        controls.grid_columnconfigure((0, 1), weight=1)
        
        # TRAINING TYPE
        type_label = ctk.CTkLabel(
            controls,
            text="TIPO DE ENTRENAMIENTO",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        )
        type_label.grid(row=0, column=0, sticky="w", padx=20, pady=(15, 5))
        
        # Botones Letter/Word
        type_buttons = ctk.CTkFrame(controls, fg_color="transparent")
        type_buttons.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        type_buttons.grid_columnconfigure((0, 1), weight=1)
        
        self.letter_btn = ctk.CTkButton(
            type_buttons,
            text="Letra",
            fg_color="#10b981",
            hover_color="#059669",
            text_color="white",
            font=("Segoe UI", 13, "bold"),
            height=40,
            corner_radius=8,
            command=lambda: self.set_training_mode("Letter")
        )
        self.letter_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        self.word_btn = ctk.CTkButton(
            type_buttons,
            text="Palabra",
            fg_color="#374151",
            hover_color="#4b5563",
            text_color="#9ca3af",
            font=("Segoe UI", 13, "bold"),
            height=40,
            corner_radius=8,
            command=lambda: self.set_training_mode("Word")
        )
        self.word_btn.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        
        # TARGET TEXT INPUT
        input_label = ctk.CTkLabel(
            controls,
            text="TEXTO OBJETIVO",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        )
        input_label.grid(row=0, column=1, sticky="w", padx=20, pady=(15, 5))
        
        self.text_input = ctk.CTkEntry(
            controls,
            placeholder_text="Ingrese una sola letra (a-z)...",
            fg_color="#1a2332",
            border_color="#2d3748",
            text_color="white",
            font=("Segoe UI", 14),
            height=40,
            corner_radius=8
        )
        self.text_input.grid(row=1, column=1, sticky="ew", padx=20, pady=(0, 15))
        
    def create_camera_panel(self, parent):
        """Panel de la cámara con indicadores"""
        camera_container = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=12)
        camera_container.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        camera_container.grid_rowconfigure(0, weight=1)
        camera_container.grid_columnconfigure(0, weight=1)
        
        # Indicador CAMARA ACTIVA
        self.camera_indicator = ctk.CTkLabel(
            camera_container,
            text="● CAMARA INACTIVA",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280",
            fg_color="transparent"
        )
        self.camera_indicator.place(relx=0.02, rely=0.02)
        
        # Video Label
        self.video_label = ctk.CTkLabel(
            camera_container,
            text="Camara Inactiva\nClick en 'Camara Inactiva' para comenzar",
            font=("Segoe UI", 16),
            text_color="#6b7280",
            fg_color="#0a0f1a",
            corner_radius=8
        )
        self.video_label.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        
        # Tracking label (se muestra cuando detecta mano)
        self.tracking_label = ctk.CTkLabel(
            camera_container,
            text="R. HAND: TRACKED",
            font=("Segoe UI", 11, "bold"),
            text_color="white",
            fg_color="#10b981",
            corner_radius=6,
            width=150,
            height=30
        )
        
    def create_training_button(self, parent):
        """Botón grande de START TRAINING"""
        button_container = ctk.CTkFrame(parent, fg_color="transparent", height=80)
        button_container.grid(row=3, column=0, sticky="ew")
        button_container.grid_propagate(False)
        button_container.grid_columnconfigure(0, weight=1)
        
        self.start_btn = ctk.CTkButton(
            button_container,
            text="⏺  COMENZAR ENTRENAMIENTO",
            fg_color="#10b981",
            hover_color="#059669",
            text_color="white",
            font=("Segoe UI", 15, "bold"),
            height=55,
            corner_radius=10,
            command=self.toggle_training
        )
        self.start_btn.grid(row=0, column=0, sticky="ew", pady=10)
        
        self.spacebar_hint = ctk.CTkLabel(
            button_container,
            text="Captures 30 samples of 20 frames each",
            font=("Segoe UI", 10),
            text_color="#6b7280"
        )
        self.spacebar_hint.grid(row=1, column=0)
        
    def create_right_panel(self):
        right_panel = ctk.CTkFrame(self, fg_color="transparent", width=280)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_propagate(False)

        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        container = ctk.CTkFrame(right_panel, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew")

        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1) 
        
        # Estadísticas
        self.create_stats_panel(container)
        
        # Sesiones recientes
        self.create_sessions_panel(container)
        
        # Training tip
        self.create_tip_panel(container)

        # ⭐ Botón de entrenar modelo (RESALTADO)
        self.create_train_model_button(container)


    def create_train_model_button(self, parent):
        """Botón para entrenar el modelo - RESALTADO"""
        
        # Contenedor con borde brillante
        button_container = ctk.CTkFrame(
            parent,
            fg_color="#0f3d33",  # Fondo verde oscuro
            corner_radius=14,
            border_width=2,
            border_color="#10b981"  # Borde verde brillante
        )
        button_container.grid(row=3, column=0, sticky="ew", pady=(15, 10))
        
        img_train = ctk.CTkImage(
            Image.open("icons/network_train.png"),
            size=(24, 24),
        )

        # Botón principal
        train_model_btn = ctk.CTkButton(
            button_container,
            text="ENTRENAR MODELO",
            fg_color="#10b981",
            hover_color="#059669",
            image=img_train,
            text_color="white",
            font=("Segoe UI", 14, "bold"),  # Fuente más grande
            height=55,
            corner_radius=10,
            command=self.start_model_training
        )
        train_model_btn.pack(fill="x", padx=5, pady=5)
        
    def start_model_training(self):
        """Inicia el proceso de entrenamiento del modelo"""
        from model_trainer import ModelTrainer
        from components.training_dialog import TrainingDialog
        
        # Abrir diálogo de entrenamiento
        TrainingDialog(self.controller, ModelTrainer() , self.controller)
        
    def create_stats_panel(self, parent):
        """Panel de estadísticas"""
        stats_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=12, height=140)
        stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        stats_frame.grid_propagate(False)
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Título
        title = ctk.CTkLabel(
            stats_frame,
            text="PROGRESO DE ENTRENAMIENTO",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        )
        title.grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(15, 10))
        
        # Barra de progreso
        self.progress_bar = ctk.CTkProgressBar(
            stats_frame,
            height=8,
            corner_radius=4,
            progress_color="#10b981",
            fg_color="#1a2332"
        )
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 15))
        self.progress_bar.set(0)
        
        # SAMPLES
        samples_label = ctk.CTkLabel(
            stats_frame,
            text="MUESTRAS",
            font=("Segoe UI", 9, "bold"),
            text_color="#6b7280"
        )
        samples_label.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 5))
        
        self.samples_value = ctk.CTkLabel(
            stats_frame,
            text="0/30",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        )
        self.samples_value.grid(row=3, column=0, sticky="w", padx=20, pady=(0, 15))
        
        # FRAMES
        frames_label = ctk.CTkLabel(
            stats_frame,
            text="FRAMES",
            font=("Segoe UI", 9, "bold"),
            text_color="#6b7280"
        )
        frames_label.grid(row=2, column=1, sticky="w", padx=20, pady=(0, 5))
        
        self.frames_value = ctk.CTkLabel(
            stats_frame,
            text="0/20",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        )
        self.frames_value.grid(row=3, column=1, sticky="w", padx=20, pady=(0, 15))
        
    def create_sessions_panel(self, parent):
        """Panel de sesiones recientes"""
        sessions_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=12)
        sessions_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        sessions_frame.grid_rowconfigure(1, weight=1)
        sessions_frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(sessions_frame, fg_color="transparent", height=40)
        header.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)
        
        ctk.CTkLabel(
            header,
            text="SESIONES RECIENTES",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        ).pack(side="left")
        
        # Scroll container
        self.sessions_scroll = ctk.CTkScrollableFrame(
            sessions_frame,
            fg_color="transparent",
            scrollbar_button_color="#2d3748",
            scrollbar_button_hover_color="#4a5568"
        )
        self.sessions_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Mensaje inicial
        self.no_sessions_label = ctk.CTkLabel(
            self.sessions_scroll,
            text="No hay sesiones recientes.\nInicia un entrenamiento\n para verlas aquí.",
            font=("Segoe UI", 11),
            text_color="#6b7280",
            justify="center"
        )
        self.no_sessions_label.pack(expand=True, pady=50)
        
    def add_session_item(self, letter, title, subtitle):
        """Agregar item de sesión"""
        # Ocultar mensaje de "no sessions"
        if self.no_sessions_label.winfo_exists():
            self.no_sessions_label.pack_forget()
        
        item = ctk.CTkFrame(self.sessions_scroll, fg_color="#1a2332", corner_radius=8, height=60)
        item.pack(fill="x", pady=(0, 8), padx=5)
        item.grid_propagate(False)
        
        # Avatar
        avatar = ctk.CTkFrame(item, fg_color="#10b981", corner_radius=6, width=40, height=40)
        avatar.place(relx=0.05, rely=0.5, anchor="w")
        
        avatar_label = ctk.CTkLabel(
            avatar,
            text=letter,
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Texto
        text_frame = ctk.CTkFrame(item, fg_color="transparent")
        text_frame.place(relx=0.22, rely=0.5, anchor="w")
        
        ctk.CTkLabel(
            text_frame,
            text=title,
            font=("Segoe UI", 12, "bold"),
            text_color="white",
            anchor="w"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            text_frame,
            text=subtitle,
            font=("Segoe UI", 9),
            text_color="#6b7280",
            anchor="w"
        ).pack(anchor="w")
        
    def create_tip_panel(self, parent):
        """Panel de consejos"""
        tip_frame = ctk.CTkFrame(parent, fg_color="#0f3d33", corner_radius=12, height=100)
        tip_frame.grid(row=2, column=0, sticky="ew")
        tip_frame.grid_propagate(False)
        
        # Icono
        tip_icon = ctk.CTkLabel(
            tip_frame,
            text="● TIP DE ENTRENAMIENTO",
            font=("Segoe UI", 9, "bold"),
            text_color="#10b981"
        )
        tip_icon.pack(anchor="w", padx=20, pady=(15, 5))
        
        # Texto
        tip_text = ctk.CTkLabel(
            tip_frame,
            text="Varía la distancia desde la cámara \npara mejorar la robustez del modelo\n en diferentes entornos.",
            font=("Segoe UI", 11),
            text_color="#d1fae5",
            justify="left"
        )
        tip_text.pack(anchor="w", padx=20, pady=(0, 15))
        
    def set_training_mode(self, mode):
        """Cambiar modo de entrenamiento"""
        self.training_mode = mode
        
        if mode == "Letter":
            self.letter_btn.configure(
                fg_color="#10b981",
                hover_color="#059669",
                text_color="white"
            )
            self.word_btn.configure(
                fg_color="#374151",
                hover_color="#4b5563",
                text_color="#9ca3af"
            )
            self.text_input.configure(placeholder_text="Ingrese una sola letra (a-z)...")
        else:
            self.word_btn.configure(
                fg_color="#10b981",
                hover_color="#059669",
                text_color="white"
            )
            self.letter_btn.configure(
                fg_color="#374151",
                hover_color="#4b5563",
                text_color="#9ca3af"
            )
            self.text_input.configure(placeholder_text="Ingrese una palabra...")
            
    def toggle_training(self):
        """Iniciar/detener entrenamiento"""
        if not self.is_recording:
            # Validar que hay texto objetivo
            target = self.text_input.get().strip().lower()
            if not target:
                show_warning(self, "Por favor ingresa un texto objetivo")
                return
            
            # Validar según el modo
            if self.training_mode == "Letter" and len(target) != 1:
                show_warning(self, "En modo Letra solo se permite una letra")
                return
            
            # Verificar que la cámara esté activa
            if not self.controller.camera_active:
                show_error(self, "Activa la cámara antes de comenzar el entrenamiento")
                return
            
            self.target_text = target
            self.is_recording = True
            self.recorded_samples = 0
            
            # Iniciar captura
            if self.controller.data_capture:
                self.controller.data_capture.start_capture(
                    target=self.target_text,
                    mode=self.training_mode,
                    num_samples=30
                )
            
            # Cambiar UI
            self.start_btn.configure(
                text="⏹  DETENER ENTRENAMIENTO",
                fg_color="#ef4444",
                hover_color="#dc2626"
            )
            
        else:
            self.stop_training()
            
    def stop_training(self):
        """Detener entrenamiento"""
        self.is_recording = False
        
        # Detener captura
        if self.controller.data_capture:
            self.controller.data_capture.stop_capture()
        
        # Cambiar UI
        self.start_btn.configure(
            text="⏺  COMENZAR ENTRENAMIENTO",
            fg_color="#10b981",
            hover_color="#059669"
        )
        
        # Resetear progreso
        self.progress_bar.set(0)
        self.samples_value.configure(text="0/30")
        self.frames_value.configure(text="0/20")
        
        # Agregar a sesiones si hay target
        if self.target_text:
            self.add_new_session()
        
    def add_new_session(self):
        """Agregar nueva sesión a la lista"""
        now = datetime.now()
        time_str = now.strftime("Just now")
        
        # Determinar avatar (primera letra del target)
        avatar_letter = self.target_text[0].upper()
        
        # Título
        if self.training_mode == "Letter":
            title = f'Letter: "{self.target_text.upper()}"'
        else:
            title = f'Word: "{self.target_text.capitalize()}"'
        
        # Subtítulo
        subtitle = f"{time_str} • 30 samples"
        
        # Agregar al panel
        self.add_session_item(avatar_letter, title, subtitle)
    
    def update_training_stats(self, sample, total_samples, frame, total_frames):
        """Actualizar estadísticas de entrenamiento"""
        self.samples_value.configure(text=f"{sample}/{total_samples}")
        self.frames_value.configure(text=f"{frame}/{total_frames}")