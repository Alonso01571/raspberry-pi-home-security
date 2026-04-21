from gpiozero import AngularServo
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep

# Configuramos el servo al pin 14
factory = PiGPIOFactory()
servo = AngularServo(14, min_angle=-90, max_angle=90, min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)

# Guardamos el ángulo de referencia para poder abrir y cerrar la puerta correctamente
angulo_referencia = servo.angle

# Si el servo no devuelve un ángulo válido, lo establecemos a 0 para evitar problemas al abrir o cerrar la puerta
if angulo_referencia is None:
    angulo_referencia = 0

# Funcion que abre la puerta 
def abrir():
    servo.angle = angulo_referencia
    sleep(1)

# Funcion que cierra la puerta, asegurándose de no exceder los límites de ángulo del servo
def cerrar():
    nuevo_angulo = angulo_referencia + 86

    if nuevo_angulo > 90:
        nuevo_angulo = 90
    if nuevo_angulo < -90:
        nuevo_angulo = -90

    servo.angle = nuevo_angulo
    sleep(1)
    servo.detach()