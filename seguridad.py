from time import sleep  


def ventana_activa(tiempo_limite, ahora):
    # Comprueba si una ventana temporal sigue abierta
    return tiempo_limite is not None and ahora <= tiempo_limite


def registrar_fallo(fallos, max_fallos=3):
    # Suma fallos hasta un máximo 
    if fallos < max_fallos:
        fallos += 1
    return fallos


def sistema_bloqueado(tiempo_bloqueo, ahora):
    # Dice si el sistema sigue dentro del periodo de bloqueo
    return tiempo_bloqueo is not None and ahora < tiempo_bloqueo


def reiniciar_fallos():
    # Se separa en una función para centralizar el reinicio del estado
    return 0


def parpadear_led(led, veces=1, duracion=0.3):
    # Parpadeo simple por software, nos vale frente a soluciones más complejas
    for _ in range(veces):
        led.on()          
        sleep(duracion)   
        led.off()        
        sleep(duracion)   