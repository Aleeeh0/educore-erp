import re
import bcrypt
import mysql.connector
from typing import List
from models.usuario import Usuario
from repositories.usuario_repo import UsuarioRepository
from repositories.auditoria_repo import AuditoriaRepository
from config.logger import get_logger

logger = get_logger(__name__)

class UsuarioService:
    def __init__(self):
        self.repo = UsuarioRepository()
        self.auditoria = AuditoriaRepository()

    def listar(self) -> List[Usuario]:
        return self.repo.listar()

    def _hashear(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def crear_usuario(self, username: str, password: str, rol: str, usuario_actual: str) -> int:
        user = username.strip().lower()
        if not re.match(r"^[a-z0-9_.-]{3,30}$", user):
            raise ValueError("El usuario debe tener entre 3 y 30 caracteres (letras, números, . _ - sin espacios).")
        if len(password) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        if rol not in ("dba", "director"):
            raise ValueError("El rol seleccionado no es válido.")

        try:
            nuevo_id = self.repo.crear(user, self._hashear(password), rol)
            self.auditoria.registrar(
                usuario_actual, "INSERT", "usuarios",
                f"Creó usuario '{user}' con rol {rol.upper()}"
            )
            return nuevo_id
        except mysql.connector.IntegrityError as e:
            logger.warning("Usuario duplicado: %s", e)
            if e.errno == 1062:
                raise ValueError(f"El nombre de usuario '{user}' ya está registrado.")
            raise

    def cambiar_rol(self, user_id: int, nuevo_rol: str, usuario_actual: str) -> None:
        objetivo = self.repo.obtener_por_id(user_id)
        if not objetivo:
            raise ValueError("El usuario seleccionado no existe.")
        if objetivo.username == usuario_actual and nuevo_rol != "dba":
            raise ValueError("No puedes quitarte el rol DBA a tu propia cuenta activa.")
        if nuevo_rol not in ("dba", "director"):
            raise ValueError("El rol seleccionado no es válido.")

        self.repo.actualizar_rol(user_id, nuevo_rol)
        self.auditoria.registrar(
            usuario_actual, "UPDATE", "usuarios",
            f"Cambió rol de '{objetivo.username}' a {nuevo_rol.upper()}"
        )

    def resetear_password(self, user_id: int, nueva_password: str, usuario_actual: str) -> None:
        objetivo = self.repo.obtener_por_id(user_id)
        if not objetivo:
            raise ValueError("El usuario seleccionado no existe.")
        if len(nueva_password) < 6:
            raise ValueError("La nueva contraseña debe tener al menos 6 caracteres.")

        self.repo.actualizar_password(user_id, self._hashear(nueva_password))
        self.auditoria.registrar(
            usuario_actual, "RESET_PWD", "usuarios",
            f"Restableció contraseña del usuario '{objetivo.username}'"
        )

    def alternar_estado(self, user_id: int, usuario_actual: str) -> bool:
        objetivo = self.repo.obtener_por_id(user_id)
        if not objetivo:
            raise ValueError("El usuario seleccionado no existe.")
        if objetivo.username == usuario_actual:
            raise ValueError("No puedes desactivar tu propia cuenta mientras tienes sesión abierta.")

        nuevo_estado = not objetivo.activo
        self.repo.cambiar_estado(user_id, nuevo_estado)
        accion = "ACTIVAR" if nuevo_estado else "DESACTIVAR"
        self.auditoria.registrar(
            usuario_actual, accion, "usuarios",
            f"{accion.capitalize()} cuenta de usuario '{objetivo.username}'"
        )
        return nuevo_estado