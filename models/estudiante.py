from dataclasses import dataclass
from typing import Optional

@dataclass
class Estudiante:
    estud_cod: int
    estud_pnom: str
    estud_pape: str
    estud_cel: str
    estud_correo: Optional[str] = None
    estado: str = "ACTIVO"