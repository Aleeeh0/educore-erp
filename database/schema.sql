DROP DATABASE IF EXISTS usap_universidad;

CREATE DATABASE usap_universidad
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE usap_universidad;

-- ============================================================
-- 1. INFRAESTRUCTURA: EDIFICIO Y AULA (1:N)
-- ============================================================
CREATE TABLE edificio (
    edificio_id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(60) NOT NULL UNIQUE,
    ubicacion VARCHAR(100) NOT NULL,
    num_pisos INT NOT NULL DEFAULT 1
);

CREATE TABLE aula (
    aula_id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    capacidad INT NOT NULL,
    tipo ENUM('TEORICA', 'LABORATORIO', 'AUDITORIO') DEFAULT 'TEORICA',
    edificio_id INT NOT NULL,
    CONSTRAINT fk_aula_edificio
        FOREIGN KEY (edificio_id) REFERENCES edificio(edificio_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================================
-- 2. PERSONAL: EMPLEADO -> PROFESOR (Especialización 1:0..1)
--    Un profesor es un empleado; un empleado puede ser profesor.
-- ============================================================
CREATE TABLE empleado (
    emp_id INT PRIMARY KEY,
    emp_pnom VARCHAR(50) NOT NULL,
    emp_pape VARCHAR(50) NOT NULL,
    emp_cel VARCHAR(15) NOT NULL,
    emp_correo VARCHAR(100) UNIQUE,
    cargo VARCHAR(50) NOT NULL,
    salario DECIMAL(10,2) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    estado ENUM('ACTIVO', 'INACTIVO') DEFAULT 'ACTIVO'
);

CREATE TABLE profesor (
    emp_id INT PRIMARY KEY,
    especialidad VARCHAR(80) NOT NULL,
    titulo_academico VARCHAR(80) NOT NULL,
    categoria ENUM('TITULAR', 'ASOCIADO', 'AUXILIAR') DEFAULT 'ASOCIADO',
    CONSTRAINT fk_profesor_empleado
        FOREIGN KEY (emp_id) REFERENCES empleado(emp_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================================
-- 3. ESTRUCTURA ACADEMICA: FACULTAD Y CURSO
--    Cada facultad es dirigida por un profesor (1:1 con UNIQUE).
-- ============================================================
CREATE TABLE facultad (
    facultad_id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    ubicacion VARCHAR(100) NOT NULL,
    director_emp_id INT NOT NULL UNIQUE,
    CONSTRAINT fk_facultad_director
        FOREIGN KEY (director_emp_id) REFERENCES profesor(emp_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE curso (
    curso_id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    creditos INT NOT NULL DEFAULT 4,
    facultad_id INT NOT NULL,
    CONSTRAINT fk_curso_facultad
        FOREIGN KEY (facultad_id) REFERENCES facultad(facultad_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================================
-- 4. OFERTA ACADEMICA: CLASE
--    Conecta Curso (N:1), Profesor (N:1, máx 5) y Aula (N:1).
-- ============================================================
CREATE TABLE clase (
    clase_id INT AUTO_INCREMENT PRIMARY KEY,
    seccion VARCHAR(15) NOT NULL,
    periodo VARCHAR(20) NOT NULL DEFAULT '2026-Q3',
    horario VARCHAR(60) NOT NULL,
    cupo_max INT NOT NULL DEFAULT 30,
    curso_id INT NOT NULL,
    profesor_emp_id INT NOT NULL,
    aula_id INT NOT NULL,
    CONSTRAINT fk_clase_curso
        FOREIGN KEY (curso_id) REFERENCES curso(curso_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_clase_profesor
        FOREIGN KEY (profesor_emp_id) REFERENCES profesor(emp_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_clase_aula
        FOREIGN KEY (aula_id) REFERENCES aula(aula_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================================
-- 5. ALUMNOS: ESTUDIANTE Y MATRICULA
--    Un estudiante se matricula en varias clases/trimestres;
--    una clase tiene muchas matrículas.
-- ============================================================
CREATE TABLE estudiante (
    estud_cod INT PRIMARY KEY,
    estud_pnom VARCHAR(50) NOT NULL,
    estud_pape VARCHAR(50) NOT NULL,
    estud_cel VARCHAR(15) NOT NULL,
    estud_correo VARCHAR(100) UNIQUE,
    estado ENUM('ACTIVO', 'INACTIVO') DEFAULT 'ACTIVO',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE matricula (
    mat_id INT AUTO_INCREMENT PRIMARY KEY,
    mat_fecha DATE NOT NULL,
    estud_cod INT NOT NULL,
    clase_id INT NOT NULL,
    periodo VARCHAR(20) NOT NULL DEFAULT '2026-Q3',
    estado ENUM('VIGENTE', 'ANULADA') DEFAULT 'VIGENTE',
    CONSTRAINT uq_matricula_est_clase UNIQUE (estud_cod, clase_id),
    CONSTRAINT fk_matricula_estudiante
        FOREIGN KEY (estud_cod) REFERENCES estudiante(estud_cod)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_matricula_clase
        FOREIGN KEY (clase_id) REFERENCES clase(clase_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============================================================
-- 6. SEGURIDAD Y AUDITORIA EMPRESARIAL
-- ============================================================
CREATE TABLE usuarios (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol ENUM('dba', 'director') NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bitacora (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    accion VARCHAR(30) NOT NULL,
    tabla_afectada VARCHAR(50) NOT NULL,
    detalle VARCHAR(255),
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- 7. REGLA DE NEGOCIO: MAXIMO 5 CLASES POR PROFESOR (TRIGGERS)
-- ============================================================
DELIMITER //

CREATE TRIGGER trg_clase_max5_insert
BEFORE INSERT ON clase
FOR EACH ROW
BEGIN
    DECLARE total_clases INT;
    SELECT COUNT(*) INTO total_clases
    FROM clase
    WHERE profesor_emp_id = NEW.profesor_emp_id;

    IF total_clases >= 5 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Regla de negocio: Un profesor no puede impartir más de 5 clases.';
    END IF;
END //

CREATE TRIGGER trg_clase_max5_update
BEFORE UPDATE ON clase
FOR EACH ROW
BEGIN
    DECLARE total_clases INT;
    IF NEW.profesor_emp_id <> OLD.profesor_emp_id THEN
        SELECT COUNT(*) INTO total_clases
        FROM clase
        WHERE profesor_emp_id = NEW.profesor_emp_id;

        IF total_clases >= 5 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Regla de negocio: Un profesor no puede impartir más de 5 clases.';
        END IF;
    END IF;
END //

DELIMITER ;

-- ============================================================
-- 8. USUARIOS REALES Y PRIVILEGIOS EN MYSQL (DBA Y DIRECTOR)
-- ============================================================
DROP USER IF EXISTS 'usr_dba'@'localhost';
DROP USER IF EXISTS 'usr_director'@'localhost';

-- Usuario 1: DBA (Todos los privilegios en todas las tablas)
CREATE USER 'usr_dba'@'localhost' IDENTIFIED BY 'DbaPass2026!';
GRANT ALL PRIVILEGES ON usap_universidad.* TO 'usr_dba'@'localhost' WITH GRANT OPTION;
GRANT PROCESS ON *.* TO 'usr_dba'@'localhost';

-- Usuario 2: Director de Carrera (Privilegios estrictos según rúbrica)
CREATE USER 'usr_director'@'localhost' IDENTIFIED BY 'DirPass2026!';

-- 1) Estudiante: Crear y modificar, NO eliminar
GRANT SELECT, INSERT, UPDATE ON usap_universidad.estudiante TO 'usr_director'@'localhost';
-- 2) Clase: Crear y consultar, NO modificar ni eliminar
GRANT SELECT, INSERT ON usap_universidad.clase TO 'usr_director'@'localhost';
-- 3) Profesor: Solo consultar, NO crear, modificar ni eliminar
GRANT SELECT ON usap_universidad.profesor TO 'usr_director'@'localhost';

-- Permisos mínimos de solo lectura para desplegables (FK), nombres y bitácora del ERP
GRANT SELECT ON usap_universidad.empleado TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.curso TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.aula TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.edificio TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.facultad TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.matricula TO 'usr_director'@'localhost';
GRANT SELECT ON usap_universidad.usuarios TO 'usr_director'@'localhost';
GRANT SELECT, INSERT ON usap_universidad.bitacora TO 'usr_director'@'localhost';

FLUSH PRIVILEGES;