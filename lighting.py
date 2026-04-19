# lighting.py
def actualizar_luz_panel(hw, umbral_luz_baja):
    valor_luz = hw["ldr"].value

    if valor_luz < umbral_luz_baja:
        hw["luz_panel"].on()
    else:
        hw["luz_panel"].off()