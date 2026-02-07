import customtkinter as ctk
import cv2
import time
from PIL import Image
from datetime import datetime
from components.modal_dialog import  show_error, show_info, show_warning
from traductor import SignDetector
from capture import DataCapture
from components.live_translate import LiveTranslateFrame
from components.train_ai import TrainAIFrame
from components.sign_viewer import SignViewerFrame
import tkinter.messagebox as msg

ctk.set_appearance_mode("dark")

class SignToTextApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.overrideredirect(True)

        # Configurar para que aparezca en taskbar (Windows)
        GWL_EXSTYLE = -20
        WS_EX_APPWINDOW = 0x00040000
        WS_EX_TOOLWINDOW = 0x00000080

        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = style & ~WS_EX_TOOLWINDOW
            style = style | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            self.withdraw()
            self.after(10, self.deiconify)
        except:
            pass
                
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
        self.current_image = None
        
        # Lista para guardar referencias de botones del sidebar
        self.sidebar_buttons = []

        # Inicializar detector de señas
        self.load_neural_core()
        
        # Inicializar capturador de datos
        try:
            self.data_capture = DataCapture(hand_model_path="hand_landmarker.task")
        except Exception as e:
            show_error(self, f"Error cargando capturador: {e}")
            self.data_capture = None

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
        for F in (LiveTranslateFrame, TrainAIFrame, SignViewerFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LiveTranslateFrame")
        self.current_mode = "translate"  # "translate" o "train"

    def load_neural_core(self):
        """
        Sincroniza los pesos de la red neuronal sin cerrar la sesión.
        """
        try:
            # Re-inicializamos el objeto. Esto liberará la memoria vieja y cargará lo nuevo.
            self.sign_detector = SignDetector(
                model_path="modelo_lstm_trained.h5",
                encoder_path="etiquetas_encoder_trained.pkl",
                hand_model_path="hand_landmarker.task"
            )
            self.detector_ready = True
        except Exception as e:
            self.detector_ready = False
            show_error(self, f"FALLO EN LA SINCRONIZACIÓN: {e}")
            
    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        self.current_active_frame = frame
        if self.camera_active :
            self.toggle_camera()
        # Actualizar modo actual
        if page_name == "LiveTranslateFrame":
            self.current_mode = "translate"
        elif page_name == "TrainAIFrame":
            self.current_mode = "train"
        elif page_name == "SignViewerFrame":
            self.current_mode = "viewer"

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
        self.img_close = ctk.CTkImage(
            Image.open("icons/close.png"),
            size=(18, 18)
        )

        close_btn = ctk.CTkButton(
            self.header, 
            text="",
            image=self.img_close, 
            width=35, 
            height=35,
            fg_color="transparent", 
            hover_color="#ef4444",
            font=("Segoe UI", 14), 
            command=self.close_window,
            corner_radius=8
        )
        close_btn.pack(side="right", padx=2)
        
        self.img_maximizar = ctk.CTkImage(
            Image.open("icons/maximizar.png"),
            size=(15, 15)
        )

        maximize_btn = ctk.CTkButton(
            self.header, 
            text="",
            image=self.img_maximizar, 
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
        self.img_camera = ctk.CTkImage(
            Image.open("icons/camera.png"),
            size=(15, 15)
        )
        self.cam_btn = ctk.CTkButton(
            self.header,
            text="Camara Inactiva",
            image=self.img_camera,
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
        icon_label.icon_path = icon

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
        self.menu_sidebar_button("icons/signs.png", "SIGN\nVIEWER", "SignViewerFrame", active=False) 

    def toggle_camera(self):
        if self.current_mode == "viewer":
            show_warning(self,"La cámara no está disponible en el modo 'Sign Viewer'. Por favor, cambia a 'Live Translate' o 'Train AI' para usar la cámara.")
            return
        print(self.current_mode)
        if not self.camera_active:
            try:
                self.cap = cv2.VideoCapture(0)
                
                if not self.cap.isOpened():
                    raise RuntimeError("No se encontró ninguna cámara disponible")
                
                self.camera_active = True
                self.cam_btn.configure(
                    text="Camara Activa", 
                    fg_color="#10b981",
                    hover_color="#059669"
                )
                
                # Actualizar UI según el modo
                if self.current_mode == "translate":
                    active_frame = self.frames["LiveTranslateFrame"]
                    active_frame.det_status.configure(text="● ACTIVE", text_color="#10b981")
                    active_frame.live_badge.configure(text="🔴 REC", fg_color="#ef4444")
                elif self.current_mode == "train":
                    active_frame = self.frames["TrainAIFrame"]
                    active_frame.camera_indicator.configure(
                        text="● CAMARA ACTIVA", 
                        text_color="#10b981"
                    )
                
                self.update_video()
            except Exception as e:
                if self.cap:
                    self.cap.release()

                self.camera_active = False

                show_error(
                    self,
                    f"No se pudo activar la cámara\n\nDetalle: {str(e)}"
                )
        else:
            self.camera_active = False
            if self.cap: 
                self.cap.release()
            self.cam_btn.configure(
                text="Camara Inactiva", 
                fg_color="#374151",
                hover_color="#4b5563"
            )
            
            # Actualizar UI según el modo
            if self.current_mode == "translate":
                active_frame = self.frames["LiveTranslateFrame"]
                active_frame.live_badge.configure(text="⚫ OFFLINE", fg_color="#374151")
                active_frame.det_status.configure(text="● INACTIVO", text_color="#ef4444")
                active_frame.video_label.configure(
                    image="", 
                    text="Camara Inactiva\nClick en 'Camara Inactiva' para comenzar"
                )
                active_frame.tracking_label.place_forget()
            elif self.current_mode == "train":
                active_frame = self.frames["TrainAIFrame"]
                active_frame.camera_indicator.configure(
                    text="● CAMARA INACTIVA", 
                    text_color="#6b7280"
                )
                active_frame.video_label.configure(
                    image="",
                    text="Camara Inactiva\nClick en 'Camara Inactiva' para comenzar"
                )
                active_frame.tracking_label.place_forget()

    def update_video(self):
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                # Modo traducción
                if self.current_mode == "translate":
                    self._update_translate_mode(frame)
                
                # Modo entrenamiento
                elif self.current_mode == "train":
                    self._update_train_mode(frame)
                
            self.after(10, self.update_video)
    
    def _update_translate_mode(self, frame):
        """Actualiza el video en modo traducción"""
        start_time = time.time()
        frame_processed, pred, conf, hand = self.sign_detector.procesar_frame(frame)
        lat = int((time.time() - start_time) * 1000)
        
        active_frame = self.frames["LiveTranslateFrame"]
        active_frame.conf_val_label.configure(text=f"{int(conf * 100)}%")
        active_frame.conf_bar.set(conf)
        
        # Mostrar imagen
        img = Image.fromarray(cv2.cvtColor(frame_processed, cv2.COLOR_BGR2RGB))
        self.current_image = ctk.CTkImage(img, size=(640, 480))
        active_frame.video_label.configure(image=self.current_image, text="")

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
            
            if self.last_word != pred:
                self.last_word = pred
                self.current_sentence.append(pred)
                active_frame.update_sentence_text(self.current_sentence)
                active_frame.add_activity_message(
                    datetime.now().strftime("%H:%M AM"),
                    pred
                )
        else:
            if not self.current_sentence:
                active_frame.update_word_display("---")
    
    def _update_train_mode(self, frame):
        """Actualiza el video en modo entrenamiento"""
        active_frame = self.frames["TrainAIFrame"]
        
        # Si está capturando, procesar con el capturador
        if self.data_capture and self.data_capture.is_capturing:
            frame_processed, state, info = self.data_capture.process_frame(frame)
            
            # Actualizar progreso
            progress = self.data_capture.get_progress()
            active_frame.progress_bar.set(progress)
            
            # Actualizar estadísticas en tiempo real
            if state == "capturing" and 'sample' in info and 'frame' in info:
                active_frame.update_training_stats(
                    info['sample'], 
                    info['total_samples'],
                    info['frame'], 
                    info['total_frames']
                )
            
            # Actualizar tracking si hay info
            if state == "capturing" and 'hands_detected' in info:
                if info['hands_detected'] > 0:
                    active_frame.tracking_label.configure(
                        text=f"R. HAND: TRACKED ({info['hands_detected']} hands)",
                        fg_color="#10b981",
                        text_color="white"
                    )
                    active_frame.tracking_label.place(relx=0.5, rely=0.5, anchor="center")
                else:
                    active_frame.tracking_label.place_forget()
            
            # Si completó la captura
            if state == "completed":
                active_frame.stop_training()
        else:
            frame_processed = frame
        
        # Mostrar imagen
        img = Image.fromarray(cv2.cvtColor(frame_processed, cv2.COLOR_BGR2RGB))
        self.current_image = ctk.CTkImage(img, size=(640, 480))
        active_frame.video_label.configure(image=self.current_image, text="")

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
        if self.data_capture:
            self.data_capture.stop_capture()
        self.destroy()

if __name__ == "__main__":
    app = SignToTextApp()
    app.mainloop()