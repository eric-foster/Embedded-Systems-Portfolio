from statemachine import StateMachine, State
from threading import Thread, Event
from datetime import datetime
from math import floor

class ThermostatController(StateMachine):
    off = State(initial=True)
    heat = State()
    cool = State()

    cycle = (off.to(heat) | heat.to(cool) | cool.to(off))

    def __init__(self, hal, cfg, debug=False):
        super().__init__()
        self.hal = hal
        self.cfg = cfg
        self.debug = debug

        self.setPoint = cfg.DEFAULT_SETPOINT
        self._stop = Event()
        self._thread = None

    # ---------- Button actions ----------
    def processTempStateButton(self):
        if self.debug: print("Cycling Temperature State")
        self.cycle()
        self.updateLights()

    def processTempIncButton(self):
        if self.debug: print("Increasing Set Point")
        self.setPoint = min(self.setPoint + 1, self.cfg.MAX_SETPOINT)
        self.updateLights()

    def processTempDecButton(self):
        if self.debug: print("Decreasing Set Point")
        self.setPoint = max(self.setPoint - 1, self.cfg.MIN_SETPOINT)
        self.updateLights()

    # ---------- Core helpers ----------
    def safe_temp_f(self) -> float:
        try:
            return float(self.hal.read_temp_f())
        except Exception as e:
            if self.debug: print(f"[WARN] Sensor read failed: {e}")
            return float(self.setPoint)

    def updateLights(self):
        temp = floor(self.safe_temp_f())

        if self.debug:
            print(f"State: {self.current_state.id}")
            print(f"SetPoint: {self.setPoint}")
            print(f"Temp: {temp}")

        try:
            if self.current_state.id == "off":
                self.hal.leds_off()
            elif self.current_state.id == "heat":
                if temp < self.setPoint:
                    self.hal.red_blink(self.cfg.BLINK_ON, self.cfg.BLINK_OFF, self.cfg.FADE_IN, self.cfg.FADE_OUT)
                else:
                    self.hal.red_solid()
            elif self.current_state.id == "cool":
                if temp > self.setPoint:
                    self.hal.blue_blink(self.cfg.BLINK_ON, self.cfg.BLINK_OFF, self.cfg.FADE_IN, self.cfg.FADE_OUT)
                else:
                    self.hal.blue_solid()
        except Exception as e:
            if self.debug: print(f"[WARN] LED update failed: {e}")

    def status_string(self) -> str:
        return f"{self.current_state.id}, {self.safe_temp_f():.2f}, {self.setPoint}"

    # ---------- Thread lifecycle ----------
    def start(self):
        self._thread = Thread(target=self._display_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)
        try:
            self.hal.close()
        except Exception:
            pass

    def _display_loop(self):
        counter = 0
        alt = 0

        while not self._stop.is_set():
            now = datetime.now()
            line1 = now.strftime("%m/%d %H:%M:%S")

            if alt < 5:
                line2 = f"Temp: {self.safe_temp_f():.1f}"
            else:
                line2 = f"{self.current_state.id} Set:{self.setPoint}"
            alt = (alt + 1) % 10

            try:
                self.hal.display(line1, line2)
            except Exception as e:
                if self.debug: print(f"[WARN] Display update failed: {e}")

            # refresh lights occasionally
            if counter % self.cfg.LIGHT_REFRESH_EVERY_SEC == 0:
                self.updateLights()

            # send serial periodically
            if counter % self.cfg.SERIAL_SEND_INTERVAL_SEC == 0:
                try:
                    self.hal.serial_send(self.status_string())
                except Exception as e:
                    if self.debug: print(f"[WARN] Serial send failed: {e}")

            counter += 1
            self._stop.wait(self.cfg.DISPLAY_REFRESH_SEC)
