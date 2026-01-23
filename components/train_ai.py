import customtkinter as ctk
from PIL import Image
import cv2
from datetime import datetime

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
            text="TRAINING TYPE",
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
            text="Letter",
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
            text="Word",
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
            text="TARGET TEXT INPUT",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        )
        input_label.grid(row=0, column=1, sticky="w", padx=20, pady=(15, 5))
        
        self.text_input = ctk.CTkEntry(
            controls,
            placeholder_text="Hello",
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
        
        # Indicador CAMERA ACTIVE
        self.camera_indicator = ctk.CTkLabel(
            camera_container,
            text="● CAMERA ACTIVE",
            font=("Segoe UI", 10, "bold"),
            text_color="#10b981",
            fg_color="transparent"
        )
        self.camera_indicator.place(relx=0.02, rely=0.02)
        
        # Video Label
        self.video_label = ctk.CTkLabel(
            camera_container,
            text="Camera Inactive\nClick 'Camera Inactive' to start",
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
        button_container.grid(row=2, column=0, sticky="ew")
        button_container.grid_propagate(False)
        button_container.grid_columnconfigure(0, weight=1)
        
        self.start_btn = ctk.CTkButton(
            button_container,
            text="⏺  START TRAINING",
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
            text="Press Spacebar to start/stop recording",
            font=("Segoe UI", 10),
            text_color="#6b7280"
        )
        self.spacebar_hint.grid(row=1, column=0)
        
    def create_right_panel(self):
        """Panel derecho con estadísticas y sesiones recientes"""
        right_panel = ctk.CTkFrame(self, fg_color="transparent", width=280)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_propagate(False)
        right_panel.grid_rowconfigure(1, weight=1)
        
        # Estadísticas
        self.create_stats_panel(right_panel)
        
        # Sesiones recientes
        self.create_sessions_panel(right_panel)
        
        # Training tip
        self.create_tip_panel(right_panel)
        
    def create_stats_panel(self, parent):
        """Panel de estadísticas"""
        stats_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=12, height=120)
        stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        stats_frame.grid_propagate(False)
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Título
        title = ctk.CTkLabel(
            stats_frame,
            text="TRAINING PROGRESS",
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
        
        # ACCURACY
        acc_label = ctk.CTkLabel(
            stats_frame,
            text="ACCURACY",
            font=("Segoe UI", 9, "bold"),
            text_color="#6b7280"
        )
        acc_label.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 5))
        
        self.accuracy_value = ctk.CTkLabel(
            stats_frame,
            text="96.4%",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        )
        self.accuracy_value.grid(row=3, column=0, sticky="w", padx=20, pady=(0, 15))
        
        # LATENCY
        lat_label = ctk.CTkLabel(
            stats_frame,
            text="LATENCY",
            font=("Segoe UI", 9, "bold"),
            text_color="#6b7280"
        )
        lat_label.grid(row=2, column=1, sticky="w", padx=20, pady=(0, 5))
        
        self.latency_value = ctk.CTkLabel(
            stats_frame,
            text="12ms",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        )
        self.latency_value.grid(row=3, column=1, sticky="w", padx=20, pady=(0, 15))
        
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
            text="RECENT SESSIONS",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b7280"
        ).pack(side="left")
        
        view_all = ctk.CTkLabel(
            header,
            text="VIEW ALL",
            font=("Segoe UI", 9, "bold"),
            text_color="#10b981",
            cursor="hand2"
        )
        view_all.pack(side="right")
        
        # Scroll container
        scroll_container = ctk.CTkScrollableFrame(
            sessions_frame,
            fg_color="transparent",
            scrollbar_button_color="#2d3748",
            scrollbar_button_hover_color="#4a5568"
        )
        scroll_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Sesiones de ejemplo
        self.add_session_item(scroll_container, "T", "Sign: \"Hello\"", "2 mins ago • 150 samples")
        self.add_session_item(scroll_container, "A", "Sign: \"A\"", "1 hour ago • 300 samples")
        self.add_session_item(scroll_container, "A", "Sign: \"B\"", "Yesterday • 500 samples")
        
    def add_session_item(self, parent, letter, title, subtitle):
        """Agregar item de sesión"""
        item = ctk.CTkFrame(parent, fg_color="#1a2332", corner_radius=8, height=60)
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
            text="● TRAINING TIP",
            font=("Segoe UI", 9, "bold"),
            text_color="#10b981"
        )
        tip_icon.pack(anchor="w", padx=20, pady=(15, 5))
        
        # Texto
        tip_text = ctk.CTkLabel(
            tip_frame,
            text="Vary your distance from the camera to\nimprove model robustness across\ndifferent environments.",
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
            
    def toggle_training(self):
        """Iniciar/detener entrenamiento"""
        if not self.is_recording:
            # Validar que hay texto objetivo
            target = self.text_input.get().strip()
            if not target:
                print("Por favor ingresa un texto objetivo")
                return
                
            self.target_text = target
            self.is_recording = True
            self.recorded_samples = 0
            
            # Cambiar UI
            self.start_btn.configure(
                text="⏹  STOP TRAINING",
                fg_color="#ef4444",
                hover_color="#dc2626"
            )
            
            print(f"Iniciando entrenamiento: {self.training_mode} - '{self.target_text}'")
            # Aquí llamarías a la función de entrenamiento real
            
        else:
            self.is_recording = False
            
            # Cambiar UI
            self.start_btn.configure(
                text="⏺  START TRAINING",
                fg_color="#10b981",
                hover_color="#059669"
            )
            
            print(f"Detenido. Muestras grabadas: {self.recorded_samples}")
            
            # Agregar a sesiones
            self.add_new_session()
            
    def add_new_session(self):
        """Agregar nueva sesión a la lista"""
        # Aquí podrías agregar la sesión a la lista de recientes
        pass