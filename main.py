# main.py
from time import time, sleep

import config as cf
from system_state import EstadoSistema

from hardware import crear_hardware
from auth import (
    crear_estado_auth,
    resetear_password,
    anadir_digito,
    password_completa,
    comprobar_password,
    registrar_fallo,
    debe_activar_alarma,
    resetear_fallos
)
from alarma import activar_alarma, desactivar_alarma
from lighting import actualizar_luz_panel
from voice import escuchar_y_validar
from door_control import crear_servo, abrir_puerta, cerrar_puerta


# =========================
# FUNCIONES AUXILIARES
# =========================

def presencia_detectada(hw):
    return hw["ir_presencia"].is_pressed


def puerta_abierta_fisicamente(hw):
    return hw["ir_puerta"].is_pressed


def voz_activada(hw):
    return hw["fsr_voz"].value >= cf.UMBRAL_FSR


def obtener_tecla_nueva(hw, estados_previos):
    for tecla, sensor in hw["keypad"].items():
        pulsado = sensor.value >= cf.UMBRAL_FSR

        if pulsado and not estados_previos[tecla]:
            estados_previos[tecla] = True
            return tecla

        if not pulsado:
            estados_previos[tecla] = False

    return None


def encender_led_verde(hw):
    hw["led_rojo"].off()
    hw["led_verde"].on()


def encender_led_rojo(hw):
    hw["led_verde"].off()
    hw["led_rojo"].on()


def apagar_leds(hw):
    hw["led_verde"].off()
    hw["led_rojo"].off()


# =========================
# PROGRAMA PRINCIPAL
# =========================

def main():
    hw = crear_hardware()
    servo = crear_servo(cf.GPIO_SERVO, cf.SERVO_MIN_ANGLE, cf.SERVO_MAX_ANGLE)

    auth_state = crear_estado_auth()

    estados_previos_teclado = {
        tecla: False for tecla in cf.FSR_CANALES
    }

    estado = EstadoSistema.ESPERANDO_USUARIO

    tiempo_apertura = None
    tiempo_led = None

    cerrar_puerta(servo, cf.SERVO_ANGULO_CERRADO)

    while True:
        # -------------------------
        # LUZ AUTOMÁTICA DEL PANEL
        # -------------------------
        actualizar_luz_panel(hw, cf.UMBRAL_LDR_NOCHE)

        # -------------------------
        # APAGAR LEDS SI TOCA
        # -------------------------
        if tiempo_led is not None:
            if time() - tiempo_led >= cf.TIEMPO_LED_SEG:
                apagar_leds(hw)
                tiempo_led = None

        # -------------------------
        # CERRAR PUERTA SI TOCA
        # -------------------------
        if tiempo_apertura is not None:
            if time() - tiempo_apertura >= cf.TIEMPO_PUERTA_ABIERTA_SEG:
                cerrar_puerta(servo, cf.SERVO_ANGULO_CERRADO)
                tiempo_apertura = None
                print("Puerta cerrada automáticamente")

                if estado == EstadoSistema.ACCESO_CONCEDIDO:
                    estado = EstadoSistema.ESPERANDO_USUARIO

        # -------------------------
        # APERTURA NO AUTORIZADA
        # -------------------------
        if puerta_abierta_fisicamente(hw) and estado != EstadoSistema.ACCESO_CONCEDIDO:
            print("Apertura no autorizada detectada")
            estado = EstadoSistema.ALARMA
            activar_alarma(hw)

        # -------------------------
        # MÁQUINA DE ESTADOS
        # -------------------------
        if estado == EstadoSistema.ESPERANDO_USUARIO:
            if presencia_detectada(hw):
                estado = EstadoSistema.PANEL_ACTIVO
                print("Usuario detectado, panel activado")

        elif estado == EstadoSistema.PANEL_ACTIVO:
            if not presencia_detectada(hw):
                resetear_password(auth_state)
                estado = EstadoSistema.ESPERANDO_USUARIO
                print("Usuario ausente, sistema en espera")

            else:
                # -------- Teclado FSR --------
                tecla = obtener_tecla_nueva(hw, estados_previos_teclado)

                if tecla is not None:
                    print(f"Tecla detectada: {tecla}")
                    anadir_digito(auth_state, tecla)

                    if password_completa(auth_state, cf.LONGITUD_PASSWORD):
                        if comprobar_password(auth_state, cf.PASSWORD):
                            print("Contraseña correcta")
                            encender_led_verde(hw)
                            tiempo_led = time()

                            abrir_puerta(servo, cf.SERVO_ANGULO_ABIERTO)
                            tiempo_apertura = time()

                            resetear_fallos(auth_state)
                            estado = EstadoSistema.ACCESO_CONCEDIDO

                        else:
                            print("Contraseña incorrecta")
                            encender_led_rojo(hw)
                            tiempo_led = time()

                            registrar_fallo(auth_state)

                            if debe_activar_alarma(auth_state, cf.MAX_FALLOS, cf.VENTANA_FALLOS_SEG):
                                print("Demasiados fallos, alarma activada")
                                activar_alarma(hw)
                                estado = EstadoSistema.ALARMA
                            else:
                                estado = EstadoSistema.ACCESO_DENEGADO

                # -------- Activación por voz --------
                elif voz_activada(hw):
                    estado = EstadoSistema.ESCUCHANDO_VOZ
                    print("Modo escucha activado")

        elif estado == EstadoSistema.ESCUCHANDO_VOZ:
            # correcta = escuchar_y_validar(cf.PALABRA_CLAVE_VOZ)
            correcta = escuchar_y_validar()

            if correcta:
                print("Comando de voz correcto")
                encender_led_verde(hw)
                tiempo_led = time()

                abrir_puerta(servo, cf.SERVO_ANGULO_ABIERTO)
                tiempo_apertura = time()

                resetear_fallos(auth_state)
                estado = EstadoSistema.ACCESO_CONCEDIDO

            else:
                print("Comando de voz incorrecto")
                encender_led_rojo(hw)
                tiempo_led = time()

                registrar_fallo(auth_state)

                if debe_activar_alarma(auth_state, cf.MAX_FALLOS, cf.VENTANA_FALLOS_SEG):
                    print("Demasiados fallos, alarma activada")
                    activar_alarma(hw)
                    estado = EstadoSistema.ALARMA
                else:
                    estado = EstadoSistema.ACCESO_DENEGADO

        elif estado == EstadoSistema.ACCESO_CONCEDIDO:
            pass

        elif estado == EstadoSistema.ACCESO_DENEGADO:
            if not presencia_detectada(hw):
                resetear_password(auth_state)
                estado = EstadoSistema.ESPERANDO_USUARIO

        elif estado == EstadoSistema.ALARMA:
            # La alarma queda activa
            pass

        sleep(cf.TICK)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Programa detenido por el usuario")