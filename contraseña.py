def comprobar_contrasena(buffer, fsr_punto, fsr_linea, umbral_voltios, codigo_correcto):
    voltaje_punto = fsr_punto.value * 3.3
    voltaje_linea = fsr_linea.value * 3.3

    if voltaje_punto >= umbral_voltios:
        buffer += "."
        print("Buffer:", buffer)
        while fsr_punto.value * 3.3 >= umbral_voltios:
            pass

    elif voltaje_linea >= umbral_voltios:
        buffer += "-"
        print("Buffer:", buffer)
        while fsr_linea.value * 3.3 >= umbral_voltios:
            pass

    if len(buffer) == len(codigo_correcto):
        if buffer == codigo_correcto:
            return "", True
        else:
            return "", False

    return buffer, None