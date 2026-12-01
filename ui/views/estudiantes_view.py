import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from services.estudiante_service import EstudianteService
from services.export_service import ExportService
from ui.theme import COLORS

class EstudiantesView(ctk.CTkFrame):
    def __init__(self, master, sesion: dict):
        super().__init__(master, fg_color="transparent")
        self.sesion = sesion
        self.es_dba = sesion["rol"] == "dba"
        self.service = EstudianteService()
        self.datos_actuales = []
        self.modo_edicion = False
        self._construir_ui()
        self.cargar_tabla()

    def _construir_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=25, pady=(20, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Estudiantes",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            top, text="Exportar Excel", width=135,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self._exportar_excel,
        ).pack(side="right")

        self.entry_buscar = ctk.CTkEntry(top, placeholder_text="Buscar por código, nombre o apellido...", width=280)
        self.entry_buscar.pack(side="right", padx=12)
        self.entry_buscar.bind("<KeyRelease>", lambda _: self.cargar_tabla())

        # Formulario
        form_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        form_card.pack(fill="x", padx=25, pady=(0, 15))

        grid = ctk.CTkFrame(form_card, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=15)
        grid.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        self.entry_cod = self._campo(grid, 0, "Código (PK)*", "Ej. 2026010")
        self.entry_pnom = self._campo(grid, 1, "Primer Nombre*", "Ej. Carlos")
        self.entry_pape = self._campo(grid, 2, "Primer Apellido*", "Ej. Martínez")
        self.entry_cel = self._campo(grid, 3, "Celular*", "Ej. 9988-7766")
        self.entry_correo = self._campo(grid, 4, "Correo Electrónico", "ejemplo@usap.edu")

        # Botonera CRUD (4 botones exigidos)
        btn_bar = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=18, pady=(0, 15))

        ctk.CTkButton(
            btn_bar, text="Ingresar", width=115,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._registrar,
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

        self.btn_eliminar = ctk.CTkButton(
            btn_bar, text="Eliminar", width=115,
            fg_color=COLORS["danger"] if self.es_dba else "#3A3F47",
            hover_color=COLORS["danger_hover"],
            state="normal" if self.es_dba else "disabled",
            command=self._eliminar,
        )
        self.btn_eliminar.pack(side="left", padx=(0, 10))

        if not self.es_dba:
            ctk.CTkLabel(
                btn_bar,
                text="Permiso Director: Crear, Consultar y Modificar (Eliminar restringido)",
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_muted"],
            ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_bar, text="Limpiar", width=100,
            fg_color="#30363D", hover_color="#484F58",
            command=self._limpiar,
        ).pack(side="right")

        # Tabla
        table_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        table_card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        cols = ("estud_cod", "estud_pnom", "estud_pape", "estud_cel", "estud_correo", "estado")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", style="EduCore.Treeview")
        for col, texto, ancho, align in [
            ("estud_cod", "Código", 100, "center"),
            ("estud_pnom", "Primer Nombre", 160, "w"),
            ("estud_pape", "Primer Apellido", 160, "w"),
            ("estud_cel", "Celular", 130, "center"),
            ("estud_correo", "Correo Electrónico", 230, "w"),
            ("estado", "Estado", 100, "center"),
        ]:
            self.tree.heading(col, text=texto)
            self.tree.column(col, width=ancho, anchor=align)

        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=15)
        scroll.pack(side="right", fill="y", padx=(0, 15), pady=15)

        self.tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _campo(self, parent, col: int, etiqueta: str, placeholder: str):
        ctk.CTkLabel(parent, text=etiqueta, font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(
            row=0, column=col, sticky="w", padx=6, pady=(0, 4)
        )
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, height=34)
        entry.grid(row=1, column=col, sticky="ew", padx=6)
        return entry

    def cargar_tabla(self):
        try:
            self.datos_actuales = self.service.listar(self.entry_buscar.get())
            for item in self.tree.get_children():
                self.tree.delete(item)
            for est in self.datos_actuales:
                self.tree.insert("", "end", values=(
                    est.estud_cod, est.estud_pnom, est.estud_pape,
                    est.estud_cel, est.estud_correo or "", est.estado
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar estudiantes:\n{e}")

    def _al_seleccionar(self, _event):
        seleccion = self.tree.selection()
        if not seleccion:
            return
        valores = self.tree.item(seleccion[0], "values")
        self.entry_cod.configure(state="normal")
        self.entry_cod.delete(0, "end")
        self.entry_cod.insert(0, valores[0])
        self.entry_cod.configure(state="disabled")

        self.entry_pnom.delete(0, "end")
        self.entry_pnom.insert(0, valores[1])
        self.entry_pape.delete(0, "end")
        self.entry_pape.insert(0, valores[2])
        self.entry_cel.delete(0, "end")
        self.entry_cel.insert(0, valores[3])
        self.entry_correo.delete(0, "end")
        self.entry_correo.insert(0, valores[4])
        self.modo_edicion = True

    def _registrar(self):
        if self.modo_edicion:
            messagebox.showwarning("Aviso", "Presiona 'Limpiar' antes de ingresar un nuevo estudiante.")
            return
        try:
            self.service.registrar(
                self.entry_cod.get(), self.entry_pnom.get(), self.entry_pape.get(),
                self.entry_cel.get(), self.entry_correo.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", "Estudiante ingresado correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo ingresar:\n{e}")

    def _modificar(self):
        if not self.modo_edicion:
            messagebox.showwarning("Aviso", "Selecciona primero un estudiante de la tabla para modificar.")
            return
        try:
            self.entry_cod.configure(state="normal")
            cod = self.entry_cod.get()
            self.entry_cod.configure(state="disabled")

            self.service.modificar(
                cod, self.entry_pnom.get(), self.entry_pape.get(),
                self.entry_cel.get(), self.entry_correo.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", "Datos del estudiante actualizados.")
            self._limpiar()
            self.cargar_tabla()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar:\n{e}")

    def _eliminar(self):
        if not self.es_dba:
            messagebox.showwarning("Acceso Denegado", "El rol Director no tiene permiso para eliminar estudiantes.")
            return
        if not self.modo_edicion:
            messagebox.showwarning("Aviso", "Selecciona el estudiante que deseas eliminar.")
            return
        self.entry_cod.configure(state="normal")
        cod = int(self.entry_cod.get())
        self.entry_cod.configure(state="disabled")

        if not messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar al estudiante #{cod}?"):
            return
        try:
            self.service.eliminar(cod, self.sesion["username"])
            messagebox.showinfo("Éxito", f"Estudiante #{cod} eliminado correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except (ValueError, PermissionError) as err:
            messagebox.showwarning("Restricción", str(err))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def _limpiar(self):
        self.entry_cod.configure(state="normal")
        for entry in (self.entry_cod, self.entry_pnom, self.entry_pape, self.entry_cel, self.entry_correo):
            entry.delete(0, "end")
        self.tree.selection_remove(self.tree.selection())
        self.modo_edicion = False

    def _exportar_excel(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivo Excel", "*.xlsx")],
            initialfile="reporte_estudiantes.xlsx",
            title="Guardar Reporte de Estudiantes",
        )
        if not ruta:
            return
        try:
            filas = [
                (e.estud_cod, e.estud_pnom, e.estud_pape, e.estud_cel, e.estud_correo or "", e.estado)
                for e in self.datos_actuales
            ]
            ExportService.exportar_excel(
                ruta, "Estudiantes",
                ["Código", "Primer Nombre", "Primer Apellido", "Celular", "Correo", "Estado"],
                filas,
            )
            messagebox.showinfo("Reporte Generado", f"Archivo guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar:\n{e}")