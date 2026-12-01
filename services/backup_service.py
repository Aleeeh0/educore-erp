import os
import subprocess
from datetime import datetime
from pathlib import Path
from config.settings import Settings
from repositories.auditoria_repo import AuditoriaRepository
from config.logger import get_logger

logger = get_logger(__name__)

class BackupService:
    def __init__(self):
        self.auditoria = AuditoriaRepository()

    def generar_respaldo(self, usuario_actual: str) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = Settings.BACKUPS_DIR / f"backup_{Settings.DB_NAME}_{timestamp}.sql"

        cmd = [
            Settings.MYSQLDUMP_PATH,
            f"--host={Settings.DB_HOST}",
            f"--port={Settings.DB_PORT}",
            f"--user={Settings.DB_USER}",
            "--routines",
            "--triggers",
            "--single-transaction",
            Settings.DB_NAME,
        ]

        env = os.environ.copy()
        env["MYSQL_PWD"] = Settings.DB_PASSWORD

        try:
            with open(archivo, "w", encoding="utf-8") as salida:
                resultado = subprocess.run(
                    cmd,
                    stdout=salida,
                    stderr=subprocess.PIPE,
                    env=env,
                    text=True,
                    check=True,
                )
            self.auditoria.registrar(
                usuario_actual, "BACKUP", Settings.DB_NAME,
                f"Generó respaldo: {archivo.name}"
            )
            return archivo
        except FileNotFoundError:
            logger.error("No se encontró mysqldump en: %s", Settings.MYSQLDUMP_PATH)
            raise RuntimeError(
                f"No se encontró mysqldump en:\n{Settings.MYSQLDUMP_PATH}\nVerifica MYSQLDUMP_PATH en tu archivo .env."
            )
        except subprocess.CalledProcessError as e:
            if archivo.exists():
                archivo.unlink()
            logger.error("Error ejecutando mysqldump: %s", e.stderr)
            raise RuntimeError(f"Error al generar respaldo:\n{e.stderr}")