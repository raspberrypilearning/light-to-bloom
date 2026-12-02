## Set up your Pico and project files

### You will need

- A Raspberry Pi Pico 2 W with pins and a USB data cable
- A breadboard, a light-dependent resistor (LDR), a 10 kΩ resistor and four jumper wires
- A computer with Thonny, a web browser and Wi-Fi

--- task ---

Create a folder called **light-to-bloom** on your computer.

--- /task ---

--- task ---

Right-click each file and choose **Save link as**. Save all three in **light-to-bloom**.

- [main.py](resources/main.py) — your Python program
- [index.html](resources/index.html) — the flower page
- [connection.py](resources/connection.py) — the Wi-Fi code

--- /task ---

--- task ---

Plug in your Pico. In Thonny, click the bottom-right corner and choose **MicroPython (Raspberry Pi Pico)**.

New to Thonny? The [Pico setup guide](https://projects.raspberrypi.org/en/projects/introduction-to-the-pico/0) will help.

--- /task ---

--- task ---

Open **connection.py** on your computer. Find these lines.

--- code ---
---
language: python
filename: connection.py
line_numbers: true
line_number_start: 14
line_highlights:
---
WIFI_NAME = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
--- /code ---

Type your Wi-Fi name and password inside the quotes. Here’s a made-up example.

--- code ---
---
language: python
filename: connection.py
line_numbers: true
line_number_start: 14
line_highlights:
---
WIFI_NAME = "Lily Pond"
WIFI_PASSWORD = "pink-petals"
--- /code ---

Save your copy. Keep your password private.

--- /task ---

--- task ---

Choose **Tools → Manage packages**. Search for **picozero** and install version 0.6.1 or later on your Pico.

--- /task ---

--- task ---

Click next to **>>>** in the **Shell**. Type this and press **Enter**.

--- code ---
---
language: python
filename: Shell
line_numbers: true
line_number_start: 1
line_highlights:
---
import requests
--- /code ---

If **>>>** comes back, you’re ready. If you see **ImportError**, install **requests** from **Tools → Manage packages** and try again.

--- /task ---

### Now run your code

--- task ---

Say hello in the Shell.

--- code ---
---
language: python
filename: Shell
line_numbers: true
line_number_start: 1
line_highlights:
---
print("Hello from my Pico!")
--- /code ---

Press **Enter**. Did your Pico say hello back?

--- /task ---
