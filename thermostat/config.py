# thermostat/config.py
from dataclasses import dataclass

@dataclass(frozen=True)
class ThermostatConfig:
    # GPIO pins
    RED_LED_PIN: int = 18
    BLUE_LED_PIN: int = 23
    BTN_STATE_PIN: int = 24
    BTN_UP_PIN: int = 12
    BTN_DOWN_PIN: int = 25

    # Behavior
    DEFAULT_SETPOINT: int = 72
    MIN_SETPOINT: int = 50
    MAX_SETPOINT: int = 90

    # Timing
    DISPLAY_REFRESH_SEC: float = 1.0
    SERIAL_SEND_INTERVAL_SEC: int = 30
    LIGHT_REFRESH_EVERY_SEC: int = 10

    # LED blink params
    BLINK_ON: float = 1.0
    BLINK_OFF: float = 1.0
    FADE_IN: float = 0.5
    FADE_OUT: float = 0.5

    # Serial
    SERIAL_PORT: str = "/dev/ttyS0"
    SERIAL_BAUD: int = 115200
    SERIAL_TIMEOUT: int = 1
