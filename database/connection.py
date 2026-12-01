from mysql.connector import pooling, Error
from config.settings import Settings

class DatabasePool:
    _pools = {}
    _current_role = "default"

    @classmethod
    def _crear_pool(cls, role_key: str, user: str, password: str):
        cls._pools[role_key] = pooling.MySQLConnectionPool(
            pool_name=f"educore_pool_{role_key}",
            pool_size=5,
            pool_reset_session=True,
            host=Settings.DB_HOST,
            port=Settings.DB_PORT,
            user=user,
            password=password,
            database=Settings.DB_NAME,
        )

    @classmethod
    def initialize(cls):
        cls._current_role = "default"
        if "default" not in cls._pools:
            cls._crear_pool("default", Settings.DB_USER, Settings.DB_PASSWORD)

    @classmethod
    def switch_role(cls, rol: str):
        rol_limpio = rol.strip().lower()
        if rol_limpio == "dba":
            if "dba" not in cls._pools:
                cls._crear_pool("dba", Settings.DB_DBA_USER, Settings.DB_DBA_PASSWORD)
            cls._current_role = "dba"
        elif rol_limpio == "director":
            if "director" not in cls._pools:
                cls._crear_pool("director", Settings.DB_DIR_USER, Settings.DB_DIR_PASSWORD)
            cls._current_role = "director"
        else:
            raise ValueError(f"Rol de base de datos no soportado: {rol}")

    @classmethod
    def reset_to_default(cls):
        cls.initialize()

    @classmethod
    def get_active_mysql_user(cls) -> str:
        if cls._current_role == "dba":
            return f"{Settings.DB_DBA_USER}@{Settings.DB_HOST}"
        if cls._current_role == "director":
            return f"{Settings.DB_DIR_USER}@{Settings.DB_HOST}"
        return f"{Settings.DB_USER}@{Settings.DB_HOST}"

    @classmethod
    def get_connection(cls):
        if cls._current_role not in cls._pools:
            cls.initialize()
        try:
            return cls._pools[cls._current_role].get_connection()
        except Error as e:
            raise ConnectionError(f"No se pudo obtener conexión MySQL ({cls._current_role}): {e}")