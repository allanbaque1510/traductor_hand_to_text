import customtkinter as ctk

class ModalDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, message, error_type="error"):
        super().__init__(parent)

        self.parent = parent
        self.WIDTH = 440
        self.HEIGHT = 200
        

        # Configurar colores según tipo
        self.colors = {
            "error": {"icon": "⚠", "color": "#ef4444"},
            "warning": {"icon": "⚠", "color": "#f59e0b"},
            "info": {"icon": "ℹ", "color": "#3b82f6"}
        }


        # Quitar barra del sistema
        self.overrideredirect(True)

        # Centrar en pantalla
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.WIDTH // 2)
        y = (self.winfo_screenheight() // 2) - (self.HEIGHT // 2)
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")

        # ⭐ NO usar transient() - esto hace que siga a la ventana padre
        # ⭐ Solo topmost y grab
        self.attributes('-topmost', True)
        self.grab_set()
        self.focus_force()

        # Fondo principal
        self.configure(fg_color="#151b26")

        # ───────── BARRA SUPERIOR ─────────
        self.title_bar = ctk.CTkFrame(
            self,
            height=45,
            fg_color="#0a0f1a",
            corner_radius=0
        )
        self.title_bar.pack(fill="x", side="top")
        self.title_bar.pack_propagate(False)

        # Hacer arrastrable
        self.title_bar.bind("<ButtonPress-1>", self._start_move)
        self.title_bar.bind("<B1-Motion>", self._do_move)

        # Título
        title_label = ctk.CTkLabel(
            self.title_bar,
            text=title,
            font=("Segoe UI", 13, "bold"),
            text_color="white",
            anchor="w"
        )
        title_label.pack(side="left", padx=18)
        title_label.bind("<ButtonPress-1>", self._start_move)
        title_label.bind("<B1-Motion>", self._do_move)

        # Botón cerrar
        close_btn = ctk.CTkButton(
            self.title_bar,
            text="✕",
            width=35,
            height=35,
            fg_color="transparent",
            hover_color="#374151",
            text_color="#9ca3af",
            font=("Segoe UI", 14),
            corner_radius=6,
            command=self._close
        )
        close_btn.pack(side="right", padx=5)

        # ───────── CONTENIDO ─────────
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(expand=True, fill="both", padx=25, pady=15)

        # Contenedor horizontal: icono + mensaje
        content = ctk.CTkFrame(body, fg_color="transparent")
        content.pack(expand=True, fill="both")

        # Icono
        icon_label = ctk.CTkLabel(
            content,
            text=self.colors[error_type]["icon"],
            font=("Segoe UI", 32),
            text_color=self.colors[error_type]["color"],
            width=50
        )
        icon_label.pack(side="left", padx=(10, 15))

        # Mensaje
        message_label = ctk.CTkLabel(
            content,
            text=message,
            wraplength=320,
            justify="left",
            anchor="w",
            font=("Segoe UI", 12, "bold"),  
            text_color="#e5e7eb"
        )
        message_label.pack(side="left", fill="both", expand=True)

        # Botón de aceptar
        button_frame = ctk.CTkFrame(body, fg_color="transparent", height=50)
        button_frame.pack(fill="x", side="bottom", pady=(10, 0))
        button_frame.pack_propagate(False)

        accept_btn = ctk.CTkButton(
            button_frame,
            text="Aceptar",
            width=120,
            height=38,
            fg_color="#1a2332",
            hover_color="#0f1419",
            text_color="white",
            font=("Segoe UI", 12, "bold"),
            corner_radius=8,
            border_width=1,
            border_color="#374151",
            command=self._close
        )
        accept_btn.pack(side="right")

        # Bind ESC para cerrar
        self.bind("<Escape>", lambda e: self._close())

    def _close(self):
        self.grab_release()
        self.destroy()

    def _start_move(self, event):
        self._x = event.x
        self._y = event.y

    def _do_move(self, event):
        x = self.winfo_pointerx() - self._x
        y = self.winfo_pointery() - self._y
        self.geometry(f"+{x}+{y}")


# ═══════════════════════════════════════════════════════════
#  FUNCIONES AUXILIARES
# ═══════════════════════════════════════════════════════════

def show_error(parent, message, title="Error"):
    ModalDialog(parent, title, message, error_type="error")

def show_warning(parent, message, title="Advertencia"):
    ModalDialog(parent, title, message, error_type="warning")

def show_info(parent, message, title="Información"):
    ModalDialog(parent, title, message, error_type="info")