# thermostat/hal/rpi_hal.py
import serial
import board
import digitalio
import adafruit_ahtx0
import adafruit_character_lcd.character_lcd as characterlcd
from gpiozero import PWMLED

class RpiHAL:
    def __init__(self, cfg):
        # Sensor
        self.i2c = board.I2C()
        self.sensor = adafruit_ahtx0.AHTx0(self.i2c)

        # Serial
        self.ser = serial.Serial(
            port=cfg.SERIAL_PORT,
            baudrate=cfg.SERIAL_BAUD,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS,
            timeout=cfg.SERIAL_TIMEOUT
        )

        # LEDs
        self.red = PWMLED(cfg.RED_LED_PIN)
        self.blue = PWMLED(cfg.BLUE_LED_PIN)

        # LCD wiring (your ManagedDisplay internals)
        self.lcd_rs = digitalio.DigitalInOut(board.D17)
        self.lcd_en = digitalio.DigitalInOut(board.D27)
        self.lcd_d4 = digitalio.DigitalInOut(board.D5)
        self.lcd_d5 = digitalio.DigitalInOut(board.D6)
        self.lcd_d6 = digitalio.DigitalInOut(board.D13)
        self.lcd_d7 = digitalio.DigitalInOut(board.D26)

        self.lcd = characterlcd.Character_LCD_Mono(
            self.lcd_rs, self.lcd_en,
            self.lcd_d4, self.lcd_d5, self.lcd_d6, self.lcd_d7,
            16, 2
        )
        self.lcd.clear()

    # --- Sensor ---
    def read_temp_f(self) -> float:
        c = self.sensor.temperature
        return (9.0 / 5.0) * c + 32.0

    # --- LEDs ---
    def leds_off(self) -> None:
        self.red.off()
        self.blue.off()

    def red_solid(self) -> None:
        self.blue.off()
        self.red.on()

    def blue_solid(self) -> None:
        self.red.off()
        self.blue.on()

    def red_blink(self, on, off, fade_in, fade_out) -> None:
        self.blue.off()
        self.red.blink(on_time=on, off_time=off, fade_in_time=fade_in, fade_out_time=fade_out)

    def blue_blink(self, on, off, fade_in, fade_out) -> None:
        self.red.off()
        self.blue.blink(on_time=on, off_time=off, fade_in_time=fade_in, fade_out_time=fade_out)

    # --- Display ---
    def display(self, line1: str, line2: str) -> None:
        self.lcd.clear()
        self.lcd.message = f"{line1}\n{line2}"

    # --- Serial ---
    def serial_send(self, message: str) -> None:
        self.ser.write(message.encode())
        self.ser.write(b"\n")

    # --- Cleanup ---
    def close(self) -> None:
        try:
            self.lcd.clear()
        except Exception:
            pass

        for pin in [self.lcd_rs, self.lcd_en, self.lcd_d4, self.lcd_d5, self.lcd_d6, self.lcd_d7]:
            try:
                pin.deinit()
            except Exception:
                pass

        try:
            self.leds_off()
        except Exception:
            pass

        try:
            self.ser.close()
        except Exception:
            pass
