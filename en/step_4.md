## Connect your Pico to Wi-Fi

Your Pico can send a webpage to another device over Wi-Fi. Try sending the flower a light reading of `0.5` before you wire up the sensor.

--- task ---

Open **main.py** from the **Raspberry Pi Pico** pane. Find `connection.start()` inside the `main()` function. It uses the network name and password you saved in **connection.py**.

Click **Run**. When the starter message appears, click in the Shell, type the following, and press **Enter**.

```python
main()
```

Wait for a line beginning with **Open http://**. This is the address your network gave your Pico.

![Thonny’s Shell showing main() and a message with the Pico’s web address.](images/thonny-wifi-address.png)

--- /task ---

### Now run your code

--- task ---

Leave the program running. On a computer or phone connected to the same network, type **your Pico’s address** into the browser’s address bar. Include `http://` and add `/data` to the end.

Look for `"light": 0.5` in the reply. That number travelled from the Pico to your browser. Now remove `/data` from the address and press **Enter**. You should see a partly open flower.

--- /task ---

--- collapse ---
---
title: My browser cannot reach the Pico
---

If Thonny reports **Wi-Fi did not connect**, open **connection.py** in the **Raspberry Pi Pico** pane. Check that the network name and password match your Wi-Fi details, including capital letters. Save any changes on the Pico. Click **Stop/Restart backend**, open **main.py** on the Pico and click **Run**. Then type `main()` in the Shell.

If Thonny prints an address, use that exact address on a device connected to the same network. If `/data` works but the flower page stays blank or gets stuck on **Growing a water lily…**, leave the Pico running and reload the flower page. If it still does not open, check that **index.html** is on the Pico and the browser can access the internet.

--- /collapse ---
