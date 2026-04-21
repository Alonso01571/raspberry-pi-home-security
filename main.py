from time import sleep, time
from gpiozero import MCP3008, LED, PWMOutputDevice

from puerta import abrir, cerrar
from contraseña import comprobar_contrasena
from seguridad import ventana_activa, registrar_fallo, sistema_bloqueado, reiniciar_fallos, parpadear_led
from palmadas import detectar_dos_palmadas

# Asignamos cada sensor a un canal del MCP3008 para poder leer sus valores posteriormente
fsr_linea = MCP3008(channel=0)
fsr_punto = MCP3008(channel=1)
ldr = MCP3008(channel=2)
ir_puerta = MCP3008(channel=3)
ir_presencia = MCP3008(channel=4)
fsr_microfono = MCP3008(channel=5)
microfono = MCP3008(channel=6)

# Configuramos los LEDs y el buzzer
led_permiso = LED(26)
led_luz = LED(20)
buzzer = PWMOutputDevice(15, frequency=1000)

# Umbrales importantes de voltios
UMBRAL_FSR_VOLTIOS = 1.5
UMBRAL_FSR_MIC_VOLTIOS = 1.5
UMBRAL_IR_PRESENCIA = 1.5
UMBRAL_IR_PUERTA = 1.7
UMBRAL_LDR_NOCHE = 1.0
UMBRAL_MIC_VOLTIOS = 1.8

# Otras variables importantes
CODIGO_CORRECTO = ".-.-"
TIEMPO_LIMITE = 8
TIEMPO_PUERTA_ABIERTA = 5
MAX_FALLOS = 3
TIEMPO_BLOQUEO = 10
TIEMPO_PALMADAS = 10

buffer = ""
fallos = 0
tiempo_limite = None
tiempo_apertura = None
tiempo_bloqueo = None
acceso_autorizado = False
alarma_activa = False


# Funciones que compueba se se ha detectado a alguien con el FSR
def presencia_detectada():
    return ir_presencia.value * 3.3 >= UMBRAL_IR_PRESENCIA


# Función que comprueba si la puerta está abierta o cerrada con el sensor IR
def puerta_abierta():
    return ir_puerta.value * 3.3 <= UMBRAL_IR_PUERTA


# Función que comprueba si es de noche o no con el LDR
def es_de_noche():
    return ldr.value * 3.3 <= UMBRAL_LDR_NOCHE


# Función que actualiza el estado de la luz de noche dependiendo de si es de noche o no
def actualizar_luz_noche():
    if es_de_noche():
        led_luz.on()
    else:
        led_luz.off()


# Funciones para encender el buzzer
def activar_buzzer():
    buzzer.value = 0.5


# Función para apagar el buzzer
def apagar_buzzer():
    buzzer.value = 0


# Función que comprueba si el FSR del micrófono ha sido pulsado para activar el modo palmadas
def fsr_microfono_pulsado():
    return fsr_microfono.value * 3.3 >= UMBRAL_FSR_MIC_VOLTIOS


cerrar()
sleep(1)

while True:
    ahora = time() # Guardamos el tiempo actual

    print(
        f"FSR linea: {fsr_linea.value * 3.3:.2f} V | "
        f"FSR punto: {fsr_punto.value * 3.3:.2f} V | "
        f"LDR: {ldr.value * 3.3:.2f} V | "
        f"IR puerta: {ir_puerta.value * 3.3:.2f} V | "
        f"IR presencia: {ir_presencia.value * 3.3:.2f} V | "
        f"FSR mic: {fsr_microfono.value * 3.3:.2f} V | "
        f"MIC: {microfono.value * 3.3:.2f} V"
    )

    actualizar_luz_noche() # Actualizamos el estado de la luz de noche

    # Desbloqueamnos el sistema si el tiempo de bloqueo ha pasado
    if tiempo_bloqueo is not None and ahora >= tiempo_bloqueo:
        print("Sistema desbloqueado")
        fallos = reiniciar_fallos()
        tiempo_bloqueo = None
        buffer = ""
        alarma_activa = False

    # Comprobamos si se ha detectado una apertura no autorizada de noche para activar la alarma
    if es_de_noche() and puerta_abierta() and not acceso_autorizado:
        print("Apertura no autorizada detectada de noche")
        alarma_activa = True

    # Si el sistema está bloqueado, nos aseguramos de que el LED de permiso esté apagado y activamos la alarma
    if sistema_bloqueado(tiempo_bloqueo, ahora):
        led_permiso.off()
        alarma_activa = True

        if alarma_activa:
            activar_buzzer()
        else:
            apagar_buzzer()

        sleep(0.05)
        continue

    # Si se ha detectado presencia, iniciamos la ventana de tiempo para introducir la contraseña o aplaudir
    if presencia_detectada():
        tiempo_limite = ahora + TIEMPO_LIMITE

    # Si se ha superado el tiempo límite para introducir la contraseña o aplaudir, reiniciamos
    if tiempo_limite is not None and ahora > tiempo_limite:
        buffer = ""
        fallos = reiniciar_fallos()
        tiempo_limite = None
        led_permiso.off()

   # Si la ventana de tiempo está activa, permitimos introducir la contraseña o aplaudir para abrir la puerta
    if ventana_activa(tiempo_limite, ahora):
        led_permiso.on()

       # Si estamos en el modo palmadas
        if fsr_microfono_pulsado():
            print("Modo palmadas activado: tienes 10 segundos para aplaudir")

            # Vemos si se ha detectado una palmada
            while fsr_microfono.value * 3.3 >= UMBRAL_FSR_MIC_VOLTIOS:
                pass
            
            # Si se han detectado dos palmadas válidas dentro del tiempo permitido, abrimos la puerta
            if detectar_dos_palmadas(microfono, UMBRAL_MIC_VOLTIOS, TIEMPO_PALMADAS):
                print("Dos palmadas detectadas, abriendo puerta")
                fallos = reiniciar_fallos()
                alarma_activa = False
                acceso_autorizado = True

                abrir()
                tiempo_apertura = time()

                buffer = ""
                tiempo_limite = None
                led_permiso.off()
                sleep(0.05)
                continue
            else:
                print("No se detectaron dos palmadas válidas")

        # Si no queremos palmadas, comprobamos la contraseña
        buffer, correcta = comprobar_contrasena(buffer, fsr_punto, fsr_linea, UMBRAL_FSR_VOLTIOS, CODIGO_CORRECTO)

        # Si la contraseña es correcta, abrimos la puerta y reiniciamos
        if correcta is True:
            print("Código correcto, abriendo puerta")
            fallos = reiniciar_fallos()
            alarma_activa = False
            acceso_autorizado = True

            abrir()
            tiempo_apertura = time()

            buffer = ""
            tiempo_limite = None
            led_permiso.off()

        # Si no es correcta, registramos un fallo y si se superan los fallos permitidos, bloqueamos el sistema
        elif correcta is False:
            fallos = registrar_fallo(fallos, MAX_FALLOS)
            print(f"Código incorrecto. Fallos: {fallos}")
            parpadear_led(led_permiso)

            if fallos >= MAX_FALLOS:
                print("Sistema bloqueado")
                alarma_activa = True
                tiempo_bloqueo = ahora + TIEMPO_BLOQUEO
                buffer = ""
                tiempo_limite = None
                led_permiso.off()

    # Si la ventana de tiempo no está activa, nos aseguramos de que el LED de permiso esté apagado y reiniciamos el buffer
    else:
        led_permiso.off()
        buffer = ""

    # Si el acceso ha sido autorizado y el tiempo de apertura ha pasado, cerramos la puerta y reiniciamos 
        if ahora - tiempo_apertura >= TIEMPO_PUERTA_ABIERTA:
            cerrar()
            tiempo_apertura = None
            acceso_autorizado = False
            print("Puerta cerrada")

    # Controlamos la alarma dependiendo de su estado
    if alarma_activa:
        activar_buzzer()
    else:
        apagar_buzzer()

    sleep(0.05)