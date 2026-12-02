"""Run on desktop Python: exercise the Pico server with real slow TCP clients."""

import importlib.util
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import threading
import time
import types
import unittest


class ConnectionTests(unittest.TestCase):
    def setUp(self):
        sys.modules.setdefault("network", types.SimpleNamespace())
        time.ticks_ms = lambda: int(time.monotonic() * 1000)
        time.ticks_diff = lambda a, b: a - b
        spec = importlib.util.spec_from_file_location(
            "connection", Path(__file__).with_name("connection.example.py")
        )
        self.server = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.server)
        self.directory = tempfile.TemporaryDirectory()
        self.old_directory = os.getcwd()
        os.chdir(self.directory.name)
        self.page = b"flower page\n" * 7000
        Path("index.html").write_bytes(self.page)
        self.server._page_size = len(self.page)
        self.server._wifi = types.SimpleNamespace(isconnected=lambda: True)
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(4)
        listener.setblocking(False)
        self.address = listener.getsockname()
        self.server._server = listener
        self.stop = threading.Event()
        self.samples = 0
        self.errors = []
        self.clients = []

        def loop():
            last_sample = 0
            try:
                while not self.stop.is_set():
                    if time.monotonic() - last_sample >= 0.02:
                        self.samples += 1
                        last_sample = time.monotonic()
                    self.server.update({"light": 0.25, "sample": self.samples})
                    time.sleep(0.001)
            except Exception as error:
                self.errors.append(error)

        self.thread = threading.Thread(target=loop)
        self.thread.start()

    def tearDown(self):
        self.stop.set()
        self.thread.join(timeout=2)
        for client in self.clients:
            client.close()
        self.server.close()
        os.chdir(self.old_directory)
        self.directory.cleanup()
        self.assertFalse(self.thread.is_alive())
        self.assertEqual(self.errors, [])

    def connect(self):
        client = socket.create_connection(self.address, timeout=1)
        self.clients.append(client)
        return client

    def receive(self, client):
        reply = b""
        while True:
            chunk = client.recv(4096)
            if not chunk:
                break
            reply += chunk
        headers, body = reply.split(b"\r\n\r\n", 1)
        self.assertIn(b"Content-Length: " + str(len(body)).encode(), headers)
        return headers, body

    def test_idle_connection_does_not_stall_sensor_or_other_browser(self):
        self.connect()  # Browser preconnect: opens a socket but sends nothing.
        time.sleep(0.08)
        before = self.samples
        client = self.connect()
        started = time.monotonic()
        client.sendall(b"GET /data HTTP/1.1\r\nHost: pico\r\n\r\n")
        headers, body = self.receive(client)
        self.assertLess(time.monotonic() - started, 0.2)
        self.assertEqual(json.loads(body)["light"], 0.25)
        time.sleep(0.12)
        self.assertGreaterEqual(self.samples - before, 4)

    def test_fragmented_request_and_full_page_stream(self):
        client = self.connect()
        client.sendall(b"GET /?sensor=1 HTTP/1.1\r\n")
        time.sleep(0.05)
        client.sendall(b"Host: pico\r\n\r\n")
        headers, body = self.receive(client)
        self.assertIn(b"200 OK", headers)
        self.assertEqual(body, self.page)
        self.assertGreater(self.samples, 3)

    def test_page_survives_a_pause_while_sensor_requests_continue(self):
        self.server.CLIENT_IDLE_MS = 40
        paused = threading.Event()
        resume = threading.Event()
        advance = self.server._advance

        def pause_page(client, readings):
            if client["page"] is not None and not resume.is_set():
                paused.set()
                return True
            return advance(client, readings)

        self.server._advance = pause_page
        page = self.connect()
        page.sendall(b"GET / HTTP/1.0\r\n\r\n")
        self.assertTrue(paused.wait(timeout=1))
        time.sleep(0.12)
        data = self.connect()
        data.sendall(b"GET /data HTTP/1.0\r\n\r\n")
        self.assertEqual(json.loads(self.receive(data)[1])["light"], 0.25)
        resume.set()
        self.assertEqual(self.receive(page)[1], self.page)

    def test_missing_path_and_oversize_request(self):
        client = self.connect()
        client.sendall(b"GET /missing HTTP/1.1\r\n\r\n")
        headers, body = self.receive(client)
        self.assertIn(b"404 Not Found", headers)
        self.assertEqual(body, b"Not found")
        client = self.connect()
        client.sendall(b"X" * 2050)
        self.assertEqual(client.recv(1), b"")

    def test_partial_writes_preserve_every_byte(self):
        class PartialSocket:
            def __init__(self):
                self.output = bytearray()
                self.calls = 0

            def recv(self, size):
                return b"GET /data HTTP/1.1\r\n\r\n"

            def send(self, data):
                self.calls += 1
                if self.calls % 3 == 0:
                    return None  # MicroPython may report would-block this way.
                size = min(7, len(data))
                self.output.extend(data[:size])
                return size

        sock = PartialSocket()
        client = {"socket": sock, "request": b"", "output": b"", "offset": 0,
                  "page": None, "sending": False, "last_active": time.ticks_ms()}
        for _ in range(100):
            if not self.server._advance(client, {"light": 0.75}):
                break
        else:
            self.fail("Response never completed")
        headers, body = bytes(sock.output).split(b"\r\n\r\n", 1)
        self.assertEqual(json.loads(body), {"light": 0.75})
        self.assertIn(b"Content-Length: " + str(len(body)).encode(), headers)


if __name__ == "__main__":
    unittest.main()
