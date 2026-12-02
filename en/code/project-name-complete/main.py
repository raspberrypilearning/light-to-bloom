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

ldr = AnalogInputDevice(26)
readings = {"light": 0.5, "wind_direction": None}


def flower_openness(raw):
    level = (raw - DARK) / (BRIGHT - DARK)
    return max(0, min(1, level))


def get_wind_direction():
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}"
        f"&longitude={LONGITUDE}&current=wind_direction_10m"
    )
    gc.collect()
    response = requests.get(url, timeout=5)
    try:
        if response.status_code != 200:
            raise ValueError("Weather unavailable")
        weather = response.json()
        return weather["current"]["wind_direction_10m"]
    finally:
        response.close()


def update_wind():
    try:
        direction = get_wind_direction()
    except:
        print("Weather unavailable. Trying again in a minute.")
        return 60

    readings["wind_direction"] = direction
    print("Wind direction:", direction)
    return 300


def main():
    connection.start()
    try:
        next_weather = ticks_ms()
        last_reading = ticks_ms()
        while True:
            if ticks_diff(ticks_ms(), next_weather) >= 0:
                wait = update_wind()
                next_weather = ticks_add(ticks_ms(), wait * 1000)

            if ticks_diff(ticks_ms(), last_reading) >= 100:
                level = flower_openness(ldr.value)
                readings["light"] = (readings["light"] + level) / 2
                last_reading = ticks_ms()

            connection.update(readings)
            sleep(0.002)
    finally:
        connection.close()


main()
