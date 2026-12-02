## What you will make

Open a water lily with light. Shine a torch on a sensor and the petals unfold in your browser. Shade it with your hand and they close. Drag to look around the pond, then let go and the view slowly turns back towards the wind.

--- no-print ---

<video width="640" controls playsinline preload="metadata" poster="images/banner.png">
<source src="images/light-to-bloom-demo.mp4" type="video/mp4">
</video>

Watch the petals open, close, and open again. Towards the end, look at the lily pads. How can you tell when the camera moves?

--- /no-print ---

--- print-only ---

![An open pink water lily surrounded by lily pads.](images/banner.png)

--- /print-only ---

### You will need

- A Raspberry Pi Pico 2 W with pin headers and a USB data cable
- A breadboard, a light-dependent resistor (LDR), a 10 kΩ resistor and four jumper wires
- A computer with Thonny and a web browser, and access to Wi-Fi
- The three starter files from your teacher, or the download links below

--- collapse ---
---
title: Prepare the starter files and Wi-Fi
---

Create a folder called **starter** on your computer. Right-click each link, choose **Save link as**, and save all three files in that folder with the names shown.

- [main.py](resources/starter/main.py) is the program you will edit.
- [index.html](resources/starter/index.html) displays the flower.
- [connection.py](resources/starter/connection.py) connects the Pico to Wi-Fi and serves the flower page.

If you are preparing the kit, open the downloaded **connection.py** on your computer. Replace `YOUR_WIFI_NAME` and `YOUR_WIFI_PASSWORD` with the details for your project network, inside the quotation marks. Save the file. Keep this prepared copy private.

Use a 2.4 GHz network that lets the Pico and computer talk to each other. The Pico needs internet access for the weather. The browser needs internet access to load Three.js, which draws the flower.

Select the Pico interpreter in Thonny. Under **Tools → Manage packages**, install **picozero** version 0.6.1 or later on the Pico. The project also uses **requests**. Try `import requests` in the Pico Shell and install **requests** there using the same package menu if the import fails.

--- /collapse ---

### Now run your code

--- task ---

Plug the Pico into your computer. In Thonny, select **MicroPython (Raspberry Pi Pico)** at the bottom right and choose your board. For help installing Thonny or adding MicroPython to a new board, use the [Introduction to Raspberry Pi Pico guide](https://projects.raspberrypi.org/en/projects/introduction-to-the-pico/0).

In the **Shell**, type this at the `>>>` prompt and press **Enter**.

```python
print("Hello from my Pico!")
```

When the words appear on the next line, your Pico is running Python.

--- /task ---
