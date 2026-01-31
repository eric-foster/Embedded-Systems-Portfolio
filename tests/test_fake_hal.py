# tests/test_fake_hal.py
from time import sleep

from thermostat.config import ThermostatConfig
from thermostat.hal.fake_hal import FakeHAL
from thermostat.controller import ThermostatController

def run_fake_hal_demo():
    cfg = ThermostatConfig()

    # Simulate temperatures that cross the setpoint
    # Start below setpoint to force HEAT blink, then rise to stop blinking
    hal = FakeHAL(temps=[68.0, 69.0, 70.0, 71.0, 72.0, 73.0])

    controller = ThermostatController(hal, cfg, debug=True)

    # Start background loop (display + serial scheduling)
    controller.start()

    print("\n--- Initial State ---")
    print("State:", controller.current_state.id)
    print("LED:", hal.led_state)

    # Switch to heat mode
    controller.processTempStateButton()  # off -> heat
    print("\n--- After switching to HEAT ---")
    print("State:", controller.current_state.id)

    sleep(2)  # allow display loop + light refresh

    print("LED:", hal.led_state)
    print("Last display:", hal.last_display)
    print("Serial messages:", hal.serial_out[:2])

    # Increase setpoint to make it harder to reach, showing state reacts
    controller.processTempIncButton()
    controller.processTempIncButton()
    print("\n--- After increasing setpoint twice ---")
    print("SetPoint:", controller.setPoint)

    sleep(2)
    print("LED:", hal.led_state)
    print("Last display:", hal.last_display)

    # Switch to cool mode
    controller.processTempStateButton()  # heat -> cool
    print("\n--- After switching to COOL ---")
    print("State:", controller.current_state.id)

    sleep(2)
    print("LED:", hal.led_state)
    print("Last display:", hal.last_display)

    # Stop controller cleanly
    controller.stop()
    print("\n--- Shutdown ---")
    print("HAL closed:", hal.closed)

if __name__ == "__main__":
    run_fake_hal_demo()
