import gc
from time import sleep, ticks_add, ticks_diff, ticks_ms

import requests
from picozero import AnalogInputDevice

import connection

# Change these when you measure the light in your room.
DARK = 0.1
BRIGHT = 0.9

# Change these to the coordinates of your chosen location.
LATITUDE = 51.5074
LONGITUDE = -0.1278

readings = {"light": 0.5, "wind_direction": None}


def main():
    connection.start()
    try:
        last_reading = ticks_ms()
        while True:
            if ticks_diff(ticks_ms(), last_reading) >= 100:
                # Later, use the light sensor to set this value.
                readings["light"] = 0.5
                last_reading = ticks_ms()

            connection.update(readings)
            sleep(0.002)
    finally:
        connection.close()


print("Your flower starter is ready.")
