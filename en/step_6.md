## Make your flower bloom

--- task ---

In the Pico’s **main.py**, find the light value inside the loop. Delete the comment above it and set the value to **0**. Keep it lined up with the next line.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 27
line_highlights: 27
---
                readings["light"] = 0
                last_reading = ticks_ms()
--- /code ---

At the bottom, replace the starter message with this.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 36
line_highlights:
---
main()
--- /code ---

Save and run. Open the flower page. Try **1** instead of **0** and run again. What happens to the petals?

--- /task ---

--- task ---

Click **Stop**. Swap the fixed number for your sensor reading.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 27
line_highlights:
---
                readings["light"] = ldr.value
--- /code ---

--- /task ---

### Now run your code

--- task ---

Save and run. Slowly pass your hand over the sensor. Can you hold the petals halfway open?

--- /task ---
