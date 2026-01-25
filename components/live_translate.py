import customtkinter as ctk
from PIL import Image
from datetime import datetime

class LiveTranslateFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        # Configurar grid
        self.grid_columnconfigure(0, weight=4)  # Main Feed
        self.grid_columnconfigure(1, weight=2)  # Right Panel
        self.grid_rowconfigure(0, weight=1)

        self.create_widgets()

    def create_widgets(self):
        # ===== PANEL CENTRAL - VIDEO =====
        self.main_feed = ctk.CTkFrame(self, fg_color="transparent")
        self.main_feed.grid(row=0, column=0, padx=10, pady=0, sticky="nsew")
        
        # Contenedor del video con bordes más redondeados
        self.video_container = ctk.CTkFrame(
            self.main_feed, 
            fg_color="#1a2332",
            corner_radius=30,
            border_width=0
        )
        self.video_container.pack(fill="both", expand=True)
        
        # Video label
        self.video_label = ctk.CTkLabel(
            self.video_container, 
            text="Camara Inactiva\n\nClick 'Camara Inactiva' para comenzar",
            fg_color="#0f1419", 
            font=("Segoe UI", 14), 
            text_color="#4a5568",
            corner_radius=25
        )
        self.video_label.pack(fill="both", expand=True, padx=15, pady=15)

        # Badge LIVE FEED
        self.live_badge = ctk.CTkLabel(
            self.video_container, 
            text="⚫ OFFLINE",
            font=("Segoe UI", 9, "bold"), 
            text_color="white",
            fg_color="#374151",
            bg_color="transparent", 
            corner_radius=8,
            width=80, 
            height=28
        )
        self.live_badge.place(x=25, y=25)
        
        # Tracking label
        self.tracking_label = ctk.CTkLabel(
            self.video_container, 
            text="R. HAND: TRACKED",
            font=("Segoe UI", 9, "bold"), 
            fg_color="#10b981", 
            bg_color="transparent",
            text_color="white", 
            corner_radius=8, 
            width=150, 
            height=28
        )
        
        # Panel de texto reconocido
        self.rec_box = ctk.CTkFrame(
            self.main_feed, 
            fg_color="#1a2332", 
            corner_radius=25, 
            height=140
        )
        self.rec_box.pack(fill="x", pady=(15, 0))
        self.rec_box.pack_propagate(False)
        
        ctk.CTkLabel(
            self.rec_box, 
            text="Palabra reconocida:", 
            font=("Segoe UI", 10), 
            text_color="#6b7280"
        ).pack(pady=(15, 5))
        
        # Frame horizontal para palabra + checkmark
        word_frame = ctk.CTkFrame(self.rec_box, fg_color="transparent")
        word_frame.pack(pady=10)
        
        self.word_display = ctk.CTkLabel(
            word_frame, 
            text="---", 
            font=("Segoe UI", 48, "bold"), 
            text_color="white"
        )
        self.word_display.pack(side="left", padx=(0, 15))
        
        self.check_icon = ctk.CTkLabel(
            word_frame,
            text="✓",
            font=("Segoe UI", 32, "bold"),
            text_color="#10b981",
            width=40,
            height=40
        )
        # No se muestra por defecto
        
        # Barra de oración - SCROLL VERTICAL
        self.sentence_bar = ctk.CTkFrame(
            self.main_feed, 
            fg_color="#1a2332", 
            corner_radius=20, 
            height=100
        )
        self.sentence_bar.pack(fill="x", pady=(15, 0))
        self.sentence_bar.pack_propagate(False)
        
        # Contenedor scrollable VERTICAL para las palabras
        self.words_scroll = ctk.CTkScrollableFrame(
            self.sentence_bar,
            fg_color="transparent",
            orientation="vertical",
            height=70,
            scrollbar_button_color="#374151",
            scrollbar_button_hover_color="#4b5563"
        )
        self.words_scroll.pack(side="left", fill="both", expand=True, padx=15, pady=10)
        
        # Label de texto que contendrá las palabras
        self.sentence_text = ctk.CTkLabel(
            self.words_scroll,
            text="",
            font=("Segoe UI", 13),
            text_color="#e5e7eb",
            justify="left",
            anchor="w",
            wraplength=520
        )
        self.sentence_text.pack(fill="both", expand=True, anchor="w")
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(self.sentence_bar, fg_color="transparent")
        buttons_frame.pack(side="right", padx=15)
        
        # Botón de borrar (icono)
        self.clear_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑",
            width=40,
            height=40,
            fg_color="#374151",
            hover_color="#4b5563",
            corner_radius=10,
            font=("Segoe UI", 16),
            command=self.controller.clear_sentence
        )
        self.clear_btn.pack(side="left", padx=5)
        
        img_copy = ctk.CTkImage(
            Image.open("icons/copy.png"),
            size=(20, 20),
        )
        # Botón de copiar
        self.copy_btn = ctk.CTkButton(
            buttons_frame,
            text="COPIAR",
            image=img_copy,
            width=100,
            height=40,
            fg_color="#10b981",
            hover_color="#059669",
            text_color="white",
            corner_radius=10,
            font=("Segoe UI", 11, "bold"),
            command=self.controller.copy_sentence
        )
        self.copy_btn.pack(side="left", padx=5)

        # ===== PANEL DERECHO =====
        self.right_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        
        # --- MODEL STATUS PANEL ---
        self.status_box = ctk.CTkFrame(
            self.right_panel, 
            fg_color="#1a2332", 
            corner_radius=20
        )
        self.status_box.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            self.status_box, 
            text="ESTADO DEL MODELO", 
            font=("Segoe UI", 11, "bold"), 
            text_color="#6b7280"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        # Fila de Confianza
        conf_row = ctk.CTkFrame(self.status_box, fg_color="transparent")
        conf_row.pack(fill="x", padx=20)
        
        ctk.CTkLabel(
            conf_row, 
            text="CONFIANZA", 
            font=("Segoe UI", 10), 
            text_color="#6b7280"
        ).pack(side="left")
        
        self.conf_val_label = ctk.CTkLabel(
            conf_row, 
            text="0%", 
            font=("Segoe UI", 18, "bold"), 
            text_color="#10b981"
        )
        self.conf_val_label.pack(side="right")

        # Barra de Progreso
        self.conf_bar = ctk.CTkProgressBar(
            self.status_box, 
            height=10, 
            progress_color="#10b981", 
            fg_color="#0f1419",
            corner_radius=5
        )
        self.conf_bar.pack(fill="x", padx=20, pady=10)
        self.conf_bar.set(0.0)

        # Estado de Detección
        det_row = ctk.CTkFrame(self.status_box, fg_color="transparent")
        det_row.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(
            det_row, 
            text="ESTADO DETECCIÓN", 
            font=("Segoe UI", 10), 
            text_color="#6b7280"
        ).pack(side="left")

        self.det_status = ctk.CTkLabel(
            det_row, 
            text="● INACTIVO", 
            font=("Segoe UI", 10, "bold"), 
            text_color="#ef4444"
        )
        self.det_status.pack(side="right")

        # --- RECENT ACTIVITY ---
        self.act_box = ctk.CTkFrame(
            self.right_panel, 
            fg_color="#1a2332", 
            corner_radius=20
        )
        self.act_box.pack(fill="both", expand=True, pady=0)
        
        act_header = ctk.CTkFrame(self.act_box, fg_color="transparent")
        act_header.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            act_header, 
            text="ACTIVIDAD RECIENTE", 
            font=("Segoe UI", 11, "bold"), 
            text_color="#6b7280"
        ).pack(side="left")
        
        # Icono de refrescar
        refresh_icon = ctk.CTkLabel(
            act_header,
            text="↻",
            font=("Segoe UI", 16),
            text_color="#6b7280",
            cursor="hand2"
        )
        refresh_icon.pack(side="right")
        
        self.messages_frame = ctk.CTkScrollableFrame(
            self.act_box, 
            fg_color="transparent", 
            height=250
        )
        self.messages_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        # Botón de Exportar
        self.export_btn = ctk.CTkButton(
            self.act_box, 
            text="⬇ EXPORTAR LOG", 
            fg_color="#0f1419", 
            hover_color="#1a2332",
            border_width=1,
            border_color="#374151",
            height=40, 
            font=("Segoe UI", 11, "bold"),
            text_color="#9ca3af",
            corner_radius=12
        )
        self.export_btn.pack(fill="x", padx=20, pady=15)

    def add_activity_message(self, time, message):
        """Agrega un mensaje a la actividad reciente"""
        msg_frame = ctk.CTkFrame(
            self.messages_frame, 
            fg_color="#0f1419", 
            corner_radius=12, 
            height=65
        )
        msg_frame.pack(fill="x", pady=4)
        msg_frame.pack_propagate(False)
        
        time_label = ctk.CTkLabel(
            msg_frame, 
            text=time, 
            font=("Segoe UI", 9), 
            text_color="#6b7280"
        )
        time_label.pack(anchor="w", padx=12, pady=(10, 2))
        
        msg_label = ctk.CTkLabel(
            msg_frame, 
            text=f'"{message}"', 
            font=("Segoe UI", 10), 
            text_color="white", 
            anchor="w"
        )
        msg_label.pack(anchor="w", padx=12, pady=(0, 10))

    def add_word_chip(self, word, is_current=False):
        """Actualiza el texto de la oración en el label"""
        # No se usa más para chips individuales
        pass
        
    def clear_word_chips(self):
        """Limpia el texto de palabras"""
        self.sentence_text.configure(text="")
    
    def update_sentence_text(self, sentence_list):
        """Actualiza el texto completo de la oración"""
        if sentence_list:
            # Crear texto con la última palabra resaltada
            text = " ".join(sentence_list)
            self.sentence_text.configure(text=text)
        else:
            self.sentence_text.configure(text="")
    
    def update_word_display(self, word):
        """Actualiza la palabra detectada"""
        if word and word != "---":
            self.word_display.configure(text=word)
            self.check_icon.pack(side="left")
        else:
            self.word_display.configure(text="---")
            self.check_icon.pack_forget()