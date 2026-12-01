from typing import List, Dict
from database.connection import DatabasePool
from models.matricula import Matricula

class MatriculaRepository:
    def listar(self, filtro: str = "") -> List[Matricula]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                base_sql = """
                    SELECT m.mat_id, m.mat_fecha, m.estud_cod, m.clase_id, m.periodo, m.estado,
                           CONCAT(e.estud_pnom, ' ', e.estud_pape) AS estudiante_nombre,
                           CONCAT(cur.codigo, ' - ', cur.nombre, ' (', cl.seccion, ')') AS clase_detalle
                    FROM matricula m
                    INNER JOIN estudiante e ON m.estud_cod = e.estud_cod
                    INNER JOIN clase cl ON m.clase_id = cl.clase_id
                    INNER JOIN curso cur ON cl.curso_id = cur.curso_id
                """
                if filtro:
                    sql = base_sql + """
                        WHERE CAST(m.mat_id AS CHAR) LIKE %s
                           OR CAST(m.estud_cod AS CHAR) LIKE %s
                           OR e.estud_pnom LIKE %s
                           OR e.estud_pape LIKE %s
                           OR cur.nombre LIKE %s
                           OR cl.seccion LIKE %s
                           OR m.periodo LIKE %s
                        ORDER BY m.mat_id DESC
                    """
                    like = f"%{filtro}%"
                    cursor.execute(sql, (like, like, like, like, like, like, like))
                else:
                    cursor.execute(base_sql + " ORDER BY m.mat_id DESC")

                return [
                    Matricula(
                        mat_id=r["mat_id"],
                        mat_fecha=str(r["mat_fecha"]),
                        estud_cod=r["estud_cod"],
                        clase_id=r["clase_id"],
                        periodo=r["periodo"],
                        estado=r["estado"],
                        estudiante_nombre=r["estudiante_nombre"],
                        clase_detalle=r["clase_detalle"],
                    )
                    for r in cursor.fetchall()
                ]
        finally:
            conn.close()

    def listar_clases_para_combo(self) -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT cl.clase_id,
                           CONCAT(cl.clase_id, ' - ', cur.codigo, ' ', cur.nombre, ' [', cl.seccion, ']') AS etiqueta
                    FROM clase cl
                    INNER JOIN curso cur ON cl.curso_id = cur.curso_id
                    ORDER BY cl.clase_id ASC
                """)
                return cursor.fetchall()
        finally:
            conn.close()

    def crear(self, mat: Matricula) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO matricula (mat_fecha, estud_cod, clase_id, periodo, estado)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (mat.mat_fecha, mat.estud_cod, mat.clase_id, mat.periodo, mat.estado))
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar(self, mat: Matricula) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = """
                    UPDATE matricula
                    SET mat_fecha = %s, estud_cod = %s, clase_id = %s, periodo = %s, estado = %s
                    WHERE mat_id = %s
                """
                cursor.execute(sql, (mat.mat_fecha, mat.estud_cod, mat.clase_id, mat.periodo, mat.estado, mat.mat_id))
            conn.commit()
        finally:
            conn.close()

    def eliminar(self, mat_id: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM matricula WHERE mat_id = %s", (mat_id,))
            conn.commit()
        finally:
            conn.close()

    def obtener_metricas(self) -> Dict[str, int]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM estudiante WHERE estado = 'ACTIVO'")
                estudiantes_activos = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM matricula WHERE estado = 'VIGENTE'")
                matriculas_vigentes = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*) FROM matricula
                    WHERE estado = 'VIGENTE'
                      AND MONTH(mat_fecha) = MONTH(CURDATE())
                      AND YEAR(mat_fecha) = YEAR(CURDATE())
                """)
                matriculas_mes = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM bitacora")
                total_eventos = cursor.fetchone()[0]

                return {
                    "estudiantes_activos": estudiantes_activos,
                    "matriculas_vigentes": matriculas_vigentes,
                    "matriculas_mes": matriculas_mes,
                    "total_eventos": total_eventos,
                }
        finally:
            conn.close()