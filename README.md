cat << 'EOF' > README.md
# EduCore ERP — Sistema de Gestión Universitaria

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat&logo=mysql&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-1F6FEB?style=flat)
![Security](https://img.shields.io/badge/Security-RBAC%20%2B%20bcrypt-238636?style=flat)

**EduCore ERP** es una aplicación de escritorio para la administración académica universitaria desarrollada en **Python** y **MySQL 8.0**. Implementa un modelo relacional normalizado en Tercera Forma Normal (3FN) con **11 tablas** (9 académicas + seguridad y auditoría), **arquitectura desacoplada en 4 capas**, reglas de negocio aplicadas directamente en el motor de base de datos mediante **triggers y restricciones** y control de acceso basado en roles (**RBAC**) con usuarios reales en MySQL (`GRANT`).

---

## Características Principales

- **Arquitectura en 4 capas:** Separación estricta entre Presentación (`ui`), Lógica de Negocio (`services`), Acceso a Datos (`repositories`) y Modelos (`models`). La interfaz no ejecuta consultas SQL directas.
- **RBAC real en dos niveles (App + MySQL):** Al iniciar sesión, el *Connection Pool* cambia dinámicamente al usuario de MySQL correspondiente (`usr_dba` o `usr_director`), haciendo que el servidor aplique los privilegios `GRANT` incluso fuera de la UI.
- **Reglas de negocio en base de datos:**
  - Especialización `1:0..1` entre `empleado` y `profesor` (PK compartida).
  - Relación `1:1` estricta entre `facultad` y su profesor director (`UNIQUE` sobre `director_emp_id`).
  - **Triggers (`BEFORE INSERT` / `BEFORE UPDATE`)** con `SIGNAL SQLSTATE '45000'` que impiden asignar más de **5 clases** a un mismo profesor.
  - Integridad referencial con `ON UPDATE CASCADE` y `ON DELETE RESTRICT`.
- **Seguridad y trazabilidad:** Contraseñas cifradas con `bcrypt`, consultas SQL parametrizadas contra inyección SQL, credenciales aisladas en `.env` y registro automático de operaciones en `bitacora`.
- **Operación DBA integrada:** Gestión de cuentas de usuario, respaldos consistentes en un clic mediante `mysqldump` (`--single-transaction --routines --triggers`), dashboard con métricas KPI en tiempo real y exportación de reportes a Excel (`.xlsx`).

---

## Arquitectura del Proyecto

```text
educore_erp/
├── config/          # Carga de variables .env (settings.py) y logging
├── database/        # Connection Pooling dinámico por rol, schema.sql y seed.sql
├── models/          # Dataclasses de entidades de dominio
├── repositories/    # Consultas SQL parametrizadas (CRUD y JOINs)
├── services/        # Validaciones, bcrypt, backups mysqldump, Excel y auditoría
├── ui/              # Interfaz oscura en CustomTkinter y plantilla CrudBaseView
│   └── views/       # Dashboard, 9 módulos académicos y Panel de Administración DBA
├── .env.example     # Plantilla de variables de entorno
├── requirements.txt # Dependencias de Python
└── main.py          # Punto de entrada y flujo de autenticación
```

---

## Modelo de Base de Datos (MySQL 8.0)

```mermaid
erDiagram
    EMPLEADO ||--o| PROFESOR : "es (1:0..1)"
    PROFESOR ||--o| FACULTAD : "dirige (1:1 UK)"
    FACULTAD ||--o{ CURSO : "ofrece (1:N)"
    CURSO ||--o{ CLASE : "tiene (1:N)"
    PROFESOR ||--o{ CLASE : "imparte max 5 (Trigger)"
    EDIFICIO ||--o{ AULA : "contiene (1:N)"
    AULA ||--o{ CLASE : "aloja (1:N)"
    CLASE ||--o{ MATRICULA : "recibe (1:N)"
    ESTUDIANTE ||--o{ MATRICULA : "realiza (1:N)"
    USUARIOS ||..o{ BITACORA : "registra auditoria"
```

### Matriz de Privilegios (`GRANT` en MySQL)

| Módulo / Tabla | `usr_dba@localhost` (DBA) | `usr_director@localhost` (Director) |
| :--- | :--- | :--- |
| **Estudiantes** (`estudiante`) | `SELECT`, `INSERT`, `UPDATE`, `DELETE` | `SELECT`, `INSERT`, `UPDATE` *(Eliminar bloqueado)* |
| **Clases** (`clase`) | `SELECT`, `INSERT`, `UPDATE`, `DELETE` | `SELECT`, `INSERT` *(Modificar y Eliminar bloqueados)* |
| **Profesores** (`profesor`) | `SELECT`, `INSERT`, `UPDATE`, `DELETE` | `SELECT` *(Solo consulta)* |
| **Resto de tablas académicas** | Control total (`ALL PRIVILEGES`) | `SELECT` mínimo para combos FK y métricas |
| **Administración DBA y Backups** | Acceso completo | Oculto y sin privilegios |

---

## Instalación y Ejecución Local

### 1. Requisitos previos
- Python 3.11 o superior
- MySQL Server 8.0 (con `mysql` y `mysqldump` disponibles)

### 2. Clonar el repositorio e instalar dependencias

```bash
git clone https://github.com/Aleeeh0/educore-erp.git
cd educore-erp
pip install -r requirements.txt
```

### 3. Crear la base de datos, triggers, usuarios y datos de prueba
Desde la raíz del proyecto, ejecuta `schema.sql` y `seed.sql` en MySQL 8.0:

**En Windows (PowerShell):**

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p --default-character-set=utf8mb4 -e "SOURCE database/schema.sql; SOURCE database/seed.sql;"
```

**En Linux / macOS:**

```bash
mysql -u root -p --default-character-set=utf8mb4 -e "SOURCE database/schema.sql; SOURCE database/seed.sql;"
```

### 4. Configurar variables de entorno
Copia `.env.example` a `.env` y coloca tu contraseña de `root` (en Windows puedes indicar la ruta exacta de `mysqldump.exe` en `MYSQLDUMP_PATH`):

```bash
cp .env.example .env
```

### 5. Ejecutar la aplicación

```bash
python main.py
```

---

## Credenciales Demo

Al arrancar por primera vez, el sistema inicializa automáticamente dos cuentas cifradas con `bcrypt`:

| Rol | Usuario App | Contraseña App | Usuario MySQL asignado |
| :--- | :--- | :--- | :--- |
| **DBA** | `dba` | `admin123` | `usr_dba@localhost` |
| **Director** | `director` | `dir123` | `usr_director@localhost` |

---

## Autor

**Ermel Valarezo** — Estudiante de Ingeniería en Tecnologías Computacionales (USAP)  
GitHub: [@Aleeeh0](https://github.com/Aleeeh0)
EOF