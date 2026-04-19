# config.py

# =========================
# GPIOs
# =========================
GPIO_IR_PRESENCIA = 17
GPIO_IR_PUERTA = 27

GPIO_LED_VERDE = 20
GPIO_LED_ROJO = 21
GPIO_LUZ_PANEL = 19
GPIO_BUZZER = 26

GPIO_SERVO = 14

# =========================
# MCP3008
# =========================
CANAL_LDR = 0
CANAL_FSR_VOZ = 7

# Diccionario: tecla -> canal MCP3008
FSR_CANALES = {
    "1": 1,
    "2": 2,
    "3": 3,
    "4": 4,
}

# =========================
# Umbrales
# =========================
UMBRAL_FSR = 0.45
UMBRAL_LDR_NOCHE = 0.35

# =========================
# Contraseña
# =========================
PASSWORD = "1234"
LONGITUD_PASSWORD = 4

# =========================
# Seguridad
# =========================
MAX_FALLOS = 3
VENTANA_FALLOS_SEG = 30

TIEMPO_PUERTA_ABIERTA_SEG = 5
TIEMPO_LED_SEG = 2

PALABRA_CLAVE_VOZ = "ábrete sésamo"

# =========================
# Servo
# =========================
SERVO_MIN_ANGLE = -90
SERVO_MAX_ANGLE = 90
SERVO_ANGULO_ABIERTO = 0
SERVO_ANGULO_CERRADO = 90

# =========================
# Bucle principal
# =========================
TICK = 0.05