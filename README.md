# Sistema de seguridad con Raspberry Pi

Control de acceso para una puerta, hecho con una Raspberry Pi, sensores analógicos y un servo. Proyecto de 2.º de Ingeniería Matemática (Comillas ICAI, curso 2025-2026).

## Cómo funciona

1. Un sensor de infrarrojos detecta que alguien se acerca y abre una ventana de tiempo para identificarse.
2. La puerta se abre de dos formas:
   - **Contraseña** en código Morse con dos sensores de fuerza (FSR): uno marca los puntos y otro las rayas.
   - **Dos palmadas** detectadas por el micrófono.
3. Tras tres intentos fallidos, el sistema se bloquea durante un tiempo y suena la alarma (zumbador).
4. Por la noche (lo detecta una LDR) se enciende una luz, y si la puerta se abre sin permiso salta la alarma.

## Hardware

| Elemento | Conexión |
|---|---|
| FSR línea, FSR punto, LDR, IR puerta, IR presencia, FSR micrófono, micrófono | Canales 0 a 6 del MCP3008 |
| LED de permiso / LED de luz | GPIO 26 / GPIO 20 |
| Zumbador | GPIO 15 (PWM) |
| Servo de la puerta | GPIO 14 |

## Código

| Fichero | Qué hace |
|---|---|
| `main.py` | Bucle principal: lee los sensores y coordina el resto de módulos |
| `contrasena.py` | Lectura de la contraseña con los FSR |
| `palmadas.py` | Detección de dos palmadas seguidas |
| `puerta.py` | Apertura y cierre con el servo |
| `seguridad.py` | Ventana de tiempo, contador de fallos y bloqueo |

## Cómo ejecutarlo

En la Raspberry Pi, con `gpiozero` y el demonio `pigpiod` activo (lo usa el servo):

```bash
sudo pigpiod
python3 main.py
```

## Autores

Alonso Bernabé y Miguel Sobral.
