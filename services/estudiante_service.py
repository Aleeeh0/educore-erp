import re
from typing import List
import mysql.connector
from models.estudiante import Estudiante
from repositories.estudiante_repo import EstudianteRepository
from repositories.auditoria_repo import AuditoriaRepository
from config.logger import get_logger

logger = get_logger(__name__)

class EstudianteService:
    def __init__(self):
        self.repo = EstudianteRepository()
        self.auditoria = AuditoriaRepository()

    def listar(self, filtro: str = "") -> List[Estudiante]:
        return self.repo.listar_activos(filtro.strip())

    def _validar(self, cod_str: str, pnom: str, pape: str, cel: str, correo: str, estado: str = "ACTIVO") -> Estudiante:
        if not cod_str.strip().isdigit() or int(cod_str.strip()) <= 0:
            raise ValueError("El código de estudiante debe ser un número entero positivo.")
        if not pnom.strip() or not pape.strip():
            raise ValueError("El primer nombre y primer apellido son obligatorios.")
        if len(cel.strip()) < 8:
            raise ValueError("Ingresa un número de celular válido (mínimo 8 caracteres).")

        correo_limpio = correo.strip() or None
        if correo_limpio and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo_limpio):
            raise ValueError("El formato del correo electrónico no es válido.")

        return Estudiante(
            estud_cod=int(cod_str.strip()),
            estud_pnom=pnom.strip(),
            estud_pape=pape.strip(),
            estud_cel=cel.strip(),
            estud_correo=correo_limpio,
            estado=estado,
        )

    def registrar(self, cod_str: str, pnom: str, pape: str, cel: str, correo: str, usuario_actual: str) -> None:
        est = self._validar(cod_str, pnom, pape, cel, correo)
        try:
            self.repo.crear(est)
            self.auditoria.registrar(
                usuario_actual, "INSERT", "estudiante",
                f"Registró estudiante #{est.estud_cod} ({est.estud_pnom} {est.estud_pape})"
            )
        except mysql.connector.IntegrityError as e:
            logger.warning("Error de integridad al crear estudiante: %s", e)
            if e.errno == 1062:
                raise ValueError("Ya existe un estudiante con ese código o correo electrónico.")
            raise

    def modificar(self, cod_str: str, pnom: str, pape: str, cel: str, correo: str, usuario_actual: str) -> None:
        est = self._validar(cod_str, pnom, pape, cel, correo)
        try:
            self.repo.actualizar(est)
            self.auditoria.registrar(
                usuario_actual, "UPDATE", "estudiante",
                f"Actualizó datos del estudiante #{est.estud_cod}"
            )
        except mysql.connector.IntegrityError as e:
            logger.warning("Error de integridad al modificar estudiante: %s", e)
            if e.errno == 1062:
                raise ValueError("El correo electrónico ingresado ya pertenece a otro estudiante.")
            raise

    def eliminar(self, estud_cod: int, usuario_actual: str) -> None:
        try:
            self.repo.eliminar(estud_cod)
            self.auditoria.registrar(
                usuario_actual, "DELETE", "estudiante",
                f"Eliminó estudiante #{estud_cod}"
            )
        except mysql.connector.IntegrityError as e:
            if e.errno == 1451:
                raise ValueError("No se puede eliminar este estudiante porque tiene matrículas registradas (ON DELETE RESTRICT).")
            raise
        except mysql.connector.ProgrammingError as e:
            if e.errno == 1142:
                raise PermissionError("Acceso denegado por MySQL: tu usuario no tiene privilegio DELETE sobre estudiante.")
            raise