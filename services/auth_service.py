import bcrypt
from typing import Optional, Dict
from database.connection import DatabasePool

class AuthService:
    def inicializar_usuarios_demo(self) -> None:
        """Crea dba y director cifrados con bcrypt si la tabla usuarios está vacía."""
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM usuarios")
                if cursor.fetchone()[0] == 0:
                    usuarios_base = [
                        ("dba", "admin123", "dba"),
                        ("director", "dir123", "director"),
                    ]
                    for user, pwd, rol in usuarios_base:
                        hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                        cursor.execute(
                            "INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
                            (user, hashed, rol),
                        )
                    conn.commit()
        finally:
            conn.close()

    def autenticar(self, username: str, password: str) -> Optional[Dict]:
        conn = DatabasePool.get_connection()
        try:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT user_id, username, password_hash, rol FROM usuarios WHERE username = %s AND activo = TRUE",
                    (username.strip(),),
                )
                row = cursor.fetchone()
                if row and bcrypt.checkpw(password.encode("utf-8"), row["password_hash"].encode("utf-8")):
                    return {"user_id": row["user_id"], "username": row["username"], "rol": row["rol"]}
                return None
        finally:
            conn.close()