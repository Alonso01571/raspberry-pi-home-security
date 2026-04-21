from time import time, sleep


def detectar_dos_palmadas(microfono, umbral_voltios, tiempo_escucha=10, separacion_max=1.2):
    palmadas = 0
    tiempos = []

    inicio = time()

    while time() - inicio <= tiempo_escucha:
        voltaje = microfono.value * 3.3

        if voltaje >= umbral_voltios:
            instante = time()
            tiempos.append(instante)
            palmadas += 1
            print(f"Palmada detectada: {palmadas}")

            while microfono.value * 3.3 >= umbral_voltios:
                pass

            sleep(0.05)

            if palmadas >= 2:
                if tiempos[-1] - tiempos[-2] <= separacion_max:
                    return True

    return False