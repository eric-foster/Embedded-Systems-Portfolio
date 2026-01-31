# thermostat/hal/fake_hal.py
from __future__ import annotations
from collections import deque


# Fake hardware implementation for testing ThermostatController logic
# without Raspberry Pi hardware.
# - read_temp_f(): cycles through a list of pre-defined temperatures
# - LEDs: records the most recent LED "state" string
# - display(): records the most recent LCD lines
# - serial_send(): collects messages in a list
class FakeHAL:

    def __init__(self, temps=None):
        self.temps = deque([float(t) for t in (temps or [72.0])])
        self.led_state = "off"
        self.last_display = ("", "")
        self.serial_out = []
        self.closed = False

    # --- Sensor ---
    def read_temp_f(self) -> float:
        # Rotate through temp readings
        temp = self.temps[0]
        self.temps.rotate(-1)
        return temp

    # --- LEDs ---
    def leds_off(self) -> None:
        self.led_state = "off"

    def red_solid(self) -> None:
        self.led_state = "red_solid"

    def blue_solid(self) -> None:
        self.led_state = "blue_solid"

    def red_blink(self, on: float, off: float, fade_in: float, fade_out: float) -> None:
        self.led_state = f"red_blink(on={on},off={off},fade_in={fade_in},fade_out={fade_out})"

    def blue_blink(self, on: float, off: float, fade_in: float, fade_out: float) -> None:
        self.led_state = f"blue_blink(on={on},off={off},fade_in={fade_in},fade_out={fade_out})"

    # --- Display ---
    def display(self, line1: str, line2: str) -> None:
        self.last_display = (line1, line2)

    # --- Serial ---
    def serial_send(self, message: str) -> None:
        self.serial_out.append(message)

    # --- Cleanup ---
    def close(self) -> None:
        self.closed = True
