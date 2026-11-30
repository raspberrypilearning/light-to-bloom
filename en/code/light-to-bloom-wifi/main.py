"""Pico 2 W: turn an LDR towards the wind and serve a flower web page.

Install picozero and MicroPython requests on the Pico first.
Also copy index.html and your private wifi_config.py to the Pico.
"""

import gc
import json
import network
import select
import socket
import requests
from time import sleep, ticks_ms, ticks_diff, ticks_add
from picozero import AnalogInputDevice, Stepper
from wifi_config import WIFI_NAME, WIFI_PASSWORD

# Change these to your location and measured light levels.
LATITUDE = 51.5074
LONGITUDE = -0.1278
DARK = 0.1
BRIGHT = 0.9
STEPS_PER_TURN = 4096
MOTOR_DIRECTION = 1  # Use -1 if increasing angles turn anticlockwise.

readings = {"light": 0, "raw": 0, "wind_direction": None,
            "weather_message": "Waiting for the weather..."}


def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    wifi.connect(WIFI_NAME, WIFI_PASSWORD)
    for second in range(30):
        if wifi.isconnected():
            print("Open http://" + wifi.ifconfig()[0] + " in your browser")
            return wifi
        sleep(1)
    raise RuntimeError("Wi-Fi did not connect. Check wifi_config.py and restart.")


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


def serve_page(server, page):
    client, address = server.accept()
    try:
        client.settimeout(1)
        request = b""
        # A browser request can arrive in more than one piece.
        while b"\r\n\r\n" not in request:
            piece = client.recv(512)
            if not piece or len(request) + len(piece) > 2048:
                return
            request += piece
        method, path, version = request.split(b"\r\n", 1)[0].split()
        path = path.split(b"?", 1)[0]
        status = "200 OK"
        if method == b"GET" and path == b"/":
            body, content_type = page, "text/html; charset=utf-8"
        elif method == b"GET" and path == b"/data":
            body, content_type = json.dumps(readings).encode(), "application/json"
        else:
            status = "404 Not Found"
            body, content_type = b"Not found", "text/plain"
        headers = ("HTTP/1.0 " + status + "\r\nContent-Type: " + content_type
                   + "\r\nContent-Length: " + str(len(body))
                   + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n")
        client.sendall(headers.encode())
        client.sendall(body)
    except (OSError, ValueError):
        pass  # A closed browser tab should not stop the motor program.
    finally:
        client.close()


def main():
    if BRIGHT <= DARK:
        raise ValueError("BRIGHT must be larger than DARK")
    if WIFI_NAME == "YOUR_WIFI_NAME":
        raise ValueError("Enter your Wi-Fi details in wifi_config.py first")
    with open("index.html", "rb") as file:
        page = file.read()
    ldr = AnalogInputDevice(26)
    motor = Stepper((5, 4, 3, 2), step_sequence="half",
                    steps_per_rotation=STEPS_PER_TURN, step_delay=0.005)
    server = socket.socket()
    try:
        wifi = connect_wifi()
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", 80))
        server.listen(2)
        browser = select.poll()
        browser.register(server, select.POLLIN)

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

            if browser.poll(0):
                serve_page(server, page)
            if not wifi.isconnected():
                raise RuntimeError("Wi-Fi disconnected. Reconnect and restart the Pico.")
    finally:
        motor.off()
        server.close()


if __name__ == "__main__":
    main()
