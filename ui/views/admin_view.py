import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from config.settings import Settings
from services.backup_service import BackupService
from services.export_service import ExportService
from services.usuario_service import UsuarioService
from repositories.auditoria_repo import AuditoriaRepository
from ui.theme import COLORS

class AdminView(ctk.CTkFrame):
    def __init__(self, master, sesion: dict):
        super().__init__(master, fg_color="transparent")
        self.sesion = sesion
        self.backup_service = BackupService()
        self.usuario_service = UsuarioService()
        self.auditoria_repo = AuditoriaRepository()
        self.logs_actuales = []
        self.user_id_seleccionado = None

        self._construir_ui()
        self.cargar_usuarios()
        self.cargar_bitacora()

    def _construir_ui(self):
        ctk.CTkLabel(
            self,
            text="Administración DBA — Seguridad, Respaldos y Auditoría",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.tabs = ctk.CTkTabview(
            self,
            fg_color="transparent",
            segmented_button_fg_color=COLORS["bg_card"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_selected_hover_color=COLORS["accent_hover"],
            segmented_button_unselected_color=COLORS["bg_card"],
            segmented_button_unselected_hover_color="#30363D",
        )
        self.tabs.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        tab_usuarios = self.tabs.add("Gestión de Usuarios")
        tab_respaldos = self.tabs.add("Respaldos y Auditoría")

        self._construir_tab_usuarios(tab_usuarios)
        self._construir_tab_respaldos(tab_respaldos)

    # ---------------- PESTAÑA 1: GESTIÓN DE USUARIOS ----------------
    def _construir_tab_usuarios(self, parent):
        form_card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        form_card.pack(fill="x", pady=(8, 15))

        grid = ctk.CTkFrame(form_card, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=15)
        grid.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(grid, text="Nombre de Usuario*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(
            row=0, column=0, sticky="w", padx=6, pady=(0, 4)
        )
        self.entry_username = ctk.CTkEntry(grid, placeholder_text="Ej. coord_academico", height=34)
        self.entry_username.grid(row=1, column=0, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Contraseña (mín. 6 caracteres)", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(
            row=0, column=1, sticky="w", padx=6, pady=(0, 4)
        )
        self.entry_password = ctk.CTkEntry(grid, placeholder_text="Nueva contraseña o reset", show="*", height=34)
        self.entry_password.grid(row=1, column=1, sticky="ew", padx=6)

        ctk.CTkLabel(grid, text="Rol de Acceso*", font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]).grid(
            row=0, column=2, sticky="w", padx=6, pady=(0, 4)
        )
        self.opt_rol = ctk.CTkOptionMenu(grid, values=["director", "dba"], height=34)
        self.opt_rol.set("director")
        self.opt_rol.grid(row=1, column=2, sticky="ew", padx=6)

        btn_bar = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=18, pady=(0, 15))

        ctk.CTkButton(
            btn_bar, text="Crear Usuario", width=130,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._crear_usuario,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Cambiar Rol", width=120,
            fg_color=COLORS["warning"], hover_color=COLORS["warning_hover"],
            command=self._cambiar_rol,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Resetear Contraseña", width=155,
            fg_color="#8957E5", hover_color="#A371F7",
            command=self._resetear_password,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar, text="Activar / Desactivar", width=150,
            fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
            command=self._alternar_estado,
        ).pack(side="left", padx=(0, 10))

        self.lbl_user_sel = ctk.CTkLabel(btn_bar, text="Nuevo usuario", text_color=COLORS["text_muted"])
        self.lbl_user_sel.pack(side="left", padx=10)

        ctk.CTkButton(
            btn_bar, text="Limpiar", width=100,
            fg_color="#30363D", hover_color="#484F58",
            command=self._limpiar_usuario,
        ).pack(side="right")

        # Tabla de usuarios
        table_card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        table_card.pack(fill="both", expand=True)

        cols = ("user_id", "username", "rol", "estado")
        self.tree_users = ttk.Treeview(table_card, columns=cols, show="headings", style="EduCore.Treeview")
        for col, texto, ancho, align in [
            ("user_id", "ID", 80, "center"),
            ("username", "Usuario", 260, "w"),
            ("rol", "Rol RBAC", 180, "center"),
            ("estado", "Estado", 180, "center"),
        ]:
            self.tree_users.heading(col, text=texto)
            self.tree_users.column(col, width=ancho, anchor=align)

        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree_users.yview)
        self.tree_users.configure(yscrollcommand=scroll.set)
        self.tree_users.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=15)
        scroll.pack(side="right", fill="y", padx=(0, 15), pady=15)

        self.tree_users.bind("<<TreeviewSelect>>", self._al_seleccionar_usuario)

    def cargar_usuarios(self):
        try:
            for item in self.tree_users.get_children():
                self.tree_users.delete(item)
            for u in self.usuario_service.listar():
                estado_txt = "ACTIVO" if u.activo else "INACTIVO"
                self.tree_users.insert("", "end", values=(u.user_id, u.username, u.rol.upper(), estado_txt))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los usuarios:\n{e}")

    def _al_seleccionar_usuario(self, _event):
        sel = self.tree_users.selection()
        if not sel:
            return
        vals = self.tree_users.item(sel[0], "values")
        self.user_id_seleccionado = int(vals[0])
        self.lbl_user_sel.configure(text=f"Seleccionado: {vals[1]}")

        self.entry_username.configure(state="normal")
        self.entry_username.delete(0, "end")
        self.entry_username.insert(0, vals[1])
        self.entry_username.configure(state="disabled")

        self.entry_password.delete(0, "end")
        self.opt_rol.set(vals[2].lower())

    def _crear_usuario(self):
        if self.user_id_seleccionado is not None:
            messagebox.showwarning("Aviso", "Presiona 'Limpiar' antes de crear un usuario nuevo.")
            return
        try:
            self.usuario_service.crear_usuario(
                self.entry_username.get(),
                self.entry_password.get(),
                self.opt_rol.get(),
                self.sesion["username"],
            )
            messagebox.showinfo("Éxito", "Usuario creado y contraseña cifrada con bcrypt.")
            self._limpiar_usuario()
            self.cargar_usuarios()
            self.cargar_bitacora()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el usuario:\n{e}")

    def _cambiar_rol(self):
        if self.user_id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona un usuario de la tabla para cambiar su rol.")
            return
        try:
            self.usuario_service.cambiar_rol(
                self.user_id_seleccionado, self.opt_rol.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", "Rol actualizado correctamente.")
            self._limpiar_usuario()
            self.cargar_usuarios()
            self.cargar_bitacora()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cambiar el rol:\n{e}")

    def _resetear_password(self):
        if self.user_id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona un usuario y escribe la nueva contraseña en el campo.")
            return
        try:
            self.usuario_service.resetear_password(
                self.user_id_seleccionado, self.entry_password.get(), self.sesion["username"]
            )
            messagebox.showinfo("Éxito", "Contraseña restablecida correctamente.")
            self._limpiar_usuario()
            self.cargar_bitacora()
        except ValueError as ve:
            messagebox.showwarning("Validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo restablecer la contraseña:\n{e}")

    def _alternar_estado(self):
        if self.user_id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona el usuario que deseas activar o desactivar.")
            return
        try:
            activo = self.usuario_service.alternar_estado(self.user_id_seleccionado, self.sesion["username"])
            estado = "ACTIVADO" if activo else "DESACTIVADO"
            messagebox.showinfo("Éxito", f"Usuario {estado} correctamente.")
            self._limpiar_usuario()
            self.cargar_usuarios()
            self.cargar_bitacora()
        except ValueError as ve:
            messagebox.showwarning("Restricción de Seguridad", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cambiar el estado:\n{e}")

    def _limpiar_usuario(self):
        self.user_id_seleccionado = None
        self.lbl_user_sel.configure(text="Nuevo usuario")
        self.entry_username.configure(state="normal")
        self.entry_username.delete(0, "end")
        self.entry_password.delete(0, "end")
        self.opt_rol.set("director")
        self.tree_users.selection_remove(self.tree_users.selection())

    # ---------------- PESTAÑA 2: RESPALDOS Y AUDITORÍA ----------------
    def _construir_tab_respaldos(self, parent):
        backup_card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        backup_card.pack(fill="x", pady=(8, 15))

        info_frame = ctk.CTkFrame(backup_card, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True, padx=18, pady=16)

        ctk.CTkLabel(
            info_frame,
            text="Respaldo Completo de Base de Datos (mysqldump)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            info_frame,
            text=f"Destino configurado: {Settings.BACKUPS_DIR}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkButton(
            backup_card,
            text="Generar Backup Ahora",
            width=190,
            height=40,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._ejecutar_backup,
        ).pack(side="right", padx=18, pady=16)

        log_card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=12)
        log_card.pack(fill="both", expand=True)

        log_header = ctk.CTkFrame(log_card, fg_color="transparent")
        log_header.pack(fill="x", padx=18, pady=(14, 10))

        ctk.CTkLabel(
            log_header,
            text="Bitácora de Auditoría (Últimos 100 eventos)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            log_header, text="Exportar Excel", width=130,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self._exportar_bitacora,
        ).pack(side="right")

        ctk.CTkButton(
            log_header, text="Refrescar", width=100,
            fg_color="#30363D", hover_color="#484F58",
            command=self.cargar_bitacora,
        ).pack(side="right", padx=10)

        table_container = ctk.CTkFrame(log_card, fg_color="transparent")
        table_container.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        cols = ("log_id", "fecha", "username", "accion", "tabla", "detalle")
        self.tree_logs = ttk.Treeview(table_container, columns=cols, show="headings", style="EduCore.Treeview")
        for col, texto, ancho, align in [
            ("log_id", "ID", 60, "center"),
            ("fecha", "Fecha y Hora", 150, "center"),
            ("username", "Usuario", 100, "center"),
            ("accion", "Acción", 120, "center"),
            ("tabla", "Tabla / BD", 130, "center"),
            ("detalle", "Detalle de Operación", 340, "w"),
        ]:
            self.tree_logs.heading(col, text=texto)
            self.tree_logs.column(col, width=ancho, anchor=align)

        scroll = ttk.Scrollbar(table_container, orient="vertical", command=self.tree_logs.yview)
        self.tree_logs.configure(yscrollcommand=scroll.set)
        self.tree_logs.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def cargar_bitacora(self):
        try:
            self.logs_actuales = self.auditoria_repo.listar_ultimos(100)
            for item in self.tree_logs.get_children():
                self.tree_logs.delete(item)
            for r in self.logs_actuales:
                self.tree_logs.insert("", "end", values=(
                    r["log_id"], str(r["fecha"]), r["username"],
                    r["accion"], r["tabla_afectada"], r["detalle"]
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer la bitácora:\n{e}")

    def _ejecutar_backup(self):
        try:
            archivo = self.backup_service.generar_respaldo(self.sesion["username"])
            messagebox.showinfo("Backup Completado", f"Respaldo generado exitosamente:\n{archivo}")
            self.cargar_bitacora()
        except Exception as e:
            messagebox.showerror("Error de Respaldo", str(e))

    def _exportar_bitacora(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivo Excel", "*.xlsx")],
            initialfile="auditoria_educore.xlsx",
            title="Guardar Bitácora de Auditoría",
        )
        if not ruta:
            return
        try:
            filas = [
                (r["log_id"], str(r["fecha"]), r["username"], r["accion"], r["tabla_afectada"], r["detalle"])
                for r in self.logs_actuales
            ]
            ExportService.exportar_excel(
                ruta, "Auditoría",
                ["ID", "Fecha", "Usuario", "Acción", "Tabla", "Detalle"],
                filas,
            )
            messagebox.showinfo("Reporte Generado", f"Bitácora exportada a:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar:\n{e}")