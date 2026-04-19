# system_state.py
from enum import Enum, auto

class EstadoSistema(Enum):
    ESPERANDO_USUARIO = auto()
    PANEL_ACTIVO = auto()
    ESCUCHANDO_VOZ = auto()
    ACCESO_CONCEDIDO = auto()
    ACCESO_DENEGADO = auto()
    ALARMA = auto()