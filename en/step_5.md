## Measure the light

The LDR is your light sensor. How dark is your shadow?

--- task ---

Stop the program and unplug your Pico. Build the circuit in the picture.

![The red wire goes from 3V3 OUT to the LDR. The blue wire joins GP26 to the LDR and resistor. The black wires join the resistor to GND.](images/light-sensor.png)

- **3V3 OUT** goes to one leg of the LDR.
- **GP26** goes to the other LDR leg and one leg of the 10 kΩ resistor.
- **GND** goes to the free leg of the resistor.

--- /task ---

--- task ---

Plug the Pico back in. Open its **main.py**. Add the sensor just above **readings**.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 17
line_highlights: 17
---
ldr = AnalogInputDevice(26)
readings = {"light": 0.5, "wind_direction": None}
--- /code ---

--- /task ---

### Now run your code

--- task ---

Save and run **main.py**. Cover the sensor and try this in the Shell.

--- code ---
---
language: python
filename: Shell
line_numbers: true
line_number_start: 1
line_highlights:
---
print(ldr.value)
--- /code ---

Write down your **dark** number. Shine a light on the sensor. Press **↑** then **Enter** to try again. Write down your **bright** number.

--- /task ---

--- collapse ---
---
title: My numbers hardly change
---

Unplug your Pico. Trace the wire from **GP26** to where the LDR and resistor meet. Check **3V3 OUT** and **GND** against the picture, then try again.

--- /collapse ---
