## Set up your Pico and project files

### You will need

- A Raspberry Pi Pico 2 W with pin headers and a USB data cable
- A breadboard, a light-dependent resistor (LDR), a 10 kΩ resistor and four jumper wires
- A computer with Thonny, a web browser and access to Wi-Fi

--- task ---

Create a folder called **light-to-bloom** on your computer.

--- /task ---

--- task ---

Save these three files in your **light-to-bloom** folder. Right-click each link and choose **Save link as**.

- [main.py](resources/main.py) is the program you will edit.
- [index.html](resources/index.html) shows the flower in your browser.
- [connection.py](resources/connection.py) connects your Pico to Wi-Fi.

--- /task ---

--- task ---

Plug your Pico into your computer with the USB cable. Open Thonny. In the bottom-right corner, select **MicroPython (Raspberry Pi Pico)** and choose your board.

If this is your first time using a Pico, the [Introduction to Raspberry Pi Pico guide](https://projects.raspberrypi.org/en/projects/introduction-to-the-pico/0) can help you get Thonny and MicroPython ready.

--- /task ---

--- task ---

In Thonny, open **connection.py** from the **light-to-bloom** folder on your computer. Find these two lines near the top.

```python
WIFI_NAME = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
```

Replace the words inside the quotes with the name and password of the Wi-Fi your computer uses. For example, if the network were called **Lily Pond** and its password were **pink-petals**, the lines would look like this.

```python
WIFI_NAME = "Lily Pond"
WIFI_PASSWORD = "pink-petals"
```

Save the file with your own Wi-Fi details. Keep this copy private because it contains your password.

--- /task ---

--- task ---

In Thonny, choose **Tools → Manage packages**. Search for **picozero** and install version 0.6.1 or later on your Pico.

--- /task ---

--- task ---

Your Pico uses **requests** to get the weather. To check whether it is ready, type this in Thonny’s **Shell** and press **Enter**.

```python
import requests
```

If the Shell shows the `>>>` prompt again, you are ready. If it says **ImportError**, install **requests** using **Tools → Manage packages**, then try the line again.

--- /task ---

### Now run your code

--- task ---

Type this in the **Shell** and press **Enter**.

```python
print("Hello from my Pico!")
```

When you see **Hello from my Pico!**, your Pico has run your first line of Python.

--- /task ---
