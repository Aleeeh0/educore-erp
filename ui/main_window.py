import customtkinter as ctk
from tkinter import messagebox
from config.settings import Settings
from ui.theme import COLORS, configurar_estilo_treeview
from ui.views.dashboard_view import DashboardView
from ui.views.estudiantes_view import EstudiantesView
from ui.views.matriculas_view import MatriculasView
from ui.views.admin_view import AdminView
from ui.views.academico_views import (
    EdificiosView,
    AulasView,
    EmpleadosView,
    ProfesoresView,
    FacultadesView,
    CursosView,
    ClasesView,
)


class MainWindow(ctk.CTk):
    def __init__(self, sesion: dict, on_logout):
        super().__init__()
        self.sesion = sesion
        self.on_logout = on_logout
        self.vista_actual = None
        self.botones_nav = {}

        self.title(f"{Settings.APP_NAME} — [{sesion['rol'].upper()}]")
        self.geometry("1280x760")
        self.minsize(1100, 660)
        self.configure(fg_color=COLORS["bg_main"])

        configurar_estilo_treeview()
        self._construir_layout()
        self.mostrar_vista("dashboard")

    def _construir_layout(self):
        # Sidebar izquierdo
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=COLORS["bg_sidebar"])
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar, text="EduCore ERP",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(pady=(22, 2))

        ctk.CTkLabel(
            sidebar, text="Gestión Universitaria",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"],
        ).pack(pady=(0, 14))

        # Tarjeta de usuario y sesión MySQL activa
        user_badge = ctk.CTkFrame(sidebar, fg_color=COLORS["bg_card"], corner_radius=10)
        user_badge.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkLabel(
            user_badge, text=self.sesion["username"],
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=12, pady=(8, 0))
        ctk.CTkLabel(
            user_badge, text=f"Rol: {self.sesion['rol'].upper()}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=COLORS["accent_hover"],
        ).pack(anchor="w", padx=12, pady=(1, 0))
        ctk.CTkLabel(
            user_badge, text=f"MySQL: {self.sesion.get('mysql_user', '')}",
            font=ctk.CTkFont(size=10),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", padx=12, pady=(1, 8))

        # Menú scrollable dinámico según RBAC
        nav_frame = ctk.CTkScrollableFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=6, pady=(0, 8))

        if self.sesion["rol"] == "dba":
            secciones = [
                ("GENERAL", [
                    ("dashboard", "  Dashboard"),
                ]),
                ("ACADEMICO", [
                    ("estudiantes", "  Estudiantes"),
                    ("matriculas", "  Matrículas"),
                    ("clases", "  Clases"),
                    ("cursos", "  Cursos"),
                    ("facultades", "  Facultades"),
                ]),
                ("PERSONAL Y CAMPUS", [
                    ("profesores", "  Profesores"),
                    ("empleados", "  Empleados"),
                    ("edificios", "  Edificios"),
                    ("aulas", "  Aulas"),
                ]),
                ("SEGURIDAD", [
                    ("admin", "  Administración DBA"),
                ]),
            ]
        else:
            # Rol Director: solo módulos autorizados por rúbrica
            secciones = [
                ("GENERAL", [
                    ("dashboard", "  Dashboard"),
                ]),
                ("GESTIÓN DIRECTOR", [
                    ("estudiantes", "  Estudiantes"),
                    ("clases", "  Clases"),
                    ("profesores", "  Profesores (Consulta)"),
                ]),
            ]

        for titulo_sec, items in secciones:
            ctk.CTkLabel(
                nav_frame,
                text=titulo_sec,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", padx=12, pady=(10, 3))

            for clave, texto in items:
                btn = ctk.CTkButton(
                    nav_frame,
                    text=texto,
                    anchor="w",
                    height=36,
                    corner_radius=8,
                    fg_color="transparent",
                    hover_color=COLORS["bg_card"],
                    font=ctk.CTkFont(size=13),
                    command=lambda c=clave: self.mostrar_vista(c),
                )
                btn.pack(fill="x", padx=6, pady=2)
                self.botones_nav[clave] = btn

        # Botón cerrar sesión fijo al fondo
        ctk.CTkButton(
            sidebar,
            text="Cerrar Sesión",
            height=38,
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            command=self._cerrar_sesion,
        ).pack(side="bottom", fill="x", padx=14, pady=16)

        # Área principal de contenido
        self.content_area = ctk.CTkFrame(self, fg_color=COLORS["bg_main"], corner_radius=0)
        self.content_area.pack(side="right", fill="both", expand=True)

    def mostrar_vista(self, clave: str):
        if self.vista_actual is not None:
            self.vista_actual.destroy()

        for k, btn in self.botones_nav.items():
            btn.configure(fg_color=COLORS["accent"] if k == clave else "transparent")

        vistas = {
            "dashboard": DashboardView,
            "estudiantes": EstudiantesView,
            "matriculas": MatriculasView,
            "clases": ClasesView,
            "cursos": CursosView,
            "facultades": FacultadesView,
            "profesores": ProfesoresView,
            "empleados": EmpleadosView,
            "edificios": EdificiosView,
            "aulas": AulasView,
            "admin": AdminView,
        }
        clase_vista = vistas[clave]
        self.vista_actual = clase_vista(self.content_area, self.sesion)
        self.vista_actual.pack(fill="both", expand=True)

    def _cerrar_sesion(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas salir de la sesión actual?"):
            self.destroy()
            self.on_logout()