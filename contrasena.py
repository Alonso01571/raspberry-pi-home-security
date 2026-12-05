def comprobar_contrasena(buffer, fsr_punto, fsr_linea, umbral_voltios, codigo_correcto):
    # Obtenemos los voltajes de ambos FSR para determinar si se ha presionado un punto o una línea
    voltaje_punto = fsr_punto.value * 3.3
    voltaje_linea = fsr_linea.value * 3.3

    # Si se ha presionado un punto, añadimos un "." al buffer
    if voltaje_punto >= umbral_voltios:
        buffer += "."
        print("Buffer:", buffer)
        # Para que se registre solamente 1 si mantiene presionado
        while fsr_punto.value * 3.3 >= umbral_voltios:
            pass
    
    # Si se ha presionado una línea, añadimos un "-" al buffer
    elif voltaje_linea >= umbral_voltios:
        buffer += "-"
        print("Buffer:", buffer)
        # Para que se registre solamente 1 si mantiene presionado
        while fsr_linea.value * 3.3 >= umbral_voltios:
            pass
    
    # Si el buffer tiene la misma longitud que el código correcto, comprobamos si es correcto o no
    if len(buffer) == len(codigo_correcto):
        if buffer == codigo_correcto:
            return "", True
        else:
            return "", False
    
    return buffer, None