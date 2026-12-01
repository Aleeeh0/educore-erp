from datetime import date
from services.academico_service import AcademicoService
from ui.views.crud_base_view import CrudBaseView


class EdificiosView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Edificios",
            pk_key="edificio_id",
            fields=[
                {"key": "nombre", "label": "Nombre del Edificio*", "type": "entry", "placeholder": "Ej. Edificio F - Ciencias"},
                {"key": "ubicacion", "label": "Ubicación*", "type": "entry", "placeholder": "Ej. Campus Norte"},
                {"key": "num_pisos", "label": "Núm. Pisos*", "type": "entry", "placeholder": "Ej. 3", "default": "2"},
            ],
            columns=[
                ("edificio_id", "ID", 70, "center"),
                ("nombre", "Nombre del Edificio", 280, "w"),
                ("ubicacion", "Ubicación", 240, "w"),
                ("num_pisos", "Pisos", 90, "center"),
            ],
            list_fn=svc.listar_edificios,
            create_fn=svc.crear_edificio,
            update_fn=svc.actualizar_edificio,
            delete_fn=svc.eliminar_edificio,
            export_filename="reporte_edificios.xlsx",
            permisos={"create": True, "update": True, "delete": True},
        )


class AulasView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Aulas",
            pk_key="aula_id",
            fields=[
                {"key": "codigo", "label": "Código Aula*", "type": "entry", "placeholder": "Ej. A-204"},
                {"key": "capacidad", "label": "Capacidad*", "type": "entry", "placeholder": "Ej. 30", "default": "30"},
                {"key": "tipo", "label": "Tipo*", "type": "option", "values": ["TEORICA", "LABORATORIO", "AUDITORIO"]},
                {"key": "edificio_id", "label": "Edificio (FK)*", "type": "combo", "options_fn": svc.repo.combo_edificios},
            ],
            columns=[
                ("aula_id", "ID", 65, "center"),
                ("codigo", "Código", 110, "center"),
                ("capacidad", "Capacidad", 100, "center"),
                ("tipo", "Tipo", 140, "center"),
                ("edificio_nombre", "Edificio", 280, "w"),
            ],
            list_fn=svc.listar_aulas,
            create_fn=svc.crear_aula,
            update_fn=svc.actualizar_aula,
            delete_fn=svc.eliminar_aula,
            export_filename="reporte_aulas.xlsx",
            permisos={"create": True, "update": True, "delete": True},
        )


class EmpleadosView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Empleados",
            pk_key="emp_id",
            fields=[
                {"key": "emp_id", "label": "ID Empleado (PK)*", "type": "entry", "placeholder": "Ej. 108", "is_pk": True},
                {"key": "emp_pnom", "label": "Primer Nombre*", "type": "entry", "placeholder": "Ej. Luis"},
                {"key": "emp_pape", "label": "Primer Apellido*", "type": "entry", "placeholder": "Ej. Ortega"},
                {"key": "emp_cel", "label": "Celular*", "type": "entry", "placeholder": "Ej. 9888-1122"},
                {"key": "emp_correo", "label": "Correo Electrónico", "type": "entry", "placeholder": "luis@usap.edu"},
                {"key": "cargo", "label": "Cargo*", "type": "entry", "placeholder": "Ej. Docente / Analista"},
                {"key": "salario", "label": "Salario (L.)*", "type": "entry", "placeholder": "Ej. 28000.00"},
                {"key": "fecha_ingreso", "label": "Fecha Ingreso*", "type": "entry", "default": date.today().isoformat()},
                {"key": "estado", "label": "Estado", "type": "option", "values": ["ACTIVO", "INACTIVO"]},
            ],
            columns=[
                ("emp_id", "ID", 65, "center"),
                ("emp_pnom", "Nombre", 120, "w"),
                ("emp_pape", "Apellido", 120, "w"),
                ("cargo", "Cargo", 160, "w"),
                ("salario", "Salario", 100, "e"),
                ("emp_cel", "Celular", 100, "center"),
                ("fecha_ingreso", "Ingreso", 95, "center"),
                ("estado", "Estado", 85, "center"),
            ],
            list_fn=svc.listar_empleados,
            create_fn=svc.crear_empleado,
            update_fn=svc.actualizar_empleado,
            delete_fn=svc.eliminar_empleado,
            export_filename="reporte_empleados.xlsx",
            permisos={"create": True, "update": True, "delete": True},
        )


class ProfesoresView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        es_dba = sesion["rol"] == "dba"
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Profesores",
            pk_key="emp_id",
            fields=[
                {"key": "emp_id", "label": "Empleado (PK / FK)*", "type": "combo", "options_fn": svc.repo.combo_empleados, "is_pk": True},
                {"key": "especialidad", "label": "Especialidad*", "type": "entry", "placeholder": "Ej. Bases de Datos"},
                {"key": "titulo_academico", "label": "Título Académico*", "type": "entry", "placeholder": "Ej. MSc. Ingeniería"},
                {"key": "categoria", "label": "Categoría*", "type": "option", "values": ["TITULAR", "ASOCIADO", "AUXILIAR"]},
            ],
            columns=[
                ("emp_id", "ID Emp.", 75, "center"),
                ("nombre_completo", "Nombre del Profesor", 200, "w"),
                ("especialidad", "Especialidad", 200, "w"),
                ("titulo_academico", "Título Académico", 220, "w"),
                ("categoria", "Categoría", 100, "center"),
                ("clases_asignadas", "Clases (Máx 5)", 110, "center"),
            ],
            list_fn=svc.listar_profesores,
            create_fn=svc.crear_profesor,
            update_fn=svc.actualizar_profesor,
            delete_fn=svc.eliminar_profesor,
            export_filename="reporte_profesores.xlsx",
            permisos={"create": es_dba, "update": es_dba, "delete": es_dba},
            nota_permiso="" if es_dba else "Permiso Director: Solo Consulta (Ingresar, Modificar y Eliminar bloqueados)",
        )


class FacultadesView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Facultades",
            pk_key="facultad_id",
            fields=[
                {"key": "nombre", "label": "Nombre de la Facultad*", "type": "entry", "placeholder": "Ej. Facultad de Arquitectura"},
                {"key": "ubicacion", "label": "Ubicación*", "type": "entry", "placeholder": "Ej. Edificio B - Nivel 2"},
                {"key": "director_emp_id", "label": "Profesor Director (1:1)*", "type": "combo", "options_fn": svc.repo.combo_profesores},
            ],
            columns=[
                ("facultad_id", "ID", 65, "center"),
                ("nombre", "Facultad", 280, "w"),
                ("ubicacion", "Ubicación", 200, "w"),
                ("director_emp_id", "ID Dir.", 75, "center"),
                ("director_nombre", "Director Asignado", 210, "w"),
            ],
            list_fn=svc.listar_facultades,
            create_fn=svc.crear_facultad,
            update_fn=svc.actualizar_facultad,
            delete_fn=svc.eliminar_facultad,
            export_filename="reporte_facultades.xlsx",
            permisos={"create": True, "update": True, "delete": True},
        )


class CursosView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Cursos",
            pk_key="curso_id",
            fields=[
                {"key": "codigo", "label": "Código Curso*", "type": "entry", "placeholder": "Ej. SIS-505"},
                {"key": "nombre", "label": "Nombre del Curso*", "type": "entry", "placeholder": "Ej. Base de Datos II"},
                {"key": "creditos", "label": "Créditos*", "type": "entry", "default": "4"},
                {"key": "facultad_id", "label": "Facultad (FK)*", "type": "combo", "options_fn": svc.repo.combo_facultades},
            ],
            columns=[
                ("curso_id", "ID", 65, "center"),
                ("codigo", "Código", 100, "center"),
                ("nombre", "Nombre del Curso", 280, "w"),
                ("creditos", "Créditos", 85, "center"),
                ("facultad_nombre", "Facultad", 250, "w"),
            ],
            list_fn=svc.listar_cursos,
            create_fn=svc.crear_curso,
            update_fn=svc.actualizar_curso,
            delete_fn=svc.eliminar_curso,
            export_filename="reporte_cursos.xlsx",
            permisos={"create": True, "update": True, "delete": True},
        )


class ClasesView(CrudBaseView):
    def __init__(self, master, sesion: dict):
        svc = AcademicoService()
        es_dba = sesion["rol"] == "dba"
        super().__init__(
            master=master,
            sesion=sesion,
            titulo="Gestión de Clases (Límite 5 por Profesor)",
            pk_key="clase_id",
            fields=[
                {"key": "seccion", "label": "Sección*", "type": "entry", "placeholder": "Ej. S-04"},
                {"key": "periodo", "label": "Periodo*", "type": "entry", "default": "2026-Q3"},
                {"key": "horario", "label": "Horario*", "type": "entry", "placeholder": "Ej. Mar-Jue 19:40-21:10"},
                {"key": "cupo_max", "label": "Cupo Máx.*", "type": "entry", "default": "30"},
                {"key": "curso_id", "label": "Curso (FK)*", "type": "combo", "options_fn": svc.repo.combo_cursos},
                {"key": "profesor_emp_id", "label": "Profesor (Máx 5)*", "type": "combo", "options_fn": svc.repo.combo_profesores},
                {"key": "aula_id", "label": "Aula (FK)*", "type": "combo", "options_fn": svc.repo.combo_aulas},
            ],
            columns=[
                ("clase_id", "ID", 50, "center"),
                ("seccion", "Sec.", 65, "center"),
                ("periodo", "Periodo", 80, "center"),
                ("curso_nombre", "Curso", 230, "w"),
                ("profesor_nombre", "Profesor", 160, "w"),
                ("aula_codigo", "Aula", 70, "center"),
                ("horario", "Horario", 170, "w"),
                ("cupo_max", "Cupo", 55, "center"),
            ],
            list_fn=svc.listar_clases,
            create_fn=svc.crear_clase,
            update_fn=svc.actualizar_clase,
            delete_fn=svc.eliminar_clase,
            export_filename="reporte_clases.xlsx",
            permisos={"create": True, "update": es_dba, "delete": es_dba},
            nota_permiso="" if es_dba else "Permiso Director: Ingresar y Consultar (Modificar y Eliminar bloqueados)",
        )