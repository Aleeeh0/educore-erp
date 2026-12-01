import customtkinter as ctk
from tkinter import messagebox
from database.connection import DatabasePool
from services.auth_service import AuthService
from ui.login_view import LoginView
from ui.main_window import MainWindow

def ejecutar_flujo():
    def abrir_login():
        DatabasePool.reset_to_default()
        login = LoginView(on_login_success=abrir_sistema)
        login.mainloop()

    def abrir_sistema(sesion: dict):
        try:
            DatabasePool.switch_role(sesion["rol"])
            sesion["mysql_user"] = DatabasePool.get_active_mysql_user()
        except Exception as e:
            messagebox.showerror(
                "Error de Privilegios MySQL",
                f"No se pudo iniciar la sesión con el usuario de MySQL para el rol '{sesion['rol']}':\n\n{e}",
            )
            abrir_login()
            return

        ventana = MainWindow(sesion=sesion, on_logout=abrir_login)
        ventana.mainloop()

    abrir_login()

def iniciar_aplicacion():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    try:
        DatabasePool.initialize()
        AuthService().inicializar_usuarios_demo()
    except Exception as e:
        messagebox.showerror(
            "Error de Conexión",
            f"No se pudo conectar con MySQL 8.0.\nVerifica el servicio y tu archivo .env:\n\n{e}",
        )
        return

    ejecutar_flujo()

if __name__ == "__main__":
    iniciar_aplicacion()