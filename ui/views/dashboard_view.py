import customtkinter as ctk
from tkinter import ttk, messagebox
from services.matricula_service import MatriculaService
from repositories.auditoria_repo import AuditoriaRepository
from ui.theme import COLORS

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, sesion: dict):
        super().__init__(master, fg_color="transparent")
        self.sesion = sesion
        self.mat_service = MatriculaService()
        self.auditoria_repo = AuditoriaRepository()
        self._construir_ui()
        self.cargar_datos()

    def _construir_ui(self):
        # Encabezado
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(20, 15))

        ctk.CTkLabel(
            header,
            text=f"Panel de Control — Bienvenido, {self.sesion['username'].upper()}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Actualizar Métricas",
            width=150,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.cargar_datos,
        ).pack(side="right")

        # Contenedor de 4 tarjetas KPI
        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=25, pady=(0, 20))
        kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        self.lbl_estudiantes = self._crear_tarjeta_kpi(kpi_frame, 0, "Estudiantes Activos", "#1F6FEB")
        self.lbl_matriculas = self._crear_tarjeta_kpi(kpi_frame, 1, "Matrículas Vigentes", "#238636")
        self.lbl_mes = self._crear_tarjeta_kpi(kpi_frame, 2, "Matrículas del Mes", "#9E6A03")
        self.lbl_eventos = self._crear_tarjeta_kpi(kpi_frame, 3, "Eventos Auditados", "#8957E5")

        # Sección de actividad reciente
        actividad_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        actividad_card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        ctk.CTkLabel(
            actividad_card,
            text="Actividad Reciente del Sistema",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=18, pady=(15, 10))

        table_container = ctk.CTkFrame(actividad_card, fg_color="transparent")
        table_container.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        cols = ("fecha", "usuario", "accion", "tabla", "detalle")
        self.tree = ttk.Treeview(table_container, columns=cols, show="headings", style="EduCore.Treeview")
        self.tree.heading("fecha", text="Fecha y Hora")
        self.tree.heading("usuario", text="Usuario")
        self.tree.heading("accion", text="Acción")
        self.tree.heading("tabla", text="Módulo / Tabla")
        self.tree.heading("detalle", text="Detalle")

        self.tree.column("fecha", width=150, anchor="center")
        self.tree.column("usuario", width=110, anchor="center")
        self.tree.column("accion", width=120, anchor="center")
        self.tree.column("tabla", width=130, anchor="center")
        self.tree.column("detalle", width=360, anchor="w")

        scroll = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def _crear_tarjeta_kpi(self, parent, col: int, titulo: str, color_borde: str):
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12, border_width=2, border_color=color_borde)
        card.grid(row=0, column=col, padx=8, sticky="nsew")

        ctk.CTkLabel(card, text=titulo, font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(16, 4))
        valor_lbl = ctk.CTkLabel(card, text="0", font=ctk.CTkFont(size=32, weight="bold"), text_color=COLORS["text_primary"])
        valor_lbl.pack(anchor="w", padx=16, pady=(0, 16))
        return valor_lbl

    def cargar_datos(self):
        try:
            metricas = self.mat_service.obtener_metricas()
            self.lbl_estudiantes.configure(text=str(metricas["estudiantes_activos"]))
            self.lbl_matriculas.configure(text=str(metricas["matriculas_vigentes"]))
            self.lbl_mes.configure(text=str(metricas["matriculas_mes"]))
            self.lbl_eventos.configure(text=str(metricas["total_eventos"]))

            for item in self.tree.get_children():
                self.tree.delete(item)

            for row in self.auditoria_repo.listar_ultimos(15):
                self.tree.insert("", "end", values=(
                    str(row["fecha"]),
                    row["username"],
                    row["accion"],
                    row["tabla_afectada"],
                    row["detalle"],
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las métricas:\n{e}")