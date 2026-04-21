from time import time, sleep


def detectar_dos_palmadas(microfono, umbral_voltios, tiempo_escucha=10, separacion_max=1.2):
    # Creamos una variable para contar las palmadas y una lista para almacenar los tiempos de cada palmada
    palmadas = 0
    tiempos = []

    inicio = time() # Guardamos el tiempo de inicio para controlar el tiempo de escucha

    # Mientras no se hayan detectado 2 palmadas o no se haya superado el tiempo de escucha, seguimos escuchando el micrófono
    while time() - inicio <= tiempo_escucha:
        voltaje = microfono.value * 3.3 # Convertimos el valor del micrófono a voltios

        # Si el voltaje supera el umbral, consideramos que se ha detectado una palmada
        if voltaje >= umbral_voltios:
            instante = time()
            tiempos.append(instante) # Guardamos el tiempo de la palmada en la lista de tiempos
            palmadas += 1 # Sumamos 1 al contador de palmadas
            print(f"Palmada detectada: {palmadas}")
            
            # Solamente registramos una palmada si no bajan los voltios
            while microfono.value * 3.3 >= umbral_voltios:
                pass

            sleep(0.05)

            # Si se han detectado dos palmadas se abre la puerta si no supera el tiempo maximo entre palmadas
            if palmadas >= 2:
                if tiempos[-1] - tiempos[-2] <= separacion_max:
                    return True

    return False