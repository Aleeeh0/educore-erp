USE usap_universidad;

-- 1. EDIFICIOS (5 registros)
INSERT INTO edificio (edificio_id, nombre, ubicacion, num_pisos) VALUES
(1, 'Edificio A - Ingeniería',     'Campus Norte',  4),
(2, 'Edificio B - Negocios',       'Campus Central', 3),
(3, 'Edificio C - Administración', 'Campus Central', 3),
(4, 'Edificio D - Laboratorios',   'Campus Oeste',   2),
(5, 'Edificio E - Postgrados',     'Campus Sur',     5);

-- 2. AULAS (6 registros)
INSERT INTO aula (aula_id, codigo, capacidad, tipo, edificio_id) VALUES
(1, 'A-101', 35, 'TEORICA',     1),
(2, 'D-201', 25, 'LABORATORIO', 4),
(3, 'D-202', 25, 'LABORATORIO', 4),
(4, 'B-105', 40, 'TEORICA',     2),
(5, 'C-301', 30, 'TEORICA',     3),
(6, 'E-501', 80, 'AUDITORIO',   5);

-- 3. EMPLEADOS (7 registros: 5 serán profesores y 2 son personal administrativo)
INSERT INTO empleado (emp_id, emp_pnom, emp_pape, emp_cel, emp_correo, cargo, salario, fecha_ingreso, estado) VALUES
(101, 'Roberto',  'Gómez',     '9811-2201', 'roberto.gomez@usap.edu',     'Docente / Director', 38000.00, '2019-02-10', 'ACTIVO'),
(102, 'Mariela',  'Funes',     '9822-3302', 'mariela.funes@usap.edu',     'Docente / Director', 37500.00, '2020-01-15', 'ACTIVO'),
(103, 'Héctor',   'Vásquez',   '9833-4403', 'hector.vasquez@usap.edu',    'Docente / Director', 36000.00, '2018-08-20', 'ACTIVO'),
(104, 'Patricia', 'Lagos',     '9844-5504', 'patricia.lagos@usap.edu',    'Docente / Director', 35500.00, '2021-05-03', 'ACTIVO'),
(105, 'Óscar',    'Aníbal',    '9855-6605', 'oscar.anibal@usap.edu',      'Docente / Director', 36500.00, '2017-09-01', 'ACTIVO'),
(106, 'Elena',    'Paz',       '9866-7706', 'elena.paz@usap.edu',         'Asistente Registro', 18500.00, '2022-03-12', 'ACTIVO'),
(107, 'Jorge',    'Suazo',     '9877-8807', 'jorge.suazo@usap.edu',       'Soporte Técnico',    21000.00, '2023-07-18', 'ACTIVO');

-- 4. PROFESORES (5 registros vinculados a empleado)
INSERT INTO profesor (emp_id, especialidad, titulo_academico, categoria) VALUES
(101, 'Ingeniería de Software',     'MSc. Ciencias Computacionales', 'TITULAR'),
(102, 'Finanzas Corporativas',      'MBA Dirección Empresarial',     'TITULAR'),
(103, 'Gestión de Proyectos',       'MSc. Administración',           'ASOCIADO'),
(104, 'Optimización de Procesos',   'Ing. Industrial Senior',        'ASOCIADO'),
(105, 'Derecho Mercantil',          'Máster en Derecho Empresarial', 'TITULAR');

-- 5. FACULTADES (5 registros; cada profesor dirige exactamente 1 facultad)
INSERT INTO facultad (facultad_id, nombre, ubicacion, director_emp_id) VALUES
(1, 'Facultad de Sistemas',                'Edificio A - Nivel 2', 101),
(2, 'Facultad de Negocios',                'Edificio B - Nivel 1', 102),
(3, 'Facultad de Administración',          'Edificio C - Nivel 2', 103),
(4, 'Facultad de Ingeniería Industrial',   'Edificio A - Nivel 3', 104),
(5, 'Facultad de Ciencias Jurídicas',      'Edificio E - Nivel 1', 105);

-- 6. CURSOS (7 registros: incluye los ejemplos de Sistemas + otras facultades)
INSERT INTO curso (curso_id, codigo, nombre, creditos, facultad_id) VALUES
(1, 'SIS-101', 'Programación Estructurada',   4, 1),
(2, 'SIS-202', 'Estructuras de Datos',        4, 1),
(3, 'SIS-303', 'Desarrollo de Aplicaciones',  4, 1),
(4, 'SIS-404', 'Lenguajes de Programación',   4, 1),
(5, 'NEG-101', 'Contabilidad Gerencial',      3, 2),
(6, 'ADM-201', 'Administración Estratégica',  3, 3),
(7, 'IND-301', 'Investigación de Operaciones',4, 4);

-- 7. CLASES (6 registros; ningún profesor supera 5 clases)
INSERT INTO clase (clase_id, seccion, periodo, horario, cupo_max, curso_id, profesor_emp_id, aula_id) VALUES
(1, 'S-01', '2026-Q3', 'Lun-Mie 18:00-19:30', 25, 1, 101, 2),
(2, 'S-02', '2026-Q3', 'Mar-Jue 18:00-19:30', 25, 2, 101, 3),
(3, 'S-03', '2026-Q3', 'Lun-Mie 19:40-21:10', 25, 3, 101, 2),
(4, 'N-01', '2026-Q3', 'Mar-Jue 17:00-18:30', 35, 5, 102, 4),
(5, 'A-01', '2026-Q3', 'Sab 08:00-11:00',     30, 6, 103, 5),
(6, 'I-01', '2026-Q3', 'Lun-Mie 16:00-17:30', 30, 7, 104, 1);

-- 8. ESTUDIANTES (6 registros)
INSERT INTO estudiante (estud_cod, estud_pnom, estud_pape, estud_cel, estud_correo, estado) VALUES
(2026001, 'Carlos',   'Martínez',  '9845-2130', 'carlos.martinez@usap.edu',  'ACTIVO'),
(2026002, 'Sofía',    'Hernández', '9712-4489', 'sofia.hernandez@usap.edu',  'ACTIVO'),
(2026003, 'Diego',    'Pineda',    '3356-8901', 'diego.pineda@usap.edu',     'ACTIVO'),
(2026004, 'Valeria',  'Mejía',     '8890-1542', 'valeria.mejia@usap.edu',    'ACTIVO'),
(2026005, 'Andrés',   'Castro',    '9923-6074', 'andres.castro@usap.edu',    'ACTIVO'),
(2026006, 'Camila',   'Rodríguez', '9614-3321', 'camila.rodriguez@usap.edu', 'ACTIVO');

-- 9. MATRICULAS (6 registros vinculados a estudiante y clase)
INSERT INTO matricula (mat_id, mat_fecha, estud_cod, clase_id, periodo, estado) VALUES
(1, '2026-11-02', 2026001, 1, '2026-Q3', 'VIGENTE'),
(2, '2026-11-03', 2026001, 2, '2026-Q3', 'VIGENTE'),
(3, '2026-11-05', 2026002, 1, '2026-Q3', 'VIGENTE'),
(4, '2026-11-08', 2026003, 4, '2026-Q3', 'VIGENTE'),
(5, '2026-11-12', 2026004, 5, '2026-Q3', 'VIGENTE'),
(6, '2026-11-18', 2026005, 6, '2026-Q3', 'VIGENTE');

-- 10. BITACORA (5 registros iniciales)
INSERT INTO bitacora (username, accion, tabla_afectada, detalle) VALUES
('dba',      'SEED',   'edificio',   'Carga inicial de 5 edificios del campus'),
('dba',      'SEED',   'facultad',   'Asignación 1:1 de directores a las 5 facultades'),
('dba',      'SEED',   'curso',      'Registro del plan de cursos base 2026-Q3'),
('director', 'INSERT', 'clase',      'Apertura de secciones iniciales del trimestre 2026-Q3'),
('director', 'INSERT', 'matricula',  'Registro inicial de matrículas estudiantiles');