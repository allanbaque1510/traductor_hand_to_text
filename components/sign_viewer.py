import customtkinter as ctk
from PIL import Image
import os
import json

class SignViewerFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Configuración de grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Diccionario de palabras compuestas (2 palabras = 1 seña)
        self.compound_words = {
            "buenos dias": "buenos_dias",
            "buenas tardes": "buenas_tardes",
            "buenas noches": "buenas_noches",
            "por favor": "por_favor",
        }
        
        # Palabras procesadas
        self.processed_words = []
        self.current_word_index = 0
        
        self.create_ui()
        
    def create_ui(self):
        # Contenedor principal
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Panel superior - Input
        self.create_input_panel(main_container)
        
        # Panel central - Visualización
        self.create_display_panel(main_container)
        
        # Panel inferior - Navegación
        self.create_navigation_panel(main_container)
    
    def create_input_panel(self, parent):
        """Panel de entrada de texto"""
        input_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=15, height=140)
        input_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        input_frame.grid_propagate(False)
        
        # Título
        title = ctk.CTkLabel(
            input_frame,
            text="VISOR DE SEÑAS",
            font=("Segoe UI", 16, "bold"),
            text_color="#10b981"
        )
        title.pack(pady=(15, 5))
        
        # Subtítulo
        subtitle = ctk.CTkLabel(
            input_frame,
            text="Ingresa una oración para ver las señas correspondientes",
            font=("Segoe UI", 11),
            text_color="#6b7280"
        )
        subtitle.pack(pady=(0, 15))
        
        # Input + Botón
        input_container = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_container.pack(fill="x", padx=20, pady=(0, 15))
        
        self.text_input = ctk.CTkEntry(
            input_container,
            placeholder_text="Ejemplo: Buenos dias, ¿cómo estás?",
            fg_color="#1a2332",
            border_color="#2d3748",
            text_color="white",
            font=("Segoe UI", 14),
            height=45
        )
        self.text_input.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.text_input.bind("<Return>", lambda e: self.process_text())
        
        process_btn = ctk.CTkButton(
            input_container,
            text="🔍 Mostrar Señas",
            fg_color="#10b981",
            hover_color="#059669",
            font=("Segoe UI", 13, "bold"),
            height=45,
            width=160,
            command=self.process_text
        )
        process_btn.pack(side="right")
    
    def create_display_panel(self, parent):
        """Panel principal de visualización"""
        display_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=15)
        display_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        display_frame.grid_rowconfigure(1, weight=1)
        display_frame.grid_columnconfigure(0, weight=1)
        
        # Indicador de palabra actual
        self.word_indicator = ctk.CTkLabel(
            display_frame,
            text="",
            font=("Segoe UI", 18, "bold"),
            text_color="white"
        )
        self.word_indicator.grid(row=0, column=0, pady=(20, 10))
        
        # Container para las imágenes
        self.image_container = ctk.CTkFrame(display_frame, fg_color="#0a0f1a", corner_radius=12)
        self.image_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.image_container.grid_rowconfigure(0, weight=1)
        self.image_container.grid_columnconfigure(0, weight=1)
        
        # Label para mostrar imágenes
        self.image_label = ctk.CTkLabel(
            self.image_container,
            text="👆 Ingresa una oración arriba para comenzar",
            font=("Segoe UI", 16),
            text_color="#6b7280"
        )
        self.image_label.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Info adicional
        self.info_label = ctk.CTkLabel(
            display_frame,
            text="",
            font=("Segoe UI", 11),
            text_color="#9ca3af"
        )
        self.info_label.grid(row=2, column=0, pady=(0, 15))
    
    def create_navigation_panel(self, parent):
        """Panel de navegación entre palabras"""
        nav_frame = ctk.CTkFrame(parent, fg_color="#151b26", corner_radius=15, height=80)
        nav_frame.grid(row=2, column=0, sticky="ew")
        nav_frame.grid_propagate(False)
        
        # Botón anterior
        self.prev_btn = ctk.CTkButton(
            nav_frame,
            text="◀ Anterior",
            fg_color="#374151",
            hover_color="#4b5563",
            font=("Segoe UI", 12, "bold"),
            width=140,
            height=50,
            state="disabled",
            command=self.prev_word
        )
        self.prev_btn.pack(side="left", padx=20, pady=15)
        
        # Indicador de posición
        self.position_label = ctk.CTkLabel(
            nav_frame,
            text="",
            font=("Segoe UI", 13, "bold"),
            text_color="#10b981"
        )
        self.position_label.pack(side="left", expand=True)
        
        # Botón siguiente
        self.next_btn = ctk.CTkButton(
            nav_frame,
            text="Siguiente ▶",
            fg_color="#374151",
            hover_color="#4b5563",
            font=("Segoe UI", 12, "bold"),
            width=140,
            height=50,
            state="disabled",
            command=self.next_word
        )
        self.next_btn.pack(side="right", padx=20, pady=15)
    
    def process_text(self):
        """Procesa el texto ingresado y encuentra las señas"""
        text = self.text_input.get().strip().lower()
        
        if not text:
            self.show_message("Por favor ingresa una oración", "warning")
            return
        
        # Limpiar puntuación
        import string
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Procesar palabras compuestas primero
        self.processed_words = []
        words = text.split()
        i = 0
        
        while i < len(words):
            # Verificar si las próximas 2 palabras forman una palabra compuesta
            if i + 1 < len(words):
                two_words = f"{words[i]} {words[i+1]}"
                if two_words in self.compound_words:
                    self.processed_words.append({
                        'text': two_words,
                        'type': 'compound',
                        'sign_key': self.compound_words[two_words]
                    })
                    i += 2
                    continue
            
            # Palabra individual
            self.processed_words.append({
                'text': words[i],
                'type': 'word',
                'sign_key': words[i]
            })
            i += 1
        
        if len(self.processed_words) == 0:
            self.show_message("No se encontraron palabras válidas", "warning")
            return
        
        # Mostrar primera palabra
        self.current_word_index = 0
        self.display_current_word()
        
        # Habilitar navegación
        self.update_navigation_buttons()
    
    def display_current_word(self):
        """Muestra la seña de la palabra actual"""
        if not self.processed_words or self.current_word_index >= len(self.processed_words):
            return
        
        word_data = self.processed_words[self.current_word_index]
        word_text = word_data['text']
        sign_key = word_data['sign_key']
        word_type = word_data['type']
        
        # Actualizar indicador
        self.word_indicator.configure(text=f'"{word_text.upper()}"')
        
        # Buscar la imagen de la seña
        sign_path = self.find_sign_image(sign_key)
        
        if sign_path:
            # La palabra/compuesta existe como seña completa
            self.display_sign_image(sign_path)
            if word_type == 'compound':
                self.info_label.configure(text="✓ Seña compuesta encontrada")
            else:
                self.info_label.configure(text="✓ Seña de palabra encontrada")
        else:
            # No existe la palabra, mostrar letras
            self.display_letters(word_text)
            self.info_label.configure(text=f"ℹ️ Deletreando: {len(word_text)} letras")
        
        # Actualizar posición
        self.position_label.configure(
            text=f"{self.current_word_index + 1} / {len(self.processed_words)}"
        )
    
    def find_sign_image(self, sign_key):
        """Busca la imagen de una seña en la carpeta de señas"""
        # Rutas posibles
        possible_paths = [
            f"señas/{sign_key}.png",
            f"señas/{sign_key}.jpg",
            f"señas/{sign_key}.jpeg",
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def display_sign_image(self, image_path):
        """Muestra una imagen de seña completa"""
        try:
            # Limpiar container
            for widget in self.image_container.winfo_children():
                widget.destroy()
            
            # Cargar y mostrar imagen
            img = Image.open(image_path)
            img.thumbnail((500, 400), Image.Resampling.LANCZOS)
            
            ctk_img = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(img.width, img.height)
            )
            
            label = ctk.CTkLabel(
                self.image_container,
                image=ctk_img,
                text=""
            )
            label.grid(row=0, column=0, pady=20)
            
        except Exception as e:
            print(f"Error cargando imagen: {e}")
            self.show_message("Error cargando la imagen", "error")
    
    def display_letters(self, word):
        """Muestra las letras individuales de una palabra"""
        # Limpiar container
        for widget in self.image_container.winfo_children():
            widget.destroy()
        
        # Frame scrollable para las letras
        scroll_frame = ctk.CTkScrollableFrame(
            self.image_container,
            fg_color="transparent",
            orientation="horizontal"
        )
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # ⭐ Procesar dígrafos (ch, rr, ll)
        letters = self.split_into_signs(word)
        
        # Mostrar cada letra/dígrafo
        for letter in letters:
            letter_path = self.find_sign_image(letter)
            
            letter_container = ctk.CTkFrame(scroll_frame, fg_color="#151b26", corner_radius=10)
            letter_container.pack(side="left", padx=5, pady=10)
            
            # Label de la letra/dígrafo
            letter_label = ctk.CTkLabel(
                letter_container,
                text=letter.upper(),
                font=("Segoe UI", 16, "bold"),
                text_color="#10b981"
            )
            letter_label.pack(pady=(10, 5))
            
            if letter_path:
                # Mostrar imagen de la letra
                try:
                    img = Image.open(letter_path)
                    img.thumbnail((150, 150), Image.Resampling.LANCZOS)
                    
                    ctk_img = ctk.CTkImage(
                        light_image=img,
                        dark_image=img,
                        size=(img.width, img.height)
                    )
                    
                    img_label = ctk.CTkLabel(
                        letter_container,
                        image=ctk_img,
                        text=""
                    )
                    img_label.pack(padx=10, pady=(0, 10))
                except:
                    # Si falla, mostrar placeholder
                    placeholder = ctk.CTkLabel(
                        letter_container,
                        text="?",
                        font=("Segoe UI", 48, "bold"),
                        text_color="#6b7280",
                        width=150,
                        height=150
                    )
                    placeholder.pack(padx=10, pady=(0, 10))
            else:
                # No hay imagen, mostrar placeholder
                placeholder = ctk.CTkLabel(
                    letter_container,
                    text="?",
                    font=("Segoe UI", 48, "bold"),
                    text_color="#6b7280",
                    width=150,
                    height=150
                )
                placeholder.pack(padx=10, pady=(0, 10))

    def split_into_signs(self, word):
        result = []
        i = 0
        word = word.lower()
        
        while i < len(word):
            if i + 1 < len(word):
                two_chars = word[i:i+2]
                
                if two_chars in ['ch', 'll', 'rr']:
                    result.append(two_chars)
                    i += 2
                    continue
            
            result.append(word[i])
            i += 1
        
        return result    


    def prev_word(self):
        """Ir a la palabra anterior"""
        if self.current_word_index > 0:
            self.current_word_index -= 1
            self.display_current_word()
            self.update_navigation_buttons()
    
    def next_word(self):
        """Ir a la siguiente palabra"""
        if self.current_word_index < len(self.processed_words) - 1:
            self.current_word_index += 1
            self.display_current_word()
            self.update_navigation_buttons()
    
    def update_navigation_buttons(self):
        """Actualiza el estado de los botones de navegación"""
        # Botón anterior
        if self.current_word_index > 0:
            self.prev_btn.configure(state="normal", fg_color="#10b981", hover_color="#059669")
        else:
            self.prev_btn.configure(state="disabled", fg_color="#374151")
        
        # Botón siguiente
        if self.current_word_index < len(self.processed_words) - 1:
            self.next_btn.configure(state="normal", fg_color="#10b981", hover_color="#059669")
        else:
            self.next_btn.configure(state="disabled", fg_color="#374151")
    
    def show_message(self, message, msg_type="info"):
        """Muestra un mensaje temporal"""
        from components.modal_dialog import show_error, show_info, show_warning
        
        if msg_type == "error":
            show_error(self, message)
        elif msg_type == "warning":
            show_warning(self, message)
        else:
            show_info(self, message)