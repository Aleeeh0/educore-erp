from typing import List, Dict, Callable, Optional
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from services.export_service import ExportService
from ui.theme import COLORS


class CrudBaseView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        sesion: dict,
        titulo: str,
        pk_key: str,
        fields: List[Dict],
        columns: List[tuple],
        list_fn: Callable[[str], List[Dict]],
        create_fn: Optional[Callable[[Dict, str], None]],
        update_fn: Optional[Callable[[int, Dict, str], None]],
        delete_fn: Optional[Callable[[int, str], None]],
        export_filename: str,
        permisos: Dict[str, bool],
        nota_permiso: str = "",
    ):
        super().__init__(master, fg_color="transparent")
        self.sesion = sesion
        self.titulo = titulo
        self.pk_key = pk_key
        self.fields = fields
        self.columns = columns
        self.list_fn = list_fn
        self.create_fn = create_fn
        self.update_fn = update_fn
        self.delete_fn = delete_fn
        self.export_filename = export_filename
        self.permisos = permisos
        self.nota_permiso = nota_permiso

        self.widgets = {}
        self.combo_maps = {}
        self.datos_actuales = []
        self.selected_pk = None

        self._construir_ui()
        self._cargar_combos()
        self.cargar_tabla()

    def _construir_ui(self):
        # Barra superior
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=25, pady=(20, 12))

        ctk.CTkLabel(
            top,
            text=self.titulo,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            top, text="Exportar Excel", width=135,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self._exportar_excel,
        ).pack(side="right")

        self.entry_buscar = ctk.CTkEntry(top, placeholder_text="Buscar en registros...", width=260)
        self.entry_buscar.pack(side="right", padx=12)
        self.entry_buscar.bind("<KeyRelease>", lambda _: self.cargar_tabla())

        # Tarjeta de formulario
        form_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        form_card.pack(fill="x", padx=25, pady=(0, 15))

        grid = ctk.CTkFrame(form_card, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=(14, 10))

        cols_per_row = 5 if len(self.fields) > 8 else 4
        max_col = min(cols_per_row, len(self.fields))
        for c in range(max_col):
            grid.grid_columnconfigure(c, weight=1)

        solo_lectura = not (self.permisos.get("create") or self.permisos.get("update"))

        for idx, f in enumerate(self.fields):
            r = (idx // cols_per_row) * 2
            c = idx % cols_per_row

            ctk.CTkLabel(
                grid, text=f["label"], font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]
            ).grid(row=r, column=c, sticky="w", padx=6, pady=(4, 2))

            ftype = f["type"]
            if ftype == "entry":
                w = ctk.CTkEntry(grid, placeholder_text=f.get("placeholder", ""), height=34)
                if f.get("default"):
                    w.insert(0, str(f["default"]))
                if solo_lectura:
                    w.configure(state="disabled")
            elif ftype == "option":
                w = ctk.CTkOptionMenu(grid, values=f["values"], height=34)
                w.set(f.get("default", f["values"][0]))
                if solo_lectura:
                    w.configure(state="disabled")
            elif ftype == "combo":
                w = ctk.CTkComboBox(grid, values=["Cargando..."], height=34, state="disabled" if solo_lectura else "readonly")
            else:
                raise ValueError(f"Tipo de campo no soportado: {ftype}")

            w.grid(row=r + 1, column=c, sticky="ew", padx=6, pady=(0, 6))
            self.widgets[f["key"]] = w

        # Botonera CRUD (Ingresar, Consultar, Modificar, Eliminar)
        btn_bar = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=18, pady=(4, 15))

        p_create = self.permisos.get("create", False)
        p_update = self.permisos.get("update", False)
        p_delete = self.permisos.get("delete", False)

        ctk.CTkButton(
            btn_bar, text="Ingresar", width=110,
            fg_color=COLORS["accent"] if p_create else "#3A3F47",
            hover_color=COLORS["accent_hover"],
            state="normal" if p_create else "disabled",
            command=self._crear,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Consultar", width=110,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self.cargar_tabla,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Modificar", width=110,
            fg_color=COLORS["warning"] if p_update else "#3A3F47",
            hover_color=COLORS["warning_hover"],
            state="normal" if p_update else "disabled",
            command=self._modificar,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Eliminar", width=110,
            fg_color=COLORS["danger"] if p_delete else "#3A3F47",
            hover_color=COLORS["danger_hover"],
            state="normal" if p_delete else "disabled",
            command=self._eliminar,
        ).pack(side="left", padx=(0, 10))

        self.lbl_estado = ctk.CTkLabel(
            btn_bar,
            text=self.nota_permiso if self.nota_permiso else "Nuevo registro",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"],
        )
        self.lbl_estado.pack(side="left", padx=10)

        ctk.CTkButton(
            btn_bar, text="Limpiar", width=95,
            fg_color="#30363D", hover_color="#484F58",
            command=self._limpiar,
        ).pack(side="right")

        # Tabla Treeview
        table_card = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        table_card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        col_keys = [c[0] for c in self.columns]
        self.tree = ttk.Treeview(table_card, columns=col_keys, show="headings", style="EduCore.Treeview")
        for key, heading, width, align in self.columns:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, anchor=align)

        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=15)
        scroll.pack(side="right", fill="y", padx=(0, 15), pady=15)

        self.tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _cargar_combos(self):
        for f in self.fields:
            if f["type"] == "combo":
                key = f["key"]
                pares = f["options_fn"]()
                mapa = {}
                etiquetas = []
                for val_id, texto in pares:
                    mapa[texto] = val_id
                    etiquetas.append(texto)
                self.combo_maps[key] = mapa
                if not etiquetas:
                    etiquetas = ["Sin registros disponibles"]
                w = self.widgets[key]
                estado_prev = w.cget("state")
                w.configure(state="readonly", values=etiquetas)
                w.set(etiquetas[0])
                if estado_prev == "disabled":
                    w.configure(state="disabled")

    def cargar_tabla(self):
        try:
            self.datos_actuales = self.list_fn(self.entry_buscar.get())
            for item in self.tree.get_children():
                self.tree.delete(item)
            col_keys = [c[0] for c in self.columns]
            for idx, row in enumerate(self.datos_actuales):
                vals = [row.get(k, "") if row.get(k, "") is not None else "" for k in col_keys]
                self.tree.insert("", "end", iid=str(idx), values=vals)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar {self.titulo}:\n{e}")

    def _al_seleccionar(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        row = self.datos_actuales[int(sel[0])]
        self.selected_pk = row[self.pk_key]

        if not self.nota_permiso:
            self.lbl_estado.configure(text=f"Seleccionado ID #{self.selected_pk}")

        solo_lectura = not (self.permisos.get("create") or self.permisos.get("update"))

        for f in self.fields:
            key = f["key"]
            w = self.widgets[key]
            val = row.get(key, "")
            if f["type"] == "entry":
                w.configure(state="normal")
                w.delete(0, "end")
                w.insert(0, "" if val is None else str(val))
                if f.get("is_pk") or solo_lectura:
                    w.configure(state="disabled")
            elif f["type"] == "option":
                w.configure(state="normal")
                w.set(str(val))
                if solo_lectura:
                    w.configure(state="disabled")
            elif f["type"] == "combo":
                w.configure(state="readonly")
                for etiqueta, mapped_id in self.combo_maps.get(key, {}).items():
                    if mapped_id == val:
                        w.set(etiqueta)
                        break
                if f.get("is_pk") or solo_lectura:
                    w.configure(state="disabled")

    def _leer_formulario(self) -> Dict:
        data = {}
        for f in self.fields:
            key = f["key"]
            w = self.widgets[key]
            if f["type"] == "entry":
                estado_prev = w.cget("state")
                if estado_prev == "disabled":
                    w.configure(state="normal")
                data[key] = w.get()
                if estado_prev == "disabled":
                    w.configure(state="disabled")
            elif f["type"] == "option":
                data[key] = w.get()
            elif f["type"] == "combo":
                etiqueta = w.get()
                mapa = self.combo_maps.get(key, {})
                if etiqueta not in mapa:
                    raise ValueError(f"Debes seleccionar un valor válido en '{f['label']}'.")
                data[key] = mapa[etiqueta]
        return data

    def _crear(self):
        if not self.permisos.get("create"):
            return
        if self.selected_pk is not None:
            messagebox.showwarning("Aviso", "Presiona 'Limpiar' antes de ingresar un nuevo registro.")
            return
        try:
            datos = self._leer_formulario()
            self.create_fn(datos, self.sesion["username"])
            messagebox.showinfo("Éxito", "Registro ingresado correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except (ValueError, PermissionError) as err:
            messagebox.showwarning("Validación / Regla de Negocio", str(err))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo ingresar el registro:\n{e}")

    def _modificar(self):
        if not self.permisos.get("update"):
            return
        if self.selected_pk is None:
            messagebox.showwarning("Aviso", "Selecciona primero un registro de la tabla para modificar.")
            return
        try:
            datos = self._leer_formulario()
            self.update_fn(self.selected_pk, datos, self.sesion["username"])
            messagebox.showinfo("Éxito", f"Registro #{self.selected_pk} modificado correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except (ValueError, PermissionError) as err:
            messagebox.showwarning("Validación / Regla de Negocio", str(err))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar el registro:\n{e}")

    def _eliminar(self):
        if not self.permisos.get("delete"):
            return
        if self.selected_pk is None:
            messagebox.showwarning("Aviso", "Selecciona el registro que deseas eliminar.")
            return
        if not messagebox.askyesno("Confirmar Eliminación", f"¿Seguro que deseas eliminar el registro #{self.selected_pk}?"):
            return
        try:
            self.delete_fn(self.selected_pk, self.sesion["username"])
            messagebox.showinfo("Éxito", f"Registro #{self.selected_pk} eliminado correctamente.")
            self._limpiar()
            self.cargar_tabla()
        except (ValueError, PermissionError) as err:
            messagebox.showwarning("Restricción", str(err))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar el registro:\n{e}")

    def _limpiar(self):
        self.selected_pk = None
        self.lbl_estado.configure(text=self.nota_permiso if self.nota_permiso else "Nuevo registro")
        solo_lectura = not (self.permisos.get("create") or self.permisos.get("update"))

        for f in self.fields:
            w = self.widgets[f["key"]]
            if f["type"] == "entry":
                w.configure(state="normal")
                w.delete(0, "end")
                if f.get("default"):
                    w.insert(0, str(f["default"]))
                if solo_lectura:
                    w.configure(state="disabled")
            elif f["type"] == "option":
                w.configure(state="normal")
                w.set(f.get("default", f["values"][0]))
                if solo_lectura:
                    w.configure(state="disabled")
            elif f["type"] == "combo":
                w.configure(state="disabled" if solo_lectura else "readonly")

        self.tree.selection_remove(self.tree.selection())

    def _exportar_excel(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivo Excel", "*.xlsx")],
            initialfile=self.export_filename,
            title=f"Exportar {self.titulo}",
        )
        if not ruta:
            return
        try:
            col_keys = [c[0] for c in self.columns]
            headers = [c[1] for c in self.columns]
            filas = [[row.get(k, "") for k in col_keys] for row in self.datos_actuales]
            ExportService.exportar_excel(ruta, self.titulo[:30], headers, filas)
            messagebox.showinfo("Reporte Generado", f"Archivo guardado en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar:\n{e}")