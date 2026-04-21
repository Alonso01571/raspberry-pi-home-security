from time import sleep, time
from gpiozero import MCP3008, LED, PWMOutputDevice

from puerta import abrir, cerrar
from contraseña import comprobar_contrasena
from seguridad import ventana_activa, registrar_fallo, sistema_bloqueado, reiniciar_fallos, parpadear_led
from palmadas import detectar_dos_palmadas

fsr_linea = MCP3008(channel=0)
fsr_punto = MCP3008(channel=1)
ldr = MCP3008(channel=2)
ir_puerta = MCP3008(channel=3)
ir_presencia = MCP3008(channel=4)
fsr_microfono = MCP3008(channel=5)
microfono = MCP3008(channel=6)

led_permiso = LED(26)
led_luz = LED(20)
buzzer = PWMOutputDevice(15, frequency=1000)

UMBRAL_FSR_VOLTIOS = 1.5
UMBRAL_FSR_MIC_VOLTIOS = 1.5
UMBRAL_IR_PRESENCIA = 1.5
UMBRAL_IR_PUERTA = 1.7
UMBRAL_LDR_NOCHE = 1.0
UMBRAL_MIC_VOLTIOS = 1.8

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


def presencia_detectada():
    return ir_presencia.value * 3.3 >= UMBRAL_IR_PRESENCIA


def puerta_abierta():
    return ir_puerta.value * 3.3 <= UMBRAL_IR_PUERTA


def es_de_noche():
    return ldr.value * 3.3 <= UMBRAL_LDR_NOCHE


def actualizar_luz_noche():
    if es_de_noche():
        led_luz.on()
    else:
        led_luz.off()


def activar_buzzer():
    buzzer.value = 0.5


def apagar_buzzer():
    buzzer.value = 0


def fsr_microfono_pulsado():
    return fsr_microfono.value * 3.3 >= UMBRAL_FSR_MIC_VOLTIOS


cerrar()
sleep(1)

while True:
    ahora = time()

    print(
        f"FSR linea: {fsr_linea.value * 3.3:.2f} V | "
        f"FSR punto: {fsr_punto.value * 3.3:.2f} V | "
        f"LDR: {ldr.value * 3.3:.2f} V | "
        f"IR puerta: {ir_puerta.value * 3.3:.2f} V | "
        f"IR presencia: {ir_presencia.value * 3.3:.2f} V | "
        f"FSR mic: {fsr_microfono.value * 3.3:.2f} V | "
        f"MIC: {microfono.value * 3.3:.2f} V"
    )

    actualizar_luz_noche()

    # -------------------------
    # DESBLOQUEO AUTOMÁTICO
    # -------------------------
    if tiempo_bloqueo is not None and ahora >= tiempo_bloqueo:
        print("Sistema desbloqueado")
        fallos = reiniciar_fallos()
        tiempo_bloqueo = None
        buffer = ""
        alarma_activa = False

    # -------------------------
    # ALARMA POR APERTURA NO AUTORIZADA DE NOCHE
    # -------------------------
    if es_de_noche() and puerta_abierta() and not acceso_autorizado:
        print("Apertura no autorizada detectada de noche")
        alarma_activa = True

    # -------------------------
    # SISTEMA BLOQUEADO
    # -------------------------
    if sistema_bloqueado(tiempo_bloqueo, ahora):
        led_permiso.off()
        alarma_activa = True

        if alarma_activa:
            activar_buzzer()
        else:
            apagar_buzzer()

        sleep(0.05)
        continue

    # -------------------------
    # DETECCIÓN DE PRESENCIA
    # -------------------------
    if presencia_detectada():
        tiempo_limite = ahora + TIEMPO_LIMITE

    # -------------------------
    # FIN DE LA VENTANA
    # -------------------------
    if tiempo_limite is not None and ahora > tiempo_limite:
        buffer = ""
        fallos = reiniciar_fallos()
        tiempo_limite = None
        led_permiso.off()

    # -------------------------
    # VENTANA ACTIVA
    # -------------------------
    if ventana_activa(tiempo_limite, ahora):
        led_permiso.on()

        # -------- Modo palmadas --------
        if fsr_microfono_pulsado():
            print("Modo palmadas activado: tienes 10 segundos para aplaudir")

            while fsr_microfono.value * 3.3 >= UMBRAL_FSR_MIC_VOLTIOS:
                pass

            if detectar_dos_palmadas(
                microfono,
                UMBRAL_MIC_VOLTIOS,
                TIEMPO_PALMADAS
            ):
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

        # -------- Contraseña --------
        buffer, correcta = comprobar_contrasena(
            buffer,
            fsr_punto,
            fsr_linea,
            UMBRAL_FSR_VOLTIOS,
            CODIGO_CORRECTO
        )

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

    else:
        led_permiso.off()
        buffer = ""

    # -------------------------
    # CIERRE AUTOMÁTICO
    # -------------------------
    if acceso_autorizado and tiempo_apertura is not None:
        if ahora - tiempo_apertura >= TIEMPO_PUERTA_ABIERTA:
            cerrar()
            tiempo_apertura = None
            acceso_autorizado = False
            print("Puerta cerrada")

    # -------------------------
    # CONTROL FINAL DEL BUZZER
    # -------------------------
    if alarma_activa:
        activar_buzzer()
    else:
        apagar_buzzer()

    sleep(0.05)