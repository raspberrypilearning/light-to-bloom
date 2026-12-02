## Measure the light

A light-dependent resistor (LDR) changes resistance when light falls on it. Connect it to a second resistor and your Pico can measure a voltage that rises as the light gets brighter.

--- task ---

In Thonny, stop the program. Unplug the USB cable before wiring the circuit. Fit the Pico across the centre gap of the breadboard with its USB socket at the left. Line up the pair of pins nearest the USB socket with row 1, as shown.

![Breadboard with the Pico at the left. The red wire connects 3V3 to the LDR. The blue wire joins GP26 to the LDR and resistor. Two black wires connect the resistor and Pico ground to the blue rail.](images/light-sensor.png)

Follow one connection at a time. On the board shown, holes F to J with the same number are connected together.

| Part | Where it goes on the breadboard shown |
| --- | --- |
| LDR | Put its legs in J27 and J30. Either leg can go in either hole. |
| 10 kΩ resistor | Put its legs in H23 and H27. The LDR and resistor now share row 27. |
| Red wire | Connect I5 to H30. This joins **3V3 OUT** (physical pin 36) to one leg of the LDR. |
| Blue wire | Connect I10 to I27. This joins **GP26** (physical pin 31) to the shared sensor and resistor row. |
| Two black wires | Connect G23 to the bottom blue rail. Connect A13 to the same rail. This joins the resistor to **GND** (physical pin 13). |

--- /task ---

--- task ---

Plug the USB cable back in and open the Pico’s **main.py**. Below the four constants and above `readings`, add this line. The `26` is the GPIO number printed as **GP26** on a pinout.

```python
ldr = AnalogInputDevice(26)
```

--- /task ---

### Now run your code

--- task ---

Save **main.py** on the Pico and click **Run**. Cover the LDR with your hand and type this in the Shell.

```python
print(ldr.value)
```

Write down the number as **dark**. Uncover the LDR, give it the brightest light you plan to use, and repeat the command. Write that number down as **bright**. You can press **Up** and **Enter** to repeat a Shell command.

Try half shade. Where does the new number fall between your two readings?

--- /task ---

--- collapse ---
---
title: My reading hardly changes
---

The bright reading should be higher than the dark reading. Unplug the Pico and follow the blue wire. One end must reach GP26 and the other must share a connected row with one LDR leg and one resistor leg. Check that the free LDR leg goes to 3V3 OUT and the free resistor leg goes to ground. Reconnect and try again.

--- /collapse ---
