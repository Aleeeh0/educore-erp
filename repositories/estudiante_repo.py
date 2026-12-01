from typing import List
from database.connection import DatabasePool
from models.estudiante import Estudiante

class EstudianteRepository:
    def listar_activos(self, filtro: str = "") -> List[Estudiante]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                if filtro:
                    sql = """
                        SELECT estud_cod, estud_pnom, estud_pape, estud_cel, estud_correo, estado
                        FROM estudiante
                        WHERE CAST(estud_cod AS CHAR) LIKE %s
                           OR estud_pnom LIKE %s
                           OR estud_pape LIKE %s
                           OR estud_correo LIKE %s
                        ORDER BY estud_cod ASC
                    """
                    like = f"%{filtro}%"
                    cursor.execute(sql, (like, like, like, like))
                else:
                    sql = """
                        SELECT estud_cod, estud_pnom, estud_pape, estud_cel, estud_correo, estado
                        FROM estudiante
                        ORDER BY estud_cod ASC
                    """
                    cursor.execute(sql)
                return [Estudiante(**row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def crear(self, est: Estudiante) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO estudiante (estud_cod, estud_pnom, estud_pape, estud_cel, estud_correo, estado)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (est.estud_cod, est.estud_pnom, est.estud_pape, est.estud_cel, est.estud_correo, est.estado))
            conn.commit()
        finally:
            conn.close()

    def actualizar(self, est: Estudiante) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = """
                    UPDATE estudiante
                    SET estud_pnom = %s, estud_pape = %s, estud_cel = %s, estud_correo = %s, estado = %s
                    WHERE estud_cod = %s
                """
                cursor.execute(sql, (est.estud_pnom, est.estud_pape, est.estud_cel, est.estud_correo, est.estado, est.estud_cod))
            conn.commit()
        finally:
            conn.close()

    def eliminar(self, estud_cod: int) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM estudiante WHERE estud_cod = %s", (estud_cod,))
            conn.commit()
        finally:
            conn.close()