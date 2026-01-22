import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
from datetime import datetime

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
        
        # Colores del tema (basados en tu diseño)
        self.configure(fg_color="#081c1c")
        
        # Variables para mover la ventana
        self.offset_x = 0
        self.offset_y = 0
        
        # Variables
        self.camera_active = False
        self.cap = None
        self.current_sentence = ["Hello", "my", "name", "is", "Alex"]
        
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
        
        conf_value = ctk.CTkLabel(stats_frame, text="98%  ", 
                                 font=("Segoe UI", 11, "bold"), text_color="#26c6da")
        conf_value.pack(side="left")
        conf_value.bind('<Button-1>', self.start_move)
        conf_value.bind('<B1-Motion>', self.do_move)
        
        lat_label = ctk.CTkLabel(stats_frame, text="LATENCY  ", 
                                font=("Segoe UI", 9), text_color="#3d5a5a")
        lat_label.pack(side="left")
        lat_label.bind('<Button-1>', self.start_move)
        lat_label.bind('<B1-Motion>', self.do_move)
        
        lat_value = ctk.CTkLabel(stats_frame, text="12ms", 
                                font=("Segoe UI", 11, "bold"), text_color="#26c6da")
        lat_value.pack(side="left")
        lat_value.bind('<Button-1>', self.start_move)
        lat_value.bind('<B1-Motion>', self.do_move)
        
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
        
        self.cam_btn = ctk.CTkButton(self.header, text="📹 Camera Active",
                                    fg_color="#00bcd4", text_color="#081c1c",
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
        live_badge = ctk.CTkLabel(self.video_container, text="🔴 LIVE STREAM",
                                 font=("Segoe UI", 10, "bold"), text_color="white",
                                 fg_color="#dc2626", corner_radius=8,
                                 width=130, height=30)
        live_badge.place(x=15, y=15)
        
        # Label del video
        self.video_label = ctk.CTkLabel(self.video_container, text="",
                                       fg_color="#1a1a1a")
        self.video_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tracking label
        self.tracking_label = ctk.CTkLabel(self.video_container, 
                                          text="TRACKING: LEFT_HAND",
                                          font=("Segoe UI", 9, "bold"),
                                          fg_color="#00bcd4", text_color="#081c1c",
                                          corner_radius=6, width=150, height=25)
        
        # Panel de texto reconocido
        self.rec_box = ctk.CTkFrame(self.main_feed, fg_color="#0d2b2b",
                                   corner_radius=20, height=120)
        self.rec_box.pack(fill="x", pady=(15, 0))
        
        ctk.CTkLabel(self.rec_box, text="RECOGNIZED SIGN",
                    font=("Segoe UI", 11), text_color="#3d5a5a").pack(pady=(10, 0))
        
        self.word_display = ctk.CTkLabel(self.rec_box, text="HELLO  ✔",
                                        font=("Segoe UI", 42, "bold"),
                                        text_color="white")
        self.word_display.pack(pady=5)
        
        # Barra de oración
        self.sentence_bar = ctk.CTkFrame(self.main_feed, fg_color="#0a2525",
                                        corner_radius=15, height=50)
        self.sentence_bar.pack(fill="x", pady=(15, 0))
        
        # Frame para las palabras
        words_frame = ctk.CTkFrame(self.sentence_bar, fg_color="transparent")
        words_frame.pack(side="left", fill="x", expand=True, padx=10)
        
        for i, word in enumerate(self.current_sentence):
            word_color = "#00bcd4" if word == "Alex" else "#1a3d3d"
            word_btn = ctk.CTkLabel(words_frame, text=word,
                                   font=("Segoe UI", 12),
                                   fg_color=word_color, text_color="white",
                                   corner_radius=8, width=60, height=30)
            word_btn.pack(side="left", padx=3, pady=10)
        
        clear_btn = ctk.CTkButton(self.sentence_bar, text="Clear", width=70,
                                 fg_color="transparent", text_color="#3d5a5a",
                                 corner_radius=10, hover_color="#1a3d3d")
        clear_btn.pack(side="right", padx=5, pady=10)
        
        copy_btn = ctk.CTkButton(self.sentence_bar, text="📋 Copy", width=80,
                                fg_color="#00bcd4", text_color="#081c1c",
                                corner_radius=10, hover_color="#26c6da",
                                font=("Segoe UI", 11, "bold"))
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
        
        # Mensajes de actividad
        messages = [
            ("14:20 PM", "How are you doing today?"),
            ("14:22 PM", "I am fine, thank you."),
            ("14:25 PM", "Where is the nearest cafe?")
        ]
        
        for time, msg in messages:
            msg_frame = ctk.CTkFrame(self.act_box, fg_color="#0d2b2b",
                                    corner_radius=12, height=55)
            msg_frame.pack(fill="x", padx=15, pady=3)
            
            time_label = ctk.CTkLabel(msg_frame, text=time,
                                     font=("Segoe UI", 9),
                                     text_color="#3d5a5a")
            time_label.pack(anchor="w", padx=12, pady=(8, 0))
            
            msg_label = ctk.CTkLabel(msg_frame, text=msg,
                                    font=("Segoe UI", 10),
                                    text_color="white", anchor="w")
            msg_label.pack(anchor="w", padx=12, pady=(0, 8))
        
        # Search box
        search_frame = ctk.CTkFrame(self.act_box, fg_color="#0d2b2b",
                                   corner_radius=12, height=45)
        search_frame.pack(fill="x", padx=15, pady=(10, 15))
        
        search_icon = ctk.CTkLabel(search_frame, text="🔍",
                                  font=("Segoe UI", 14))
        search_icon.pack(side="left", padx=(12, 5))
        
        search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search signs...",
                                   fg_color="transparent", border_width=0,
                                   text_color="white")
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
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
            ("👋", "PLEASE", "🙏", "THANK YOU"),
            ("🤝", "MEET", "❓", "WHAT")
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
            self.cam_btn.configure(text="📹 Camera Active", fg_color="#00bcd4")
            self.update_video()
        else:
            self.camera_active = False
            # Cancelar el proceso after si existe
            if hasattr(self, '_after_id') and self._after_id:
                self.after_cancel(self._after_id)
                self._after_id = None
            
            if self.cap:
                self.cap.release()
                self.cap = None
            
            self.cam_btn.configure(text="📹 Camera Inactive", fg_color="#1a3d3d")
            
            # Limpiar imagen y resetear label de forma segura
            self.current_img_tk = None 
            # Usamos un píxel transparente o simplemente None para evitar el TclError
            self.video_label.configure(image="", text="Camera Off")
            self.tracking_label.place_forget()
    
    def update_video(self):
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                h, w, _ = frame.shape
                
                # Rectángulo de tracking (Cyan)
                cv2.rectangle(frame, (w//4, h//4), (3*w//4, 3*h//4), (218, 198, 38), 3)
                
                # Conversión de imagen
                img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(img_rgb)
                
                # Crear y anclar referencia
                self.current_img_tk = ctk.CTkImage(light_image=img_pil, 
                                                  dark_image=img_pil, 
                                                  size=(580, 420))
                
                # Actualizar el label. Solo pasamos la imagen.
                self.video_label.configure(image=self.current_img_tk)
                
                # SOLUCIÓN AL ERROR winfo_mapped:
                # Usamos winfo_ismapped() que es el estándar de Tkinter para widgets
                try:
                    if not self.tracking_label.winfo_ismapped():
                        self.tracking_label.place(relx=0.5, rely=0.5, anchor="center")
                except AttributeError:
                    # Si falla, simplemente forzamos el place
                    self.tracking_label.place(relx=0.5, rely=0.5, anchor="center")
            
            # Agendamos el siguiente frame y guardamos el ID
            self._after_id = self.after(10, self.update_video)


    
    def start_move(self, event):
        self.offset_x = event.x
        self.offset_y = event.y
    
    def do_move(self, event):
        x = self.winfo_x() + event.x - self.offset_x
        y = self.winfo_y() + event.y - self.offset_y
        self.geometry(f"+{x}+{y}")
    
    def minimize_window(self):
        self.overrideredirect(False)
        # 2. Minimizamos la ventana
        self.iconify()
        # 3. Registramos un evento para que cuando la ventana vuelva a estar activa, 
        # se vuelva a poner el modo sin bordes.
        self.bind("<Map>", self.on_deiconify)

    def on_deiconify(self, event):
        # Este método se activa cuando restauras la ventana desde la barra de tareas
        self.overrideredirect(True)
        # Desvinculamos el evento para que no se repita innecesariamente
        self.unbind("<Map>")
        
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