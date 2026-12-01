from typing import List, Dict, Tuple
from database.connection import DatabasePool


class AcademicoRepository:
    # -------------------- COMBOS (LLAVES FORÁNEAS) --------------------
    def combo_edificios(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT edificio_id, CONCAT(edificio_id, ' - ', nombre) FROM edificio ORDER BY edificio_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def combo_empleados(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT emp_id, CONCAT(emp_id, ' - ', emp_pnom, ' ', emp_pape) FROM empleado ORDER BY emp_id"
                )
                return cursor.fetchall()
        finally:
            conn.close()

    def combo_profesores(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT p.emp_id, CONCAT(p.emp_id, ' - ', e.emp_pnom, ' ', e.emp_pape)
                    FROM profesor p
                    INNER JOIN empleado e ON p.emp_id = e.emp_id
                    ORDER BY p.emp_id
                """)
                return cursor.fetchall()
        finally:
            conn.close()

    def combo_facultades(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT facultad_id, CONCAT(facultad_id, ' - ', nombre) FROM facultad ORDER BY facultad_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def combo_cursos(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT curso_id, CONCAT(codigo, ' - ', nombre) FROM curso ORDER BY curso_id"
                )
                return cursor.fetchall()
        finally:
            conn.close()

    def combo_aulas(self) -> List[Tuple[int, str]]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT a.aula_id, CONCAT(a.codigo, ' (', ed.nombre, ')')
                    FROM aula a
                    INNER JOIN edificio ed ON a.edificio_id = ed.edificio_id
                    ORDER BY a.aula_id
                """)
                return cursor.fetchall()
        finally:
            conn.close()

    # -------------------- 1. EDIFICIO --------------------
    def listar_edificios(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        "SELECT edificio_id, nombre, ubicacion, num_pisos FROM edificio "
                        "WHERE CAST(edificio_id AS CHAR) LIKE %s OR nombre LIKE %s OR ubicacion LIKE %s "
                        "ORDER BY edificio_id",
                        (like, like, like),
                    )
                else:
                    cursor.execute("SELECT edificio_id, nombre, ubicacion, num_pisos FROM edificio ORDER BY edificio_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_edificio(self, nombre: str, ubicacion: str, num_pisos: int) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO edificio (nombre, ubicacion, num_pisos) VALUES (%s, %s, %s)",
                    (nombre, ubicacion, num_pisos),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_edificio(self, edificio_id: int, nombre: str, ubicacion: str, num_pisos: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE edificio SET nombre = %s, ubicacion = %s, num_pisos = %s WHERE edificio_id = %s",
                    (nombre, ubicacion, num_pisos, edificio_id),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_edificio(self, edificio_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM edificio WHERE edificio_id = %s", (edificio_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 2. AULA --------------------
    def listar_aulas(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT a.aula_id, a.codigo, a.capacidad, a.tipo, a.edificio_id,
                           ed.nombre AS edificio_nombre
                    FROM aula a
                    INNER JOIN edificio ed ON a.edificio_id = ed.edificio_id
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + " WHERE a.codigo LIKE %s OR a.tipo LIKE %s OR ed.nombre LIKE %s ORDER BY a.aula_id",
                        (like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY a.aula_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_aula(self, codigo: str, capacidad: int, tipo: str, edificio_id: int) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO aula (codigo, capacidad, tipo, edificio_id) VALUES (%s, %s, %s, %s)",
                    (codigo, capacidad, tipo, edificio_id),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_aula(self, aula_id: int, codigo: str, capacidad: int, tipo: str, edificio_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE aula SET codigo = %s, capacidad = %s, tipo = %s, edificio_id = %s WHERE aula_id = %s",
                    (codigo, capacidad, tipo, edificio_id, aula_id),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_aula(self, aula_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM aula WHERE aula_id = %s", (aula_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 3. EMPLEADO --------------------
    def listar_empleados(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT emp_id, emp_pnom, emp_pape, emp_cel, emp_correo, cargo,
                           salario, DATE_FORMAT(fecha_ingreso, '%Y-%m-%d') AS fecha_ingreso, estado
                    FROM empleado
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + " WHERE CAST(emp_id AS CHAR) LIKE %s OR emp_pnom LIKE %s OR emp_pape LIKE %s OR cargo LIKE %s ORDER BY emp_id",
                        (like, like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY emp_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_empleado(self, d: Dict) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO empleado (emp_id, emp_pnom, emp_pape, emp_cel, emp_correo, cargo, salario, fecha_ingreso, estado)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        d["emp_id"], d["emp_pnom"], d["emp_pape"], d["emp_cel"],
                        d["emp_correo"], d["cargo"], d["salario"], d["fecha_ingreso"], d["estado"],
                    ),
                )
            conn.commit()
        finally:
            conn.close()

    def actualizar_empleado(self, d: Dict) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE empleado
                    SET emp_pnom = %s, emp_pape = %s, emp_cel = %s, emp_correo = %s,
                        cargo = %s, salario = %s, fecha_ingreso = %s, estado = %s
                    WHERE emp_id = %s
                    """,
                    (
                        d["emp_pnom"], d["emp_pape"], d["emp_cel"], d["emp_correo"],
                        d["cargo"], d["salario"], d["fecha_ingreso"], d["estado"], d["emp_id"],
                    ),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_empleado(self, emp_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM empleado WHERE emp_id = %s", (emp_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 4. PROFESOR --------------------
    def listar_profesores(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT p.emp_id, CONCAT(e.emp_pnom, ' ', e.emp_pape) AS nombre_completo,
                           p.especialidad, p.titulo_academico, p.categoria,
                           (SELECT COUNT(*) FROM clase c WHERE c.profesor_emp_id = p.emp_id) AS clases_asignadas
                    FROM profesor p
                    INNER JOIN empleado e ON p.emp_id = e.emp_id
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + " WHERE CAST(p.emp_id AS CHAR) LIKE %s OR e.emp_pnom LIKE %s OR e.emp_pape LIKE %s OR p.especialidad LIKE %s ORDER BY p.emp_id",
                        (like, like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY p.emp_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_profesor(self, emp_id: int, especialidad: str, titulo: str, categoria: str) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO profesor (emp_id, especialidad, titulo_academico, categoria) VALUES (%s, %s, %s, %s)",
                    (emp_id, especialidad, titulo, categoria),
                )
            conn.commit()
        finally:
            conn.close()

    def actualizar_profesor(self, emp_id: int, especialidad: str, titulo: str, categoria: str) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE profesor SET especialidad = %s, titulo_academico = %s, categoria = %s WHERE emp_id = %s",
                    (especialidad, titulo, categoria, emp_id),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_profesor(self, emp_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM profesor WHERE emp_id = %s", (emp_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 5. FACULTAD --------------------
    def listar_facultades(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT f.facultad_id, f.nombre, f.ubicacion, f.director_emp_id,
                           CONCAT(e.emp_pnom, ' ', e.emp_pape) AS director_nombre
                    FROM facultad f
                    INNER JOIN profesor p ON f.director_emp_id = p.emp_id
                    INNER JOIN empleado e ON p.emp_id = e.emp_id
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + " WHERE f.nombre LIKE %s OR f.ubicacion LIKE %s OR e.emp_pnom LIKE %s OR e.emp_pape LIKE %s ORDER BY f.facultad_id",
                        (like, like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY f.facultad_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_facultad(self, nombre: str, ubicacion: str, director_emp_id: int) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO facultad (nombre, ubicacion, director_emp_id) VALUES (%s, %s, %s)",
                    (nombre, ubicacion, director_emp_id),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_facultad(self, facultad_id: int, nombre: str, ubicacion: str, director_emp_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE facultad SET nombre = %s, ubicacion = %s, director_emp_id = %s WHERE facultad_id = %s",
                    (nombre, ubicacion, director_emp_id, facultad_id),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_facultad(self, facultad_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM facultad WHERE facultad_id = %s", (facultad_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 6. CURSO --------------------
    def listar_cursos(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT c.curso_id, c.codigo, c.nombre, c.creditos, c.facultad_id,
                           f.nombre AS facultad_nombre
                    FROM curso c
                    INNER JOIN facultad f ON c.facultad_id = f.facultad_id
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + " WHERE c.codigo LIKE %s OR c.nombre LIKE %s OR f.nombre LIKE %s ORDER BY c.curso_id",
                        (like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY c.curso_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_curso(self, codigo: str, nombre: str, creditos: int, facultad_id: int) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO curso (codigo, nombre, creditos, facultad_id) VALUES (%s, %s, %s, %s)",
                    (codigo, nombre, creditos, facultad_id),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_curso(self, curso_id: int, codigo: str, nombre: str, creditos: int, facultad_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE curso SET codigo = %s, nombre = %s, creditos = %s, facultad_id = %s WHERE curso_id = %s",
                    (codigo, nombre, creditos, facultad_id, curso_id),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_curso(self, curso_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM curso WHERE curso_id = %s", (curso_id,))
            conn.commit()
        finally:
            conn.close()

    # -------------------- 7. CLASE --------------------
    def listar_clases(self, filtro: str = "") -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base = """
                    SELECT cl.clase_id, cl.seccion, cl.periodo, cl.horario, cl.cupo_max,
                           cl.curso_id, CONCAT(cur.codigo, ' - ', cur.nombre) AS curso_nombre,
                           cl.profesor_emp_id, CONCAT(e.emp_pnom, ' ', e.emp_pape) AS profesor_nombre,
                           cl.aula_id, a.codigo AS aula_codigo
                    FROM clase cl
                    INNER JOIN curso cur ON cl.curso_id = cur.curso_id
                    INNER JOIN profesor p ON cl.profesor_emp_id = p.emp_id
                    INNER JOIN empleado e ON p.emp_id = e.emp_id
                    INNER JOIN aula a ON cl.aula_id = a.aula_id
                """
                if filtro:
                    like = f"%{filtro}%"
                    cursor.execute(
                        base + """
                        WHERE cl.seccion LIKE %s OR cl.periodo LIKE %s OR cur.nombre LIKE %s
                           OR e.emp_pnom LIKE %s OR e.emp_pape LIKE %s OR a.codigo LIKE %s
                        ORDER BY cl.clase_id
                        """,
                        (like, like, like, like, like, like),
                    )
                else:
                    cursor.execute(base + " ORDER BY cl.clase_id")
                return cursor.fetchall()
        finally:
            conn.close()

    def crear_clase(self, d: Dict) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO clase (seccion, periodo, horario, cupo_max, curso_id, profesor_emp_id, aula_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        d["seccion"], d["periodo"], d["horario"], d["cupo_max"],
                        d["curso_id"], d["profesor_emp_id"], d["aula_id"],
                    ),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_clase(self, clase_id: int, d: Dict) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE clase
                    SET seccion = %s, periodo = %s, horario = %s, cupo_max = %s,
                        curso_id = %s, profesor_emp_id = %s, aula_id = %s
                    WHERE clase_id = %s
                    """,
                    (
                        d["seccion"], d["periodo"], d["horario"], d["cupo_max"],
                        d["curso_id"], d["profesor_emp_id"], d["aula_id"], clase_id,
                    ),
                )
            conn.commit()
        finally:
            conn.close()

    def eliminar_clase(self, clase_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM clase WHERE clase_id = %s", (clase_id,))
            conn.commit()
        finally:
            conn.close()