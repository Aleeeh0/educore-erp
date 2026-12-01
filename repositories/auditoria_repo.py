from typing import List, Dict
from database.connection import DatabasePool

class AuditoriaRepository:
    def registrar(self, username: str, accion: str, tabla_afectada: str, detalle: str) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO bitacora (username, accion, tabla_afectada, detalle)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (username, accion, tabla_afectada, detalle[:255]))
            conn.commit()
        finally:
            conn.close()

    def listar_ultimos(self, limite: int = 100) -> List[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                sql = """
                    SELECT log_id, username, accion, tabla_afectada, detalle, fecha
                    FROM bitacora
                    ORDER BY fecha DESC
                    LIMIT %s
                """
                cursor.execute(sql, (limite,))
                return cursor.fetchall()
        finally:
            conn.close()