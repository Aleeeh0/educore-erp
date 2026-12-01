import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "usap_universidad")

    # Usuarios reales de MySQL según rol RBAC
    DB_DBA_USER = os.getenv("DB_DBA_USER", "usr_dba")
    DB_DBA_PASSWORD = os.getenv("DB_DBA_PASSWORD", "DbaPass2026!")
    DB_DIR_USER = os.getenv("DB_DIR_USER", "usr_director")
    DB_DIR_PASSWORD = os.getenv("DB_DIR_PASSWORD", "DirPass2026!")

    APP_NAME = os.getenv("APP_NAME", "EduCore ERP - Gestión Universitaria")
    MYSQLDUMP_PATH = os.getenv("MYSQLDUMP_PATH", "mysqldump")
    BACKUPS_DIR = BASE_DIR / "backups"
    LOGS_DIR = BASE_DIR / "logs"

Settings.BACKUPS_DIR.mkdir(exist_ok=True)
Settings.LOGS_DIR.mkdir(exist_ok=True)