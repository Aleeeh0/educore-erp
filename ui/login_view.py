import customtkinter as ctk
from tkinter import messagebox
from services.auth_service import AuthService

class LoginView(ctk.CTk):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.auth_service = AuthService()

        self.title("EduCore ERP - Inicio de Sesión")
        self.geometry("420x460")
        self.resizable(False, False)

        card = ctk.CTkFrame(self, corner_radius=16)
        card.pack(expand=True, fill="both", padx=30, pady=30)

        ctk.CTkLabel(card, text="EduCore ERP", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(35, 5))
        ctk.CTkLabel(card, text="Sistema de Gestión Académica", text_color="gray").pack(pady=(0, 30))

        self.entry_user = ctk.CTkEntry(card, placeholder_text="Usuario (dba / director)", width=280, height=40)
        self.entry_user.pack(pady=10)

        self.entry_pass = ctk.CTkEntry(card, placeholder_text="Contraseña", show="*", width=280, height=40)
        self.entry_pass.pack(pady=10)
        self.entry_pass.bind("<Return>", lambda _: self._login())

        ctk.CTkButton(card, text="Iniciar Sesión", width=280, height=42, command=self._login).pack(pady=(25, 10))

    def _login(self):
        user = self.entry_user.get()
        pwd = self.entry_pass.get()
        try:
            sesion = self.auth_service.autenticar(user, pwd)
            if sesion:
                self.destroy()
                self.on_login_success(sesion)
            else:
                messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.")
        except Exception as e:
            messagebox.showerror("Error de sistema", f"No se pudo conectar con la base de datos:\n{e}")