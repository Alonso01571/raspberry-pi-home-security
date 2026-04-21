from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep

factory = PiGPIOFactory()

servo = AngularServo(14, min_angle=-90, max_angle=90, min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)

angulo_referencia = servo.angle

if angulo_referencia is None:
    angulo_referencia = 0


def abrir():
    servo.angle = angulo_referencia
    sleep(1)


def cerrar():
    nuevo_angulo = angulo_referencia + 86

    if nuevo_angulo > 90:
        nuevo_angulo = 90
    if nuevo_angulo < -90:
        nuevo_angulo = -90

    servo.angle = nuevo_angulo
    sleep(1)
    servo.detach()