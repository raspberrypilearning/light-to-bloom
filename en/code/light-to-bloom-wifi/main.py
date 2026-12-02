"""Pico 2 W: read the LDR and serve the flower with its wind bearing.

Install picozero and MicroPython requests on the Pico first.
Also copy index.html and the teacher-prepared connection.py to the Pico.
"""

import gc
import connection
import requests
from time import sleep, ticks_ms, ticks_diff, ticks_add
from picozero import AnalogInputDevice

# Change these to your location and measured light levels.
LATITUDE = 51.5074
LONGITUDE = -0.1278
DARK = 0.1
BRIGHT = 0.9

readings = {"light": 0, "raw": 0, "wind_direction": None,
            "weather_message": "Waiting for the weather..."}


def get_wind_direction():
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}"
        f"&longitude={LONGITUDE}&current=wind_direction_10m"
    )
    gc.collect()  # Make room for the HTTPS connection.
    response = requests.get(url, timeout=5)
    try:
        if response.status_code != 200:
            raise ValueError("Weather service returned an error")
        weather = response.json()
        return weather["current"]["wind_direction_10m"]
    finally:
        response.close()


def main():
    if BRIGHT <= DARK:
        raise ValueError("BRIGHT must be larger than DARK")
    ldr = AnalogInputDevice(26)
    try:
        connection.start()

        light = max(0, min(1, (ldr.value - DARK) / (BRIGHT - DARK)))
        next_weather = ticks_ms()
        last_reading = ticks_ms()
        while True:
            # Refresh the camera bearing every five minutes.
            if ticks_diff(ticks_ms(), next_weather) >= 0:
                try:
                    readings["wind_direction"] = get_wind_direction()
                except:
                    readings["weather_message"] = "Weather unavailable. Retrying in a minute."
                    wait = 60
                else:
                    readings["weather_message"] = "Wind is up to date."
                    wait = 300
                next_weather = ticks_add(ticks_ms(), wait * 1000)

            if ticks_diff(ticks_ms(), last_reading) >= 100:
                raw = ldr.value
                level = max(0, min(1, (raw - DARK) / (BRIGHT - DARK)))
                light = light * 0.5 + level * 0.5
                readings["raw"] = round(raw, 3)
                readings["light"] = round(light, 3)
                readings["sample_ms"] = ticks_ms()
                last_reading = ticks_ms()

            connection.update(readings)
            sleep(0.002)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
