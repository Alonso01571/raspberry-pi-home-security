# voice.py
try:
    import sounddevice as sd
    import numpy as np
except ImportError:
    sd = None
    np = None


def escuchar_y_validar(
    duracion=3,
    frecuencia_muestreo=44100,
    umbral=0.12,
    separacion_min=0.15,
    separacion_max=1.0,
    ventana_silencio=0.12
):
    """
    Detecta un patrón de 2 sonidos fuertes (por ejemplo, 2 palmadas)
    separados por un intervalo válido.

    Devuelve True si detecta el patrón, False si no.
    """

    if sd is None or np is None:
        print("Faltan librerías: sounddevice y/o numpy.")
        return False

    try:
        print("Escuchando patrón de sonido...")
        audio = sd.rec(
            int(duracion * frecuencia_muestreo),
            samplerate=frecuencia_muestreo,
            channels=1,
            dtype="float32"
        )
        sd.wait()

        audio = audio.flatten()
        amplitud = np.abs(audio)

        eventos = []
        en_pico = False
        ultimo_fin = -1e9

        for i, valor in enumerate(amplitud):
            t = i / frecuencia_muestreo

            if valor >= umbral and not en_pico:
                # evitar contar muchas veces el mismo golpe
                if t - ultimo_fin >= ventana_silencio:
                    eventos.append(t)
                    en_pico = True

            elif valor < umbral and en_pico:
                en_pico = False
                ultimo_fin = t

        print(f"Picos detectados: {eventos}")

        if len(eventos) < 2:
            return False

        # comprobar si dos picos consecutivos forman el patrón válido
        for i in range(len(eventos) - 1):
            dt = eventos[i + 1] - eventos[i]
            if separacion_min <= dt <= separacion_max:
                return True

        return False

    except Exception as e:
        print(f"Error detectando patrón de sonido: {e}")
        return False