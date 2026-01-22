import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
from datetime import datetime
from traductor import SignDetector  # Importar la clase

# Configuración de apariencia
ctk.set_appearance_mode("dark")

class SignToTextApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Eliminar barra de título nativa
        self.overrideredirect(True)
        
        # Configurar tamaño y centrar ventana
        window_width = 1100
        window_height = 720
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Colores del tema
        self.configure(fg_color="#081c1c")
        
        # Variables para mover la ventana
        self.offset_x = 0
        self.offset_y = 0
        
        # Variables
        self.camera_active = False
        self.cap = None
        self.current_sentence = []
        self.current_image = None  # Mantener referencia de la imagen actual
        
        # Inicializar el detector de señas
        try:
            self.sign_detector = SignDetector(
                model_path="modelo_lstm_1.h5",
                encoder_path="etiquetas_encoder.pkl",
                hand_model_path="hand_landmarker.task"
            )
            self.detector_ready = True
        except Exception as e:
            print(f"Error al cargar el detector: {e}")
            self.detector_ready = False
        
        # Configurar grid principal
        self.grid_columnconfigure(0, weight=1)  # Sidebar
        self.grid_columnconfigure(1, weight=4)  # Main Feed
        self.grid_columnconfigure(2, weight=2)  # Right Panel
        self.grid_rowconfigure(1, weight=1)
        
        self.create_ui()
        
    def create_ui(self):
        # ===== BARRA DE TÍTULO PERSONALIZADA =====
        self.header = ctk.CTkFrame(self, fg_color="#081c1c", height=60, corner_radius=0)
        self.header.grid(row=0, column=0, columnspan=3, sticky="ew", padx=20)
        
        # Hacer que la ventana se pueda arrastrar desde el header
        self.header.bind('<Button-1>', self.start_move)
        self.header.bind('<B1-Motion>', self.do_move)
        
        # Logo y título
        logo_label = ctk.CTkLabel(self.header, text="◆ SignToText ", 
                                 font=("Segoe UI", 20, "bold"), text_color="#26c6da")
        logo_label.pack(side="left", pady=15)
        logo_label.bind('<Button-1>', self.start_move)
        logo_label.bind('<B1-Motion>', self.do_move)
        
        ai_label = ctk.CTkLabel(self.header, text="AI", 
                               font=("Segoe UI", 20, "bold"), text_color="#00bcd4")
        ai_label.pack(side="left", pady=15)
        ai_label.bind('<Button-1>', self.start_move)
        ai_label.bind('<B1-Motion>', self.do_move)
        
        tagline = ctk.CTkLabel(self.header, text="  REAL-TIME TRANSLATION ENGINE", 
                              font=("Segoe UI", 10), text_color="#3d5a5a")
        tagline.pack(side="left", pady=(22, 15))
        tagline.bind('<Button-1>', self.start_move)
        tagline.bind('<B1-Motion>', self.do_move)
        
        # Estadísticas en el centro
        stats_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        stats_frame.pack(side="left", expand=True)
        stats_frame.bind('<Button-1>', self.start_move)
        stats_frame.bind('<B1-Motion>', self.do_move)
        
        conf_label = ctk.CTkLabel(stats_frame, text="CONFIDENCE  ", 
                                 font=("Segoe UI", 9), text_color="#3d5a5a")
        conf_label.pack(side="left")
        conf_label.bind('<Button-1>', self.start_move)
        conf_label.bind('<B1-Motion>', self.do_move)
        
        self.conf_value = ctk.CTkLabel(stats_frame, text="0%  ", 
                                      font=("Segoe UI", 11, "bold"), text_color="#26c6da")
        self.conf_value.pack(side="left")
        self.conf_value.bind('<Button-1>', self.start_move)
        self.conf_value.bind('<B1-Motion>', self.do_move)
        
        lat_label = ctk.CTkLabel(stats_frame, text="LATENCY  ", 
                                font=("Segoe UI", 9), text_color="#3d5a5a")
        lat_label.pack(side="left")
        lat_label.bind('<Button-1>', self.start_move)
        lat_label.bind('<B1-Motion>', self.do_move)
        
        self.lat_value = ctk.CTkLabel(stats_frame, text="--ms", 
                                     font=("Segoe UI", 11, "bold"), text_color="#26c6da")
        self.lat_value.pack(side="left")
        self.lat_value.bind('<Button-1>', self.start_move)
        self.lat_value.bind('<B1-Motion>', self.do_move)
        
        # Botones de control
        close_btn = ctk.CTkButton(self.header, text="✕", width=35, height=35,
                                 fg_color="transparent", hover_color="#e74c3c",
                                 font=("Segoe UI", 14), command=self.close_window,
                                 corner_radius=8)
        close_btn.pack(side="right", padx=2)
        
        maximize_btn = ctk.CTkButton(self.header, text="□", width=35, height=35,
                                    fg_color="transparent", hover_color="#1a3d3d",
                                    font=("Segoe UI", 14), command=self.maximize_window,
                                    corner_radius=8)
        maximize_btn.pack(side="right", padx=2)
        
        minimize_btn = ctk.CTkButton(self.header, text="─", width=35, height=35,
                                    fg_color="transparent", hover_color="#1a3d3d",
                                    font=("Segoe UI", 14), command=self.minimize_window,
                                    corner_radius=8)
        minimize_btn.pack(side="right", padx=2)
        
        settings_btn = ctk.CTkButton(self.header, text="⚙", width=35, height=35,
                                    fg_color="#1a3d3d", text_color="white",
                                    font=("Segoe UI", 14), corner_radius=8,
                                    hover_color="#0f2929")
        settings_btn.pack(side="right", padx=5)
        
        self.cam_btn = ctk.CTkButton(self.header, text="📹 Camera Inactive",
                                    fg_color="#1a3d3d", text_color="white",
                                    font=("Segoe UI", 12, "bold"), corner_radius=20,
                                    height=35, command=self.toggle_camera,
                                    hover_color="#26c6da")
        self.cam_btn.pack(side="right", padx=15)
        
        # ===== SIDEBAR IZQUIERDA =====
        self.sidebar = ctk.CTkFrame(self, fg_color="#0a2525", corner_radius=15)
        self.sidebar.grid(row=1, column=0, padx=(20, 10), pady=20, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="TOOLS", font=("Segoe UI", 11, "bold"),
                    text_color="#3d5a5a").pack(anchor="w", padx=20, pady=(20, 10))
        
        tools = [
            ("✨ Live Translate", "#1a3d3d"),
            ("↺ History", "transparent"),
            ("📖 Glossary", "transparent"),
            ("📊 Analytics", "transparent")
        ]
        
        for text, color in tools:
            btn = ctk.CTkButton(self.sidebar, text=text, fg_color=color,
                               anchor="w", corner_radius=10, height=40,
                               hover_color="#0f2929" if color == "transparent" else "#163333")
            btn.pack(fill="x", padx=10, pady=2)
        
        # Botón para limpiar secuencia
        self.clear_seq_btn = ctk.CTkButton(self.sidebar, text="🔄 Reset Detection",
                                          fg_color="#1a3d3d", corner_radius=10,
                                          hover_color="#163333",
                                          command=self.reset_detection)
        self.clear_seq_btn.pack(fill="x", padx=15, pady=(10, 5))
        
        export_btn = ctk.CTkButton(self.sidebar, text="💾 EXPORT SESSION",
                                  fg_color="#1a3d3d", corner_radius=10,
                                  hover_color="#163333")
        export_btn.pack(side="bottom", fill="x", padx=15, pady=20)
        
        # ===== PANEL CENTRAL - VIDEO =====
        self.main_feed = ctk.CTkFrame(self, fg_color="transparent")
        self.main_feed.grid(row=1, column=1, padx=10, pady=20, sticky="nsew")
        
        # Contenedor del video
        self.video_container = ctk.CTkFrame(self.main_feed, fg_color="#000000",
                                           corner_radius=25, border_width=2,
                                           border_color="#1a3d3d")
        self.video_container.pack(fill="both", expand=True)
        
        # Badge LIVE STREAM
        self.live_badge = ctk.CTkLabel(self.video_container, text="⚫ OFFLINE",
                                      font=("Segoe UI", 10, "bold"), text_color="white",
                                      fg_color="#3d5a5a", corner_radius=8,
                                      width=130, height=30)
        self.live_badge.place(x=15, y=15)
        
        # Label del video
        self.video_label = ctk.CTkLabel(self.video_container, 
                                       text="Camera Inactive\n\nClick 'Camera Inactive' to start",
                                       fg_color="#1a1a1a",
                                       font=("Segoe UI", 14),
                                       text_color="#3d5a5a")
        self.video_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tracking label
        self.tracking_label = ctk.CTkLabel(self.video_container, 
                                          text="TRACKING: WAITING...",
                                          font=("Segoe UI", 9, "bold"),
                                          fg_color="#3d5a5a", text_color="white",
                                          corner_radius=6, width=170, height=25)
        
        # Panel de texto reconocido
        self.rec_box = ctk.CTkFrame(self.main_feed, fg_color="#0d2b2b",
                                   corner_radius=20, height=120)
        self.rec_box.pack(fill="x", pady=(15, 0))
        
        ctk.CTkLabel(self.rec_box, text="RECOGNIZED SIGN",
                    font=("Segoe UI", 11), text_color="#3d5a5a").pack(pady=(10, 0))
        
        self.word_display = ctk.CTkLabel(self.rec_box, text="---",
                                        font=("Segoe UI", 42, "bold"),
                                        text_color="white")
        self.word_display.pack(pady=5)
        
        # Barra de oración
        self.sentence_bar = ctk.CTkFrame(self.main_feed, fg_color="#0a2525",
                                    corner_radius=15, height=60)  
        self.sentence_bar.pack(fill="x", pady=(15, 0))
        self.sentence_bar.pack_propagate(False)
        
        # Frame para las palabras
        self.scroll_container = ctk.CTkScrollableFrame(
            self.sentence_bar, 
            fg_color="transparent", 
            orientation="vertical",
            height=40,  
            label_text="",
            corner_radius=0,
            scrollbar_button_color="#1a3d3d",
            scrollbar_button_hover_color="#26c6da"
        )
        self.scroll_container.pack(side="left", fill="both", expand=True, padx=10, pady=5)

        self.sentence_label = ctk.CTkLabel(self.scroll_container, text="",
                                            wraplength=550,
                                            justify="left",
                                            font=("Segoe UI", 12),
                                            text_color="#26c6da")
        self.sentence_label.pack(fill="x", expand=True, pady=0, padx=5)
        
        clear_btn = ctk.CTkButton(self.sentence_bar, text="Clear", width=70,
                                 fg_color="transparent", text_color="#3d5a5a",
                                 corner_radius=10, hover_color="#1a3d3d",
                                 command=self.clear_sentence)
        clear_btn.pack(side="right", padx=5, pady=10)
        
        copy_btn = ctk.CTkButton(self.sentence_bar, text="📋 Copy", width=80,
                                fg_color="#00bcd4", text_color="#081c1c",
                                corner_radius=10, hover_color="#26c6da",
                                font=("Segoe UI", 11, "bold"),
                                command=self.copy_sentence)
        copy_btn.pack(side="right", padx=10, pady=10)
        
        # ===== PANEL DERECHO =====
        self.right_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.right_panel.grid(row=1, column=2, padx=(10, 20), pady=20, sticky="nsew")
        
        # Recent Activity
        self.act_box = ctk.CTkFrame(self.right_panel, fg_color="#0a2525",
                                   corner_radius=20)
        self.act_box.pack(fill="both", expand=True, pady=(0, 15))
        
        act_header = ctk.CTkFrame(self.act_box, fg_color="transparent")
        act_header.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(act_header, text="RECENT ACTIVITY",
                    font=("Segoe UI", 12, "bold"),
                    text_color="#3d5a5a").pack(side="left")
        
        refresh_btn = ctk.CTkLabel(act_header, text="↻",
                                  font=("Segoe UI", 14),
                                  text_color="#3d5a5a",
                                  cursor="hand2")
        refresh_btn.pack(side="right")
        
        # Frame scrollable para mensajes
        self.messages_frame = ctk.CTkScrollableFrame(self.act_box, 
                                                     fg_color="transparent",
                                                     height=200)
        self.messages_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Quick Glossary
        self.glo_box = ctk.CTkFrame(self.right_panel, fg_color="#0a2525",
                                   corner_radius=20)
        self.glo_box.pack(fill="both", expand=True)
        
        glo_header = ctk.CTkFrame(self.glo_box, fg_color="transparent")
        glo_header.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(glo_header, text="QUICK GLOSSARY",
                    font=("Segoe UI", 12, "bold"),
                    text_color="#3d5a5a").pack(side="left")
        
        view_all = ctk.CTkLabel(glo_header, text="View All",
                               font=("Segoe UI", 10),
                               text_color="#26c6da",
                               cursor="hand2")
        view_all.pack(side="right")
        
        # Iconos de glosario
        glossary_items = [
            ("👋", "HELLO", "🙏", "PLEASE"),
            ("❤️", "LOVE", "👍", "GOOD")
        ]
        
        for icon1, text1, icon2, text2 in glossary_items:
            row_frame = ctk.CTkFrame(self.glo_box, fg_color="transparent")
            row_frame.pack(fill="x", padx=15, pady=3)
            
            for icon, text in [(icon1, text1), (icon2, text2)]:
                item = ctk.CTkFrame(row_frame, fg_color="#0d2b2b",
                                   corner_radius=12, width=110, height=85)
                item.pack(side="left", padx=5)
                
                icon_label = ctk.CTkLabel(item, text=icon,
                                         font=("Segoe UI", 28),
                                         text_color="#26c6da")
                icon_label.pack(pady=(15, 5))
                
                text_label = ctk.CTkLabel(item, text=text,
                                         font=("Segoe UI", 9, "bold"),
                                         text_color="white")
                text_label.pack(pady=(0, 10))
    
    def toggle_camera(self):
        if not self.camera_active:
            self.camera_active = True
            self.cap = cv2.VideoCapture(0)
            self.cam_btn.configure(text="📹 Camera Active", fg_color="#00bcd4", 
                                  text_color="#081c1c")
            self.live_badge.configure(text="🔴 LIVE STREAM", fg_color="#dc2626")
            self.update_video()
        else:
            self.clear_sentence()
            self.camera_active = False
            if self.cap:
                self.cap.release()
            self.cam_btn.configure(text="📹 Camera Inactive", fg_color="#1a3d3d",
                                  text_color="white")
            self.live_badge.configure(text="⚫ OFFLINE", fg_color="#3d5a5a")
            
            # Limpiar la imagen y restablecer el texto
            self.current_image = None
            self.video_label.configure(image="", 
                                      text="Camera Inactive\n\nClick 'Camera Inactive' to start")
            self.tracking_label.place_forget()
    
    def update_video(self):
        if self.camera_active and self.cap and self.detector_ready:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                # Procesar frame con el detector de señas
                import time
                start_time = time.time()
                
                frame_processed, prediccion, confianza, hand_detected = \
                    self.sign_detector.procesar_frame(frame)
                
                # Calcular latencia
                latency_ms = int((time.time() - start_time) * 1000)
                
                # Actualizar UI con los resultados
                self.update_prediction_ui(prediccion, confianza, hand_detected, latency_ms)
                
                # Mostrar video - IMPORTANTE: Mantener referencia de la imagen
                img = Image.fromarray(cv2.cvtColor(frame_processed, cv2.COLOR_BGR2RGB))
                self.current_image = ctk.CTkImage(light_image=img, dark_image=img, 
                                                  size=(580, 420))
                self.video_label.configure(image=self.current_image, text="")
        
        if self.camera_active:
            self.after(10, self.update_video)
    
    def update_prediction_ui(self, prediccion, confianza, hand_detected, latency_ms):
        """Actualiza la interfaz con la predicción actual"""
        # Actualizar confianza y latencia
        self.conf_value.configure(text=f"{int(confianza * 100)}%  ")
        self.lat_value.configure(text=f"{latency_ms}ms")
        
        # Actualizar tracking label
        if hand_detected:
            self.tracking_label.configure(text="TRACKING: HAND DETECTED",
                                        fg_color="#00bcd4", text_color="#081c1c")
            self.tracking_label.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.tracking_label.configure(text="TRACKING: NO HAND",
                                        fg_color="#3d5a5a", text_color="white")
            self.tracking_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Actualizar palabra reconocida
        if prediccion and prediccion != "":
            self.word_display.configure(text=f"{prediccion}  ✔")
            
            # Agregar a la oración si es una palabra nueva
            if len(self.current_sentence) == 0 or self.current_sentence[-1] != prediccion:
                self.add_word_to_sentence(prediccion)
        else:
            self.word_display.configure(text="---")
    
    def add_word_to_sentence(self, word):
        """Agrega una palabra a la oración actual"""
        self.current_sentence.append(word)
        self.update_sentence_display()
        
        # Agregar a la actividad reciente
        current_time = datetime.now().strftime("%H:%M")
        self.add_activity_message(current_time, word)
    
    def update_sentence_display(self):
        """Actualiza la visualización de la oración"""
        sentence = " ".join(self.current_sentence)
        self.sentence_label.configure(text=sentence)
    
    def add_activity_message(self, time, message):
        """Agrega un mensaje a la actividad reciente"""
        msg_frame = ctk.CTkFrame(self.messages_frame, fg_color="#0d2b2b",
                                corner_radius=12, height=55)
        msg_frame.pack(fill="x", pady=3)
        
        time_label = ctk.CTkLabel(msg_frame, text=time,
                                 font=("Segoe UI", 9),
                                 text_color="#3d5a5a")
        time_label.pack(anchor="w", padx=12, pady=(8, 0))
        
        msg_label = ctk.CTkLabel(msg_frame, text=message,
                                font=("Segoe UI", 10),
                                text_color="white", anchor="w")
        msg_label.pack(anchor="w", padx=12, pady=(0, 8))
    
    def clear_sentence(self):
        """Limpia la oración actual"""
        self.current_sentence.clear()
        self.update_sentence_display()
    
    def copy_sentence(self):
        """Copia la oración al portapapeles"""
        sentence = " ".join(self.current_sentence)
        self.clipboard_clear()
        self.clipboard_append(sentence)
    
    def reset_detection(self):
        """Reinicia el detector de señas"""
        if self.detector_ready:
            self.sign_detector.reset_secuencia()
            self.word_display.configure(text="---")
            self.conf_value.configure(text="0%  ")
    
    def start_move(self, event):
        self.offset_x = event.x
        self.offset_y = event.y
    
    def do_move(self, event):
        x = self.winfo_x() + event.x - self.offset_x
        y = self.winfo_y() + event.y - self.offset_y
        self.geometry(f"+{x}+{y}")
    
    def minimize_window(self):
        self.iconify()
    
    def maximize_window(self):
        if self.state() == 'normal':
            self.state('zoomed')
        else:
            self.state('normal')
    
    def close_window(self):
        if self.cap:
            self.cap.release()
        self.quit()

if __name__ == "__main__":
    app = SignToTextApp()
    app.mainloop()