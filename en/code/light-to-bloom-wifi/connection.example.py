"""Teacher setup: copy to the Pico as connection.py and enter Wi-Fi details.

Students only need start(), update(readings) and close() in main.py.
Keep connection.py private: it contains your Wi-Fi password.
"""

import json
import network
import select
import socket
from time import sleep

WIFI_NAME = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

_wifi = None
_server = None
_browser = None
_page = None


def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    wifi.connect(WIFI_NAME, WIFI_PASSWORD)
    for second in range(30):
        if wifi.isconnected():
            print("Open http://" + wifi.ifconfig()[0] + " in your browser")
            return wifi
        sleep(1)
    raise RuntimeError("Wi-Fi did not connect. Check connection.py and restart.")


def start():
    """Join Wi-Fi and prepare the web server. Call once before the main loop."""
    global _wifi, _server, _browser, _page
    close()
    if WIFI_NAME == "YOUR_WIFI_NAME":
        raise ValueError("Enter your Wi-Fi details in connection.py first")
    with open("index.html", "rb") as file:
        _page = file.read()
    _wifi = connect_wifi()
    _server = socket.socket()
    try:
        _server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        _server.bind(("0.0.0.0", 80))
        _server.listen(2)
        _browser = select.poll()
        _browser.register(_server, select.POLLIN)
    except Exception:
        close()
        raise


def update(readings):
    """Answer a waiting browser using the latest readings. Call each loop."""
    if not _wifi.isconnected():
        raise RuntimeError("Wi-Fi disconnected. Reconnect and restart the Pico.")
    if _browser.poll(0):
        _serve_page(readings)


def close():
    """Release the web server when the program stops."""
    global _server, _browser, _page
    if _server is not None:
        _server.close()
        _server = None
    _browser = None
    _page = None


def _serve_page(readings):
    client, address = _server.accept()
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
            body, content_type = _page, "text/html; charset=utf-8"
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
