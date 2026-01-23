import customtkinter as ctk
import cv2
import time
from PIL import Image
from datetime import datetime
from traductor import SignDetector
from components.live_translate import LiveTranslateFrame
from components.train_ai import TrainAIFrame

ctk.set_appearance_mode("dark")

class SignToTextApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.overrideredirect(True)
        
        # Ventana
        window_width, window_height = 1200, 800
        x = (self.winfo_screenwidth() - window_width) // 2
        y = (self.winfo_screenheight() - window_height) // 2
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.configure(fg_color="#0a0f1a")
        
        self.camera_active = False
        self.cap = None
        self.current_sentence = []
        self.detector_ready = False
        self.last_word = None
        
        # Lista para guardar referencias de botones del sidebar
        self.sidebar_buttons = []

        try:
            self.sign_detector = SignDetector(
                model_path="modelo_lstm_1.h5",
                encoder_path="etiquetas_encoder.pkl",
                hand_model_path="hand_landmarker.task"
            )
            self.detector_ready = True
        except Exception as e:
            print(f"Error: {e}")

        # Grid principal
        self.grid_columnconfigure(0, weight=0)  # Sidebar
        self.grid_columnconfigure(1, weight=1)  # Contenedor dinámico
        self.grid_rowconfigure(1, weight=1)

        self.create_header()
        self.create_sidebar()

        # CONTENEDOR DE PESTAÑAS
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=1, column=1, padx=20, pady=20, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (LiveTranslateFrame, TrainAIFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LiveTranslateFrame")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        self.current_active_frame = frame

    def create_header(self):
        # Barra de título personalizada
        self.header = ctk.CTkFrame(self, fg_color="#0a0f1a", height=70, corner_radius=0)
        self.header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20)
        
        # Hacer que la ventana se pueda arrastrar
        self.header.bind('<Button-1>', self.start_move)
        self.header.bind('<B1-Motion>', self.do_move)
        
        # Logo y título
        title_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        title_frame.pack(side="left", pady=15)
        title_frame.bind('<Button-1>', self.start_move)
        title_frame.bind('<B1-Motion>', self.do_move)
        
        ctk.CTkLabel(
            title_frame, 
            text="Live ", 
            font=("Segoe UI", 20, "bold"), 
            text_color="white"
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_frame, 
            text="Translate", 
            font=("Segoe UI", 20, "bold"), 
            text_color="#10b981"
        ).pack(side="left")
        
        # Subtítulo
        subtitle = ctk.CTkLabel(
            self.header, 
            text="UTILITY INTERFACE V4.2", 
            font=("Segoe UI", 9), 
            text_color="#4a5568"
        )
        subtitle.pack(side="left", pady=(22, 15), padx=(10, 0))
        subtitle.bind('<Button-1>', self.start_move)
        subtitle.bind('<B1-Motion>', self.do_move)
        
        # Botones de control
        close_btn = ctk.CTkButton(
            self.header, 
            text="✕", 
            width=35, 
            height=35,
            fg_color="transparent", 
            hover_color="#ef4444",
            font=("Segoe UI", 14), 
            command=self.close_window,
            corner_radius=8
        )
        close_btn.pack(side="right", padx=2)
        
        maximize_btn = ctk.CTkButton(
            self.header, 
            text="□", 
            width=35, 
            height=35,
            fg_color="transparent", 
            hover_color="#374151",
            font=("Segoe UI", 14), 
            command=self.maximize_window,
            corner_radius=8
        )
        maximize_btn.pack(side="right", padx=2)
        
        # Botón de cámara
        self.cam_btn = ctk.CTkButton(
            self.header,
            text="📹 Camera Inactive",
            fg_color="#374151",
            hover_color="#4b5563",
            text_color="white",
            font=("Segoe UI", 11, "bold"),
            corner_radius=20,
            height=35,
            width=170,
            command=self.toggle_camera
        )
        self.cam_btn.pack(side="right", padx=10)
        
    def tint_icon(self, icon_path, color):
        img = Image.open(icon_path).convert("RGBA")
        r, g, b = color

        pixels = img.load()
        for y in range(img.height):
            for x in range(img.width):
                pr, pg, pb, pa = pixels[x, y]
                if pa > 0:
                    pixels[x, y] = (r, g, b, pa)

        return img
    
    def menu_sidebar_button(self, icon, text, frame_name, active=False):
        PRIMARY = "#10b981"
        ACTIVE_BAR = "#34f5c5"
        BG = "#1a2332"
        INACTIVE_COLOR = "#6b7280"

        live_card = ctk.CTkFrame(
            self.sidebar,
            fg_color=BG if active else "#1a2332",
            corner_radius=0,
            width=70,
            height=80
        )
        live_card.pack(pady=(0, 1))
        live_card.pack_propagate(False)

        # Barra izquierda (indicador)
        indicator = ctk.CTkFrame(
            live_card,
            width=4,
            fg_color=ACTIVE_BAR if active else "#1a2332",
            corner_radius=0
        )
        indicator.pack(side="left", fill="y")

        # Contenedor del contenido
        content = ctk.CTkFrame(
            live_card,
            fg_color="transparent"
        )
        content.pack(expand=True, fill="both")

        # Icono con color dinámico
        icon_color = (16, 185, 129) if active else (107, 114, 128)
        live_icon = ctk.CTkImage(
            self.tint_icon(icon, icon_color),
            size=(28, 28)
        )

        icon_label = ctk.CTkLabel(
            content,
            image=live_icon,
            text=""
        )
        icon_label.pack(expand=True)
        icon_label.icon_path = icon  # Guardar ruta para regenerar

        # Texto con color dinámico
        text_label = ctk.CTkLabel(
            content,
            text=text,
            font=("Segoe UI", 10, "bold"),
            text_color=PRIMARY if active else INACTIVE_COLOR,
            justify="center"
        )
        text_label.pack(pady=(0, 8), padx=5)

        # Click handler
        def on_click(_):
            self.set_active_sidebar(live_card, indicator, icon_label, text_label, icon, frame_name)
            self.show_frame(frame_name)

        for widget in (live_card, content, icon_label, text_label):
            widget.bind("<Button-1>", on_click)
            widget.configure(cursor="hand2")

        # Guardar referencias
        button_data = {
            'card': live_card,
            'indicator': indicator,
            'icon_label': icon_label,
            'text_label': text_label,
            'icon_path': icon
        }
        self.sidebar_buttons.append(button_data)

        return live_card, indicator

    def set_active_sidebar(self, active_card, active_indicator, active_icon_label, active_text_label, icon_path, frame_name):
        PRIMARY = "#10b981"
        ACTIVE_BAR = "#34f5c5"
        INACTIVE_COLOR = "#6b7280"
        
        # Desactivar todos los botones
        for button_data in self.sidebar_buttons:
            button_data['indicator'].configure(fg_color="#1a2332")
            button_data['card'].configure(fg_color="#1a2332")
            button_data['text_label'].configure(text_color=INACTIVE_COLOR)
            
            # Cambiar icono a color inactivo
            inactive_icon = ctk.CTkImage(
                self.tint_icon(button_data['icon_path'], (107, 114, 128)),
                size=(28, 28)
            )
            button_data['icon_label'].configure(image=inactive_icon)

        # Activar el botón seleccionado
        active_indicator.configure(fg_color=ACTIVE_BAR)
        active_card.configure(fg_color="#1a2332")
        active_text_label.configure(text_color=PRIMARY)
        
        # Cambiar icono a color activo
        active_icon = ctk.CTkImage(
            self.tint_icon(icon_path, (16, 185, 129)),
            size=(28, 28)
        )
        active_icon_label.configure(image=active_icon)

    def create_sidebar(self):
        # Sidebar vertical con iconos
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color="#0f1419",
            corner_radius=0,
            width=60
        )
        self.sidebar.grid(row=1, column=0, padx=0, pady=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Botones del sidebar
        self.menu_sidebar_button("icons/translate.png", "LIVE\nTRANSLATE", "LiveTranslateFrame", active=True)
        self.menu_sidebar_button("icons/model_training.png", "TRAIN AI", "TrainAIFrame", active=False)

    def toggle_camera(self):
        active_frame = self.frames["LiveTranslateFrame"]
        if not self.camera_active:
            self.camera_active = True
            self.cap = cv2.VideoCapture(0)
            self.cam_btn.configure(
                text="📹 Camera Active", 
                fg_color="#10b981",
                hover_color="#059669"
            )
            active_frame.det_status.configure(text="● ACTIVE", text_color="#10b981")
            active_frame.live_badge.configure(text="🔴 LIVE FEED", fg_color="#ef4444")
            self.update_video()
        else:
            self.camera_active = False
            if self.cap: 
                self.cap.release()
            self.cam_btn.configure(
                text="📹 Camera Inactive", 
                fg_color="#374151",
                hover_color="#4b5563"
            )
            active_frame.live_badge.configure(text="⚫ OFFLINE", fg_color="#374151")
            active_frame.det_status.configure(text="● INACTIVE", text_color="#ef4444")
            active_frame.video_label.configure(
                image="", 
                text="Camera Inactive\nClick 'Camera Inactive' to start"
            )
            active_frame.tracking_label.place_forget()

    def update_video(self):
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                start_time = time.time()
                frame_processed, pred, conf, hand = self.sign_detector.procesar_frame(frame)
                lat = int((time.time() - start_time) * 1000)
                
                # Actualizar Frame Activo
                active_frame = self.frames["LiveTranslateFrame"]
                active_frame.conf_val_label.configure(text=f"{int(conf * 100)}%")
                active_frame.conf_bar.set(conf)
                
                # Imagen
                img = Image.fromarray(cv2.cvtColor(frame_processed, cv2.COLOR_BGR2RGB))
                ctk_img = ctk.CTkImage(img, size=(640, 480))
                active_frame.video_label.configure(image=ctk_img, text="")

                # Tracking
                if hand:
                    active_frame.tracking_label.configure(
                        text="R. HAND: TRACKED", 
                        fg_color="#10b981", 
                        text_color="white"
                    )
                    active_frame.tracking_label.place(relx=0.5, rely=0.45, anchor="center")
                else:
                    active_frame.tracking_label.place_forget()

                # Predicción
                if pred and pred != "":
                    active_frame.update_word_display(pred)
                    
                    # Agregar a la oración solo si es una palabra nueva
                    if self.last_word != pred:
                        self.last_word = pred
                        self.current_sentence.append(pred)
                        
                        # Actualizar texto de la oración
                        active_frame.update_sentence_text(self.current_sentence)
                        
                        # Agregar a actividad
                        active_frame.add_activity_message(
                            datetime.now().strftime("%H:%M AM"),
                            pred
                        )
                else:
                    if not self.current_sentence:
                        active_frame.update_word_display("---")

            self.after(10, self.update_video)

    def clear_sentence(self):
        """Limpia la oración actual"""
        self.current_sentence.clear()
        self.last_word = None
        active_frame = self.frames["LiveTranslateFrame"]
        active_frame.update_sentence_text([])
        active_frame.update_word_display("---")

    def copy_sentence(self):
        """Copia la oración al portapapeles"""
        sentence = " ".join(self.current_sentence)
        self.clipboard_clear()
        self.clipboard_append(sentence)
        print(f"Copiado: {sentence}")

    def maximize_window(self):
        if self.state() == 'normal':
            self.state('zoomed')
        else:
            self.state('normal')

    def start_move(self, event): 
        self.offset_x, self.offset_y = event.x, event.y
        
    def do_move(self, event): 
        self.geometry(f"+{self.winfo_x() + event.x - self.offset_x}+{self.winfo_y() + event.y - self.offset_y}")
        
    def close_window(self):
        if self.cap: 
            self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = SignToTextApp()
    app.mainloop()