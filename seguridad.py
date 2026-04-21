from time import sleep


def ventana_activa(tiempo_limite, ahora):
    return tiempo_limite is not None and ahora <= tiempo_limite


def registrar_fallo(fallos, max_fallos=3):
    if fallos < max_fallos:
        fallos += 1
    return fallos


def sistema_bloqueado(tiempo_bloqueo, ahora):
    return tiempo_bloqueo is not None and ahora < tiempo_bloqueo


def reiniciar_fallos():
    return 0


def parpadear_led(led, veces=1, duracion=0.3):
    for _ in range(veces):
        led.on()
        sleep(duracion)
        led.off()
        sleep(duracion)