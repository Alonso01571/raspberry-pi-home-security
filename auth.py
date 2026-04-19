# auth.py
from time import time


def crear_estado_auth():
    return {
        "buffer_password": "",
        "fallos": []
    }


def resetear_password(auth_state):
    auth_state["buffer_password"] = ""


def anadir_digito(auth_state, digit):
    auth_state["buffer_password"] += str(digit)


def password_completa(auth_state, longitud_esperada):
    return len(auth_state["buffer_password"]) >= longitud_esperada


def comprobar_password(auth_state, password_correcta):
    correcta = (auth_state["buffer_password"] == password_correcta)
    auth_state["buffer_password"] = ""
    return correcta


def registrar_fallo(auth_state):
    ahora = time()
    auth_state["fallos"].append(ahora)


def limpiar_fallos_antiguos(auth_state, ventana_seg):
    ahora = time()
    auth_state["fallos"] = [
        t for t in auth_state["fallos"]
        if ahora - t <= ventana_seg
    ]


def debe_activar_alarma(auth_state, max_fallos, ventana_seg):
    limpiar_fallos_antiguos(auth_state, ventana_seg)
    return len(auth_state["fallos"]) >= max_fallos


def resetear_fallos(auth_state):
    auth_state["fallos"] = []