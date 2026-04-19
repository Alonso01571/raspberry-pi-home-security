# door_controller.py
from time import sleep
from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory


def crear_servo(gpio_servo, min_angle, max_angle):
    factory = PiGPIOFactory()

    servo = AngularServo(
        gpio_servo,
        min_angle=min_angle,
        max_angle=max_angle,
        min_pulse_width=0.0005,
        max_pulse_width=0.0025,
        pin_factory=factory
    )

    return servo


def abrir_puerta(servo, angulo_abierto):
    servo.angle = angulo_abierto
    sleep(0.8)

def cerrar_puerta(servo, angulo_cerrado):
    servo.angle = angulo_cerrado
    sleep(0.8)
    servo.detach()


def parar_servo(servo):
    servo.detach()