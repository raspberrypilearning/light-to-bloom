## Connect your Pico to Wi-Fi

--- task ---

Run **main.py** on your Pico. At **>>>** in the Shell, type this and press **Enter**.

--- code ---
---
language: python
filename: Shell
line_numbers: true
line_number_start: 1
line_highlights:
---
main()
--- /code ---

Look for **Open** in the Shell. The address beside it starts with **http://**.

![The Shell showing the web address to open.](images/thonny-wifi-address.png)

--- /task ---

### Now run your code

--- task ---

Leave the Pico running. On a computer or phone using the same Wi-Fi, open the address from your Shell. Your flower should be halfway open.

Add **/data** to the end of the address. Can you spot **"light": 0.5**? That’s the number holding the petals halfway open.

--- /task ---

--- collapse ---
---
title: My flower won’t load
---

**Wi-Fi did not connect?** Check the name and password in **connection.py** on the Pico. Save, click **Stop/Restart backend**, then run **main.py** and type **main()** in the Shell.

**Got an address?** Check you used the one in your Shell. If **/data** works, check **index.html** is on the Pico and your browser has internet access.

--- /collapse ---
