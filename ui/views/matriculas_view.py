from datetime import date
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from services.matricula_service import MatriculaService
from services.estudiante_service import EstudianteService
from services.export_service import ExportService
from ui.theme import COLORS

class MatriculasView(ctk.CTkFrame):
    def __init__(self, master, sesion: dict):
        super().__init__(master, fg_color="transparent")
        self.sesion = sesion
        self.mat_service = MatriculaService()
        self.est_service = EstudianteService()
        self.datos_actuales = []
        self.mapa_estudiantes = {}
        self.mapa_clases = {}
        self.mat_id_seleccionado = None
        self._construir_ui()
        self._cargar_combos()
        self.cargar_tabla()

    def _construir_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=25, pady=(20, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Matrículas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            top, text="Exportar Excel", width=135,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self._exportar_excel,
        ).pack(side="right")

        self.entry_buscar = ctk.CTkEntry(top, placeholder_text="Buscar por estudiante, curso o periodo...", width=280)
        self.entry_buscar.pack(side="right", padx=12)
        self.entry_buscar.bind("<KeyRelease>", lambda _: self.cargar_tabla())

        # Formulario
        form_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        form_card.pack(fill="x", padx=25, pady=(0, 15))

        grid = ctk.CTkFrame(form_card, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=15)
        grid.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        ctk.CTkLabel(grid, text="Estudiante*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(row=0, column=0, sticky="w", padx=6, pady=(0, 4))
        self.combo_estudiante = ctk.CTkComboBox(grid, values=["Cargando..."], height=34, state="readonly")
        self.combo_estudiante.grid(row=1, column=0, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Clase / Sección*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(row=0, column=1, sticky="w", padx=6, pady=(0, 4))
        self.combo_clase = ctk.CTkComboBox(grid, values=["Cargando..."], height=34, state="readonly")
        self.combo_clase.grid(row=1, column=1, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Fecha (YYYY-MM-DD)*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(row=0, column=2, sticky="w", padx=6, pady=(0, 4))
        self.entry_fecha = ctk.CTkEntry(grid, height=34)
        self.entry_fecha.insert(0, date.today().isoformat())
        self.entry_fecha.grid(row=1, column=2, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Periodo*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(row=0, column=3, sticky="w", padx=6, pady=(0, 4))
        self.entry_periodo = ctk.CTkEntry(grid, height=34)
        self.entry_periodo.insert(0, "2026-Q3")
        self.entry_periodo.grid(row=1, column=3, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Estado", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(row=0, column=4, sticky="w", padx=6, pady=(0, 4))
        self.opt_estado = ctk.CTkOptionMenu(grid, values=["VIGENTE", "ANULADA"], height=34)
        self.opt_estado.set("VIGENTE")
        self.opt_estado.grid(row=1, column=4, sticky="ew", padx=6)

        # Botonera CRUD (4 botones exigidos)
        btn_bar = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=18, pady=(0, 15))

        ctk.CTkButton(
            btn_bar, text="Ingresar", width=115,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._crear,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Consultar", width=115,
            fg_color="#238636", hover_color="#2EA043",
            command=self.cargar_tabla,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Modificar", width=115,
            fg_color=COLORS["warning"], hover_color=COLORS["warning_hover"],
            command=self._modificar,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Eliminar", width=115,
            fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
            command=self._eliminar,
        ).pack(side="left", padx=(0, 10))

        self.lbl_seleccion = ctk.CTkLabel(btn_bar, text="Nueva matrícula", text_color=COLORS["text_muted"])
        self.lbl_seleccion.pack(side="left", padx=12)

        ctk.CTkButton(
            btn_bar, text="Limpiar", width=100,
            fg_color="#30363D", hover_color="#484F58",
            command=self._limpiar,
        ).pack(side="right")

        # Tabla
        table_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        table_card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        cols = ("mat_id", "mat_fecha", "estud_cod", "estudiante", "clase_id", "clase", "periodo", "estado")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", style="EduCore.Treeview")
        for col, texto, ancho, align in [
            ("mat_id", "ID", 55, "center"),
            ("mat_fecha", "Fecha", 100, "center"),
            ("estud_cod", "Cód. Est.", 85, "center"),
            ("estudiante", "Estudiante", 170, "w"),
            ("clase_id", "ID Cl.", 55, "center"),
            ("clase", "Curso / Sección", 260, "w"),
            ("periodo", "Periodo", 85, "center"),
            ("estado", "Estado", 85, "center"),
        ]:
            self.tree.heading(col, text=texto)
            self.tree.column(col, width=ancho, anchor=align)

        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=15)
        scroll.pack(side="right", fill="y", padx=(0, 15), pady=15)

        self.tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _cargar_combos(self):
        self.mapa_estudiantes.clear()
        opc_est = []
        for e in self.est_service.listar():
            et = f"{e.estud_cod} - {e.estud_pnom} {e.estud_pape}"
            self.mapa_estudiantes[et] = e.estud_cod
            opc_est.append(et)
        if not opc_est:
            opc_est = ["Sin estudiantes"]
        self.combo_estudiante.configure(values=opc_est)
        self.combo_estudiante.set(opc_est[0])

        self.mapa_clases.clear()
        opc_cl = []
        for c in self.mat_service.listar_clases_para_combo():
            self.mapa_clases[c["etiqueta"]] = c["clase_id"]
            opc_cl.append(c["etiqueta"])
        if not opc_cl:
            opc_cl = ["Sin clases"]
        self.combo_clase.configure(values=opc_cl)
        self.combo_clase.set(opc_cl[0])

    def cargar_tabla(self):
        try:
            self.datos_actuales = self.mat_service.listar(self.entry_buscar.get())
            for item in self.tree.get_children():
                self.tree.delete(item)
            for m in self.datos_actuales:
                self.tree.insert("", "end", values=(
                    m.mat_id, m.mat_fecha, m.estud_cod, m.estudiante_nombre,
                    m.clase_id, m.clase_detalle, m.periodo, m.estado
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar matrículas:\n{e}")

    def _al_seleccionar(self, _event):
        seleccion = self.tree.selection()
        if not seleccion:
            return
        vals = self.tree.item(seleccion[0], "values")
        self.mat_id_seleccionado = int(vals[0])
        self.lbl_seleccion.configure(text=f"Editando Matrícula #{self.mat_id_seleccionado}")

        self.entry_fecha.delete(0, "end")
        self.entry_fecha.insert(0, vals[1])
        self.entry_periodo.delete(0, "end")
        self.entry_periodo.insert(0, vals[6])
        self.opt_estado.set(vals[7])

        cod_est = int(vals[2])
        for et, cod in self.mapa_estudiantes.items():
            if cod == cod_est:
                self.combo_estudiante.set(et)
                break

        id_clase = int(vals[4])
        for et, cid in self.mapa_clases.items():
            if cid == id_clase:
                self.combo_clase.set(et)
                break

    def _obtener_fk(self):
        et_est = self.combo_estudiante.get()
        et_cl = self.combo_clase.get()
        if et_est not in self.mapa_estudiantes:
            raise ValueError("Registra al menos un estudiante antes de matricular.")
        if et_cl not in self.mapa_clases:
            raise ValueError("Registra al menos una clase antes de matricular.")
        return self.mapa_estudiantes[et_est], self.mapa_clases[et_cl]

    def _crear(self):
        if self.mat_id_seleccionado is not None:
            messagebox.showwarning("Aviso", "Presiona 'Limpiar' antes de ingresar una nueva matrícula.")
            return
        try:
            estud_cod, clase_id = self._obtener_fk()
            nuevo_id = self.mat_service.crear(
                estud_cod, clase_id, self.entry_fecha.get(), self.entry_periodo.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", f"Matrícula #{nuevo_id} registrada correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo ingresar matrícula:\n{e}")

    def _modificar(self):
        if self.mat_id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona primero una matrícula de la tabla.")
            return
        try:
            estud_cod, clase_id = self._obtener_fk()
            self.mat_service.modificar(
                self.mat_id_seleccionado, estud_cod, clase_id,
                self.entry_fecha.get(), self.entry_periodo.get(),
                self.opt_estado.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", f"Matrícula #{self.mat_id_seleccionado} actualizada.")
            self._limpiar()
            self.cargar_tabla()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar:\n{e}")

    def _eliminar(self):
        if self.mat_id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona la matrícula que deseas eliminar.")
            return
        if not messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar la matrícula #{self.mat_id_seleccionado}?"):
            return
        try:
            self.mat_service.eliminar(self.mat_id_seleccionado, self.sesion["username"])
            messagebox.showinfo("Éxito", f"Matrícula #{self.mat_id_seleccionado} eliminada.")
            self._limpiar()
            self.cargar_tabla()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def _limpiar(self):
        self.mat_id_seleccionado = None
        self.lbl_seleccion.configure(text="Nueva matrícula")
        self.entry_fecha.delete(0, "end")
        self.entry_fecha.insert(0, date.today().isoformat())
        self.entry_periodo.delete(0, "end")
        self.entry_periodo.insert(0, "2026-Q3")
        self.opt_estado.set("VIGENTE")
        self.tree.selection_remove(self.tree.selection())

    def _exportar_excel(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivo Excel", "*.xlsx")],
            initialfile="reporte_matriculas.xlsx",
            title="Guardar Reporte de Matrículas",
        )
        if not ruta:
            return
        try:
            filas = [
                (m.mat_id, m.mat_fecha, m.estud_cod, m.estudiante_nombre, m.clase_detalle, m.periodo, m.estado)
                for m in self.datos_actuales
            ]
            ExportService.exportar_excel(
                ruta, "Matrículas",
                ["ID", "Fecha", "Cód. Est.", "Estudiante", "Curso / Sección", "Periodo", "Estado"],
                filas,
            )
            messagebox.showinfo("Reporte Generado", f"Archivo guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar:\n{e}")