import re
from datetime import datetime
from typing import Dict, List
import mysql.connector
from repositories.academico_repo import AcademicoRepository
from repositories.auditoria_repo import AuditoriaRepository
from config.logger import get_logger

logger = get_logger(__name__)


class AcademicoService:
    def __init__(self):
        self.repo = AcademicoRepository()
        self.auditoria = AuditoriaRepository()

    def _manejar_error_mysql(self, e: mysql.connector.Error, entidad: str, msg_duplicado: str = None):
        logger.warning("Error MySQL en %s (errno=%s): %s", entidad, getattr(e, "errno", None), e)
        errno = getattr(e, "errno", None)
        if errno == 1644:
            # Error disparado por SIGNAL SQLSTATE '45000' (Trigger máx. 5 clases)
            raise ValueError(e.msg)
        if errno == 1062:
            raise ValueError(msg_duplicado or f"Ya existe un registro duplicado en {entidad}.")
        if errno == 1451:
            raise ValueError(
                f"No se puede eliminar este registro de {entidad} porque está siendo utilizado en otra tabla (ON DELETE RESTRICT)."
            )
        if errno == 1142:
            raise PermissionError(f"Acceso denegado por MySQL: tu usuario no tiene privilegios para esta operación en {entidad}.")
        raise e

    def _int_pos(self, valor, etiqueta: str) -> int:
        s = str(valor).strip()
        if not s.isdigit() or int(s) <= 0:
            raise ValueError(f"'{etiqueta}' debe ser un número entero positivo.")
        return int(s)

    def _req(self, valor, etiqueta: str) -> str:
        s = str(valor).strip()
        if not s:
            raise ValueError(f"El campo '{etiqueta}' es obligatorio.")
        return s

    # ==================== 1. EDIFICIO ====================
    def listar_edificios(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_edificios(filtro.strip())

    def crear_edificio(self, d: Dict, usr: str):
        nombre = self._req(d["nombre"], "Nombre")
        ubic = self._req(d["ubicacion"], "Ubicación")
        pisos = self._int_pos(d["num_pisos"], "Núm. Pisos")
        try:
            nid = self.repo.crear_edificio(nombre, ubic, pisos)
            self.auditoria.registrar(usr, "INSERT", "edificio", f"Creó edificio #{nid} ({nombre})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "edificio", "Ya existe un edificio con ese nombre.")

    def actualizar_edificio(self, pk: int, d: Dict, usr: str):
        nombre = self._req(d["nombre"], "Nombre")
        ubic = self._req(d["ubicacion"], "Ubicación")
        pisos = self._int_pos(d["num_pisos"], "Núm. Pisos")
        try:
            self.repo.actualizar_edificio(int(pk), nombre, ubic, pisos)
            self.auditoria.registrar(usr, "UPDATE", "edificio", f"Modificó edificio #{pk} ({nombre})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "edificio", "Ya existe otro edificio con ese nombre.")

    def eliminar_edificio(self, pk: int, usr: str):
        try:
            self.repo.eliminar_edificio(int(pk))
            self.auditoria.registrar(usr, "DELETE", "edificio", f"Eliminó edificio #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "edificio")

    # ==================== 2. AULA ====================
    def listar_aulas(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_aulas(filtro.strip())

    def crear_aula(self, d: Dict, usr: str):
        codigo = self._req(d["codigo"], "Código de Aula").upper()
        cap = self._int_pos(d["capacidad"], "Capacidad")
        tipo = d["tipo"]
        ed_id = self._int_pos(d["edificio_id"], "Edificio")
        try:
            nid = self.repo.crear_aula(codigo, cap, tipo, ed_id)
            self.auditoria.registrar(usr, "INSERT", "aula", f"Creó aula #{nid} ({codigo})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "aula", f"El código de aula '{codigo}' ya existe.")

    def actualizar_aula(self, pk: int, d: Dict, usr: str):
        codigo = self._req(d["codigo"], "Código de Aula").upper()
        cap = self._int_pos(d["capacidad"], "Capacidad")
        tipo = d["tipo"]
        ed_id = self._int_pos(d["edificio_id"], "Edificio")
        try:
            self.repo.actualizar_aula(int(pk), codigo, cap, tipo, ed_id)
            self.auditoria.registrar(usr, "UPDATE", "aula", f"Modificó aula #{pk} ({codigo})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "aula", f"El código de aula '{codigo}' ya existe.")

    def eliminar_aula(self, pk: int, usr: str):
        try:
            self.repo.eliminar_aula(int(pk))
            self.auditoria.registrar(usr, "DELETE", "aula", f"Eliminó aula #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "aula")

    # ==================== 3. EMPLEADO ====================
    def listar_empleados(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_empleados(filtro.strip())

    def _validar_empleado(self, d: Dict) -> Dict:
        emp_id = self._int_pos(d["emp_id"], "ID Empleado")
        pnom = self._req(d["emp_pnom"], "Primer Nombre")
        pape = self._req(d["emp_pape"], "Primer Apellido")
        cel = self._req(d["emp_cel"], "Celular")
        cargo = self._req(d["cargo"], "Cargo")
        correo = str(d["emp_correo"]).strip() or None
        if correo and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo):
            raise ValueError("El formato del correo electrónico no es válido.")
        try:
            salario = float(str(d["salario"]).strip())
            if salario <= 0:
                raise ValueError()
        except ValueError:
            raise ValueError("El salario debe ser un número positivo.")
        fecha = str(d["fecha_ingreso"]).strip()
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Fecha de ingreso inválida. Usa el formato YYYY-MM-DD.")
        return {
            "emp_id": emp_id,
            "emp_pnom": pnom,
            "emp_pape": pape,
            "emp_cel": cel,
            "emp_correo": correo,
            "cargo": cargo,
            "salario": salario,
            "fecha_ingreso": fecha,
            "estado": d["estado"],
        }

    def crear_empleado(self, d: Dict, usr: str):
        limpio = self._validar_empleado(d)
        try:
            self.repo.crear_empleado(limpio)
            self.auditoria.registrar(usr, "INSERT", "empleado", f"Registró empleado #{limpio['emp_id']} ({limpio['emp_pnom']} {limpio['emp_pape']})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "empleado", "Ya existe un empleado con ese ID o correo electrónico.")

    def actualizar_empleado(self, pk: int, d: Dict, usr: str):
        d["emp_id"] = pk
        limpio = self._validar_empleado(d)
        try:
            self.repo.actualizar_empleado(limpio)
            self.auditoria.registrar(usr, "UPDATE", "empleado", f"Modificó empleado #{limpio['emp_id']}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "empleado", "Ese correo electrónico ya pertenece a otro empleado.")

    def eliminar_empleado(self, pk: int, usr: str):
        try:
            self.repo.eliminar_empleado(int(pk))
            self.auditoria.registrar(usr, "DELETE", "empleado", f"Eliminó empleado #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "empleado")

    # ==================== 4. PROFESOR ====================
    def listar_profesores(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_profesores(filtro.strip())

    def crear_profesor(self, d: Dict, usr: str):
        emp_id = self._int_pos(d["emp_id"], "Empleado")
        esp = self._req(d["especialidad"], "Especialidad")
        titulo = self._req(d["titulo_academico"], "Título Académico")
        cat = d["categoria"]
        try:
            self.repo.crear_profesor(emp_id, esp, titulo, cat)
            self.auditoria.registrar(usr, "INSERT", "profesor", f"Asignó empleado #{emp_id} como profesor")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "profesor", "Ese empleado ya está registrado en la tabla Profesor.")

    def actualizar_profesor(self, pk: int, d: Dict, usr: str):
        esp = self._req(d["especialidad"], "Especialidad")
        titulo = self._req(d["titulo_academico"], "Título Académico")
        cat = d["categoria"]
        try:
            self.repo.actualizar_profesor(int(pk), esp, titulo, cat)
            self.auditoria.registrar(usr, "UPDATE", "profesor", f"Modificó profesor #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "profesor")

    def eliminar_profesor(self, pk: int, usr: str):
        try:
            self.repo.eliminar_profesor(int(pk))
            self.auditoria.registrar(usr, "DELETE", "profesor", f"Eliminó profesor #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "profesor")

    # ==================== 5. FACULTAD ====================
    def listar_facultades(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_facultades(filtro.strip())

    def crear_facultad(self, d: Dict, usr: str):
        nombre = self._req(d["nombre"], "Nombre de Facultad")
        ubic = self._req(d["ubicacion"], "Ubicación")
        dir_id = self._int_pos(d["director_emp_id"], "Profesor Director")
        try:
            nid = self.repo.crear_facultad(nombre, ubic, dir_id)
            self.auditoria.registrar(usr, "INSERT", "facultad", f"Creó facultad #{nid} ({nombre})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(
                e, "facultad",
                "Ya existe una facultad con ese nombre o ese profesor ya dirige otra facultad (regla 1:1)."
            )

    def actualizar_facultad(self, pk: int, d: Dict, usr: str):
        nombre = self._req(d["nombre"], "Nombre de Facultad")
        ubic = self._req(d["ubicacion"], "Ubicación")
        dir_id = self._int_pos(d["director_emp_id"], "Profesor Director")
        try:
            self.repo.actualizar_facultad(int(pk), nombre, ubic, dir_id)
            self.auditoria.registrar(usr, "UPDATE", "facultad", f"Modificó facultad #{pk} ({nombre})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(
                e, "facultad",
                "Nombre duplicado o ese profesor ya dirige otra facultad (regla 1:1)."
            )

    def eliminar_facultad(self, pk: int, usr: str):
        try:
            self.repo.eliminar_facultad(int(pk))
            self.auditoria.registrar(usr, "DELETE", "facultad", f"Eliminó facultad #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "facultad")

    # ==================== 6. CURSO ====================
    def listar_cursos(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_cursos(filtro.strip())

    def crear_curso(self, d: Dict, usr: str):
        codigo = self._req(d["codigo"], "Código de Curso").upper()
        nombre = self._req(d["nombre"], "Nombre de Curso")
        cred = self._int_pos(d["creditos"], "Créditos")
        fac_id = self._int_pos(d["facultad_id"], "Facultad")
        try:
            nid = self.repo.crear_curso(codigo, nombre, cred, fac_id)
            self.auditoria.registrar(usr, "INSERT", "curso", f"Creó curso #{nid} ({codigo})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "curso", f"El código de curso '{codigo}' ya existe.")

    def actualizar_curso(self, pk: int, d: Dict, usr: str):
        codigo = self._req(d["codigo"], "Código de Curso").upper()
        nombre = self._req(d["nombre"], "Nombre de Curso")
        cred = self._int_pos(d["creditos"], "Créditos")
        fac_id = self._int_pos(d["facultad_id"], "Facultad")
        try:
            self.repo.actualizar_curso(int(pk), codigo, nombre, cred, fac_id)
            self.auditoria.registrar(usr, "UPDATE", "curso", f"Modificó curso #{pk} ({codigo})")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "curso", f"El código de curso '{codigo}' ya existe.")

    def eliminar_curso(self, pk: int, usr: str):
        try:
            self.repo.eliminar_curso(int(pk))
            self.auditoria.registrar(usr, "DELETE", "curso", f"Eliminó curso #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "curso")

    # ==================== 7. CLASE ====================
    def listar_clases(self, filtro: str = "") -> List[Dict]:
        return self.repo.listar_clases(filtro.strip())

    def _validar_clase(self, d: Dict) -> Dict:
        return {
            "seccion": self._req(d["seccion"], "Sección").upper(),
            "periodo": self._req(d["periodo"], "Periodo"),
            "horario": self._req(d["horario"], "Horario"),
            "cupo_max": self._int_pos(d["cupo_max"], "Cupo Máximo"),
            "curso_id": self._int_pos(d["curso_id"], "Curso"),
            "profesor_emp_id": self._int_pos(d["profesor_emp_id"], "Profesor"),
            "aula_id": self._int_pos(d["aula_id"], "Aula"),
        }

    def crear_clase(self, d: Dict, usr: str):
        limpio = self._validar_clase(d)
        try:
            nid = self.repo.crear_clase(limpio)
            self.auditoria.registrar(
                usr, "INSERT", "clase",
                f"Creó clase #{nid} (Sec. {limpio['seccion']}, Prof. #{limpio['profesor_emp_id']})"
            )
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "clase")

    def actualizar_clase(self, pk: int, d: Dict, usr: str):
        limpio = self._validar_clase(d)
        try:
            self.repo.actualizar_clase(int(pk), limpio)
            self.auditoria.registrar(usr, "UPDATE", "clase", f"Modificó clase #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "clase")

    def eliminar_clase(self, pk: int, usr: str):
        try:
            self.repo.eliminar_clase(int(pk))
            self.auditoria.registrar(usr, "DELETE", "clase", f"Eliminó clase #{pk}")
        except mysql.connector.Error as e:
            self._manejar_error_mysql(e, "clase")