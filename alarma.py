# alarm.py
from time import sleep


def activar_alarma(hw):
    hw["buzzer"].on()


def desactivar_alarma(hw):
    hw["buzzer"].off()


def beep_alarma(hw, veces=3, duracion=0.2, pausa=0.2):
    for _ in range(veces):
        hw["buzzer"].on()
        sleep(duracion)
        hw["buzzer"].off()
        sleep(pausa)