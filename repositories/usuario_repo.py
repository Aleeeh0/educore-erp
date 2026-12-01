from typing import List, Optional
from database.connection import DatabasePool
from models.usuario import Usuario

class UsuarioRepository:
    def listar(self) -> List[Usuario]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT user_id, username, rol, activo FROM usuarios ORDER BY user_id ASC"
                )
                return [
                    Usuario(
                        user_id=r["user_id"],
                        username=r["username"],
                        rol=r["rol"],
                        activo=bool(r["activo"]),
                    )
                    for r in cursor.fetchall()
                ]
        finally:
            conn.close()

    def obtener_por_id(self, user_id: int) -> Optional[Usuario]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT user_id, username, rol, activo FROM usuarios WHERE user_id = %s",
                    (user_id,),
                )
                r = cursor.fetchone()
                if not r:
                    return None
                return Usuario(
                    user_id=r["user_id"],
                    username=r["username"],
                    rol=r["rol"],
                    activo=bool(r["activo"]),
                )
        finally:
            conn.close()

    def crear(self, username: str, password_hash: str, rol: str) -> int:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
                    (username, password_hash, rol),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
            return nuevo_id
        finally:
            conn.close()

    def actualizar_rol(self, user_id: int, rol: str) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE usuarios SET rol = %s WHERE user_id = %s", (rol, user_id))
            conn.commit()
        finally:
            conn.close()

    def actualizar_password(self, user_id: int, password_hash: str) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE usuarios SET password_hash = %s WHERE user_id = %s",
                    (password_hash, user_id),
                )
            conn.commit()
        finally:
            conn.close()

    def cambiar_estado(self, user_id: int, activo: bool) -> None:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE usuarios SET activo = %s WHERE user_id = %s",
                    (activo, user_id),
                )
            conn.commit()
        finally:
            conn.close()