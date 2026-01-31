#
# Thermostat - This is the Python code used to demonstrate
# the functionality of the thermostat that we have prototyped throughout
# the course. 
#
# This code works with the test circuit that was built for module 7.
#
# Functionality:
#
# The thermostat has three states: off, heat, cool
#
# The lights will represent the state that the thermostat is in.
#
# If the thermostat is set to off, the lights will both be off.
#
# If the thermostat is set to heat, the Red LED will be fading in 
# and out if the current temperature is blow the set temperature;
# otherwise, the Red LED will be on solid.
#
# If the thermostat is set to cool, the Blue LED will be fading in 
# and out if the current temperature is above the set temperature;
# otherwise, the Blue LED will be on solid.
#
# One button will cycle through the three states of the thermostat.
#
# One button will raise the setpoint by a degree.
#
# One button will lower the setpoint by a degree.
#
# The LCD display will display the date and time on one line and
# alternate the second line between the current temperature and 
# the state of the thermostat along with its set temperature.
#
# The Thermostat will send a status update to the TemperatureServer
# over the serial port every 30 seconds in a comma delimited string
# including the state of the thermostat, the current temperature
# in degrees Fahrenheit, and the setpoint of the thermostat.
#
#------------------------------------------------------------------
# Change History
#------------------------------------------------------------------
# Version   |   Description
#------------------------------------------------------------------
#    1          Initial Development
#------------------------------------------------------------------
#    2          Refactored to use HAL and Controller pattern
#------------------------------------------------------------------

# Thermostat.py (refactored entry point)

from time import sleep
from gpiozero import Button

from thermostat.config import ThermostatConfig
from thermostat.hal.rpi_hal import RpiHAL
from thermostat.controller import ThermostatController

def main():
    cfg = ThermostatConfig()
    hal = RpiHAL(cfg)

    controller = ThermostatController(hal, cfg, debug=True)
    controller.start()
    controller.updateLights()

    # Buttons
    greenButton = Button(cfg.BTN_STATE_PIN)
    redButton = Button(cfg.BTN_UP_PIN)
    blueButton = Button(cfg.BTN_DOWN_PIN)

    greenButton.when_pressed = controller.processTempStateButton
    redButton.when_pressed = controller.processTempIncButton
    blueButton.when_pressed = controller.processTempDecButton

    try:
        while True:
            sleep(1)
    except KeyboardInterrupt:
        print("Cleaning up. Exiting...")
        controller.stop()

if __name__ == "__main__":
    main()
