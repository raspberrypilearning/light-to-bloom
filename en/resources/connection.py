"""Enter your Wi-Fi name and password below before uploading this file to your Pico.

Use start(), update(readings) and close() in main.py.
Keep your copy of connection.py private because it contains your Wi-Fi password.
"""

import errno
import json
import network
import os
import socket
from time import sleep, ticks_ms, ticks_diff

WIFI_NAME = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

_wifi = None
_server = None
_clients = []
_page_size = 0
MAX_CLIENTS = 4
CLIENT_IDLE_MS = 2000
PAGE_IDLE_MS = 15000


def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    # This installation is mains powered: keep Wi-Fi responsive between polls.
    wifi.config(pm=network.WLAN.PM_NONE)
    wifi.connect(WIFI_NAME, WIFI_PASSWORD)
    for second in range(30):
        if wifi.isconnected():
            print(f"Open http://{wifi.ifconfig()[0]} in your browser")
            return wifi
        sleep(1)
    raise RuntimeError("Wi-Fi did not connect. Check connection.py and restart.")


def start():
    """Join Wi-Fi and prepare the web server. Call once before the main loop."""
    global _wifi, _server, _page_size
    close()
    if WIFI_NAME == "YOUR_WIFI_NAME":
        raise ValueError("Enter your Wi-Fi details in connection.py first")
    _page_size = os.stat("index.html")[6]
    _wifi = connect_wifi()
    _server = socket.socket()
    try:
        _server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        _server.bind(("0.0.0.0", 80))
        _server.listen(MAX_CLIENTS)
        _server.setblocking(False)
    except Exception:
        close()
        raise


def update(readings):
    """Advance a little network work without waiting for a browser or Wi-Fi."""
    if not _wifi.isconnected():
        raise RuntimeError("Wi-Fi disconnected. Reconnect and restart the Pico.")
    if len(_clients) < MAX_CLIENTS:
        try:
            client, address = _server.accept()
        except OSError as error:
            if error.args[0] != errno.EAGAIN:
                raise
        else:
            client.setblocking(False)
            _clients.append({"socket": client, "request": b"", "output": b"",
                             "offset": 0, "page": None, "sending": False,
                             "last_active": ticks_ms()})
    for index in range(len(_clients) - 1, -1, -1):
        client = _clients[index]
        # A browser may pause reading the HTML while it loads Three.js.
        idle_limit = PAGE_IDLE_MS if client["page"] is not None else CLIENT_IDLE_MS
        keep = ticks_diff(ticks_ms(), client["last_active"]) < idle_limit
        if keep:
            try:
                keep = _advance(client, readings)
            except OSError as error:
                keep = error.args[0] == errno.EAGAIN
            except ValueError:
                keep = False
        if not keep:
            _close_client(client)
            _clients.pop(index)


def _close_client(client):
    if client["page"] is not None:
        client["page"].close()
    client["socket"].close()


def close():
    """Release the web server when the program stops."""
    global _server, _page_size
    for client in _clients:
        _close_client(client)
    _clients.clear()
    if _server is not None:
        _server.close()
        _server = None
    _page_size = 0


def _advance(client, readings):
    """Read or send at most one chunk, then return to the sensor loop."""
    sock = client["socket"]
    if not client["sending"]:
        piece = sock.recv(512)
        if piece is None:
            return True
        if not piece or len(client["request"]) + len(piece) > 2048:
            return False
        client["last_active"] = ticks_ms()
        client["request"] += piece
        if b"\r\n\r\n" not in client["request"]:
            return True
        method, path, version = client["request"].split(b"\r\n", 1)[0].split()
        path = path.split(b"?", 1)[0]
        status = "200 OK"
        if method == b"GET" and path == b"/":
            client["page"] = open("index.html", "rb")
            body, content_type, length = b"", "text/html; charset=utf-8", _page_size
        elif method == b"GET" and path == b"/data":
            body, content_type = json.dumps(readings).encode(), "application/json"
            length = len(body)
        else:
            status = "404 Not Found"
            body, content_type = b"Not found", "text/plain"
            length = len(body)
        headers = ("HTTP/1.0 " + status + "\r\nContent-Type: " + content_type
                   + "\r\nContent-Length: " + str(length)
                   + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n")
        # Send small JSON replies together, avoiding a separate tiny TCP write.
        client["output"] = headers.encode() + body
        client["request"] = b""
        client["sending"] = True
    if client["offset"] == len(client["output"]):
        if client["page"] is None:
            return False
        client["output"] = client["page"].read(1024)
        client["offset"] = 0
        if not client["output"]:
            return False
    sent = sock.send(memoryview(client["output"])[client["offset"]:])
    if sent:
        client["offset"] += sent
        client["last_active"] = ticks_ms()
    return sent != 0
