"""Run this program on the computer connected to the Pico."""

import json
import os
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import requests
import serial

# Change these three settings.
PORT = "COM3"  # Mac: /dev/cu.usbmodem...  Raspberry Pi: /dev/ttyACM0
LATITUDE = 51.5074
LONGITUDE = -0.1278

# A dictionary holds the latest information for the web page.
readings = {"light": None, "raw": None, "received": 0,
            "wind_direction": None, "weather_message": "Getting the wind direction…",
            "usb_message": "Waiting for the Pico…"}


def get_weather():
    """Check the weather every five minutes, independently of the sensor."""
    while True:
        delay = 300
        try:
            response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={"latitude": LATITUDE, "longitude": LONGITUDE,
                        "current": "wind_direction_10m"},
                timeout=10,
            )
            response.raise_for_status()
            direction = float(response.json()["current"]["wind_direction_10m"])
            if not 0 <= direction <= 360:
                raise ValueError("Invalid wind direction")
            readings["wind_direction"] = direction % 360
            readings["weather_message"] = "Wind is up to date."
        except (requests.RequestException, ValueError, KeyError, TypeError):
            readings["weather_message"] = "Weather unavailable. Retrying in a minute."
            delay = 60
        time.sleep(delay)


def talk_to_pico(pico):
    """Receive light readings and send the latest wind direction over USB."""
    last_sent = 0
    try:
        while True:
            direction = readings["wind_direction"]
            if direction is not None and time.monotonic() - last_sent >= 1:
                command = json.dumps({"wind_direction": direction}) + "\n"
                pico.write(command.encode())
                last_sent = time.monotonic()

            line = pico.readline()
            if not line:
                continue
            try:
                data = json.loads(line)
                light = float(data["light"])
                raw = float(data["raw"])
                if not (0 <= light <= 1 and 0 <= raw <= 1):
                    continue
            except (ValueError, KeyError, TypeError, UnicodeError):
                continue  # Ignore startup text and incomplete readings.
            readings.update(light=light, raw=raw, received=time.monotonic())
            readings["usb_message"] = "Pico connected."
    except (serial.SerialException, OSError):
        readings["usb_message"] = "USB disconnected. Reconnect the Pico and restart this program."
    finally:
        pico.close()


class WebPage(SimpleHTTPRequestHandler):
    """Python serves the files; we add /data for the latest readings."""

    def do_GET(self):
        if self.path != "/data":
            super().do_GET()  # Send index.html or a flower image.
            return

        data = readings.copy()
        data["connected"] = data["raw"] is not None and time.monotonic() - data["received"] < 3
        if not data["connected"] and data["usb_message"] == "Pico connected.":
            data["usb_message"] = "No recent readings. Check the Pico is running."
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # Avoid printing a message every time the flower checks /data.


if __name__ == "__main__":
    try:
        pico = serial.Serial(PORT, 115200, timeout=0.2, write_timeout=1)
    except serial.SerialException as error:
        raise SystemExit(f"Cannot open {PORT}. Check PORT and close Thonny.\n{error}")

    try:
        # Serve only the web folder, even when started from another folder.
        os.chdir(Path(__file__).resolve().parent / "web")
        with ThreadingHTTPServer(("127.0.0.1", 8000), WebPage) as server:
            # Threads let these two loops run while the page is being served.
            Thread(target=get_weather, daemon=True).start()
            Thread(target=talk_to_pico, args=(pico,), daemon=True).start()
            print("Open http://127.0.0.1:8000 in your browser.")
            server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        pico.close()
