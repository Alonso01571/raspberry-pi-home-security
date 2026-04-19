# hardware.py
from gpiozero import LED, Buzzer, Button, MCP3008

import config as cf


def crear_hardware():
    hw = {}

    # Sensores digitales
    hw["ir_presencia"] = Button(cf.GPIO_IR_PRESENCIA, pull_up=False)
    hw["ir_puerta"] = Button(cf.GPIO_IR_PUERTA, pull_up=False)

    # Actuadores
    hw["led_verde"] = LED(cf.GPIO_LED_VERDE)
    hw["led_rojo"] = LED(cf.GPIO_LED_ROJO)
    hw["luz_panel"] = LED(cf.GPIO_LUZ_PANEL)
    hw["buzzer"] = Buzzer(cf.GPIO_BUZZER)

    # Sensores analógicos
    hw["ldr"] = MCP3008(channel=cf.CANAL_LDR)
    hw["fsr_voz"] = MCP3008(channel=cf.CANAL_FSR_VOZ)

    # FSRs del teclado
    hw["keypad"] = {
        tecla: MCP3008(channel=canal)
        for tecla, canal in cf.FSR_CANALES.items()
    }

    return hw