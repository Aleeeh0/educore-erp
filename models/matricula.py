from dataclasses import dataclass
from typing import Optional

@dataclass
class Matricula:
    estud_cod: int
    clase_id: int
    mat_fecha: str
    periodo: str = "2026-Q3"
    estado: str = "VIGENTE"
    mat_id: Optional[int] = None
    estudiante_nombre: Optional[str] = None
    clase_detalle: Optional[str] = None