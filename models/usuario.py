from dataclasses import dataclass

@dataclass
class Usuario:
    user_id: int
    username: str
    rol: str
    activo: bool = True