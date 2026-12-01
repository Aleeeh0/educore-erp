from datetime import datetime
from typing import List, Dict
import mysql.connector
from models.matricula import Matricula
from repositories.matricula_repo import MatriculaRepository
from repositories.auditoria_repo import AuditoriaRepository
from config.logger import get_logger

logger = get_logger(__name__)

class MatriculaService:
    def __init__(self):
        self.repo = MatriculaRepository()
        self.auditoria = AuditoriaRepository()

    def listar(self, filtro: str = "") -> List[Matricula]:
        return self.repo.listar(filtro.strip())

    def listar_clases_para_combo(self) -> List[Dict]:
        return self.repo.listar_clases_para_combo()

    def obtener_metricas(self) -> Dict[str, int]:
        return self.repo.obtener_metricas()

    def _validar_fecha(self, fecha_str: str) -> str:
        try:
            datetime.strptime(fecha_str.strip(), "%Y-%m-%d")
            return fecha_str.strip()
        except ValueError:
            raise ValueError("La fecha debe tener el formato YYYY-MM-DD (ejemplo: 2026-11-26).")

    def crear(self, estud_cod: int, clase_id: int, fecha_str: str, periodo: str, usuario_actual: str) -> int:
        fecha = self._validar_fecha(fecha_str)
        if not periodo.strip():
            raise ValueError("El periodo académico es obligatorio (ejemplo: 2026-Q3).")

        mat = Matricula(estud_cod=estud_cod, clase_id=clase_id, mat_fecha=fecha, periodo=periodo.strip())
        try:
            nuevo_id = self.repo.crear(mat)
            self.auditoria.registrar(
                usuario_actual, "INSERT", "matricula",
                f"Creó matrícula #{nuevo_id} (Est. #{estud_cod} en Clase #{clase_id})"
            )
            return nuevo_id
        except mysql.connector.IntegrityError as e:
            logger.warning("Error de integridad en matrícula: %s", e)
            if e.errno == 1062:
                raise ValueError("Este estudiante ya está matriculado en la clase seleccionada.")
            raise ValueError("El estudiante o la clase seleccionados no existen en la base de datos.")

    def modificar(self, mat_id: int, estud_cod: int, clase_id: int, fecha_str: str, periodo: str, estado: str, usuario_actual: str) -> None:
        fecha = self._validar_fecha(fecha_str)
        mat = Matricula(
            mat_id=mat_id,
            estud_cod=estud_cod,
            clase_id=clase_id,
            mat_fecha=fecha,
            periodo=periodo.strip(),
            estado=estado,
        )
        try:
            self.repo.actualizar(mat)
            self.auditoria.registrar(
                usuario_actual, "UPDATE", "matricula",
                f"Actualizó matrícula #{mat_id} (Clase #{clase_id}, Estado: {estado})"
            )
        except mysql.connector.IntegrityError as e:
            if e.errno == 1062:
                raise ValueError("Este estudiante ya tiene una matrícula en esa clase.")
            raise

    def eliminar(self, mat_id: int, usuario_actual: str) -> None:
        self.repo.eliminar(mat_id)
        self.auditoria.registrar(
            usuario_actual, "DELETE", "matricula",
            f"Eliminó matrícula #{mat_id}"
        )