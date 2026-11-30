"""Pico 2 W: turn an LDR towards the wind and serve a flower web page.

Install picozero and MicroPython requests on the Pico first.
Also copy index.html and the teacher-prepared connection.py to the Pico.
"""

import gc
import connection
import requests
from time import sleep, ticks_ms, ticks_diff, ticks_add
from picozero import AnalogInputDevice, Stepper

# Change these to your location and measured light levels.
LATITUDE = 51.5074
LONGITUDE = -0.1278
DARK = 0.1
BRIGHT = 0.9
STEPS_PER_TURN = 4096
MOTOR_DIRECTION = 1  # Use -1 if increasing angles turn anticlockwise.

readings = {"light": 0, "raw": 0, "wind_direction": None,
            "weather_message": "Waiting for the weather..."}


def get_wind_direction():
    url = ("https://api.open-meteo.com/v1/forecast"
           "?latitude=" + str(LATITUDE) + "&longitude=" + str(LONGITUDE)
           + "&current=wind_direction_10m")
    gc.collect()  # Make room for the HTTPS connection.
    response = requests.get(url, timeout=5)
    try:
        if response.status_code != 200:
            raise ValueError("Weather service returned an error")
        direction = float(response.json()["current"]["wind_direction_10m"])
        if not 0 <= direction <= 360:
            raise ValueError("Invalid wind direction")
        return direction % 360
    finally:
        response.close()


def main():
    if BRIGHT <= DARK:
        raise ValueError("BRIGHT must be larger than DARK")
    ldr = AnalogInputDevice(26)
    motor = Stepper((5, 4, 3, 2), step_sequence="half",
                    steps_per_rotation=STEPS_PER_TURN, step_delay=0.005)
    try:
        connection.start()

        # Start with the LDR pointing north and its wires unwound.
        position = target = 0
        light = ldr.value
        next_weather = ticks_ms()
        last_reading = ticks_ms()
        while True:
            # Fetch weather between moves. This briefly pauses the page.
            if position == target and ticks_diff(ticks_ms(), next_weather) >= 0:
                wait = 300
                try:
                    direction = get_wind_direction()
                    target = round(direction / 360 * STEPS_PER_TURN)
                    readings["wind_direction"] = direction
                    readings["weather_message"] = "Wind is up to date."
                except (OSError, ValueError, KeyError, TypeError):
                    readings["weather_message"] = "Weather unavailable. Retrying in a minute."
                    wait = 60
                next_weather = ticks_add(ticks_ms(), wait * 1000)

            # Move one step at a time so the page and sensor also get a turn.
            if position != target:
                step = 1 if target > position else -1
                motor.step(1, step * MOTOR_DIRECTION)
                position += step
            else:
                sleep(0.002)

            if ticks_diff(ticks_ms(), last_reading) >= 100:
                raw = ldr.value
                light = light * 0.8 + raw * 0.2
                readings["raw"] = round(raw, 3)
                readings["light"] = round(max(0, min(1, (light - DARK) / (BRIGHT - DARK))), 3)
                last_reading = ticks_ms()

            connection.update(readings)
    finally:
        motor.off()
        connection.close()


if __name__ == "__main__":
    main()
