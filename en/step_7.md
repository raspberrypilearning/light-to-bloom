## Help your flower open fully

Suppose your sensor reads `0.2` under your hand and `0.8` in torchlight. You want `0.2` to close the flower completely and `0.8` to open it fully. Calibrating the sensor lets you use the light available in your room.

--- task ---

Stop the program. At the top of the Pico’s **main.py**, set `DARK` and `BRIGHT` to the two numbers you recorded. Use a bright reading that is larger than your dark reading.

Write `flower_openness(raw)` above `def main():`.

```python
def flower_openness(raw):
    level = (raw - DARK) / (BRIGHT - DARK)
    return max(0, min(1, level))
```

Subtracting `DARK` makes your darkest reading start at zero. Dividing by the distance from `DARK` to `BRIGHT` makes your brightest reading reach one. The last line keeps the result between zero and one, even if somebody brings a brighter torch.

--- /task ---

--- task ---

Temporarily replace the `main()` call at the bottom with these three lines. Predict each result, then click **Run**.

```python
print(flower_openness(DARK))
print(flower_openness((DARK + BRIGHT) / 2))
print(flower_openness(BRIGHT))
```

Look for `0`, about `0.5`, and `1`. Restore the `main()` call in place of the three test lines.

--- /task ---

--- task ---

Inside the loop, pass the latest LDR reading into your new function.

```python
readings["light"] = flower_openness(ldr.value)
```

--- /task ---

### Now run your code

--- task ---

Save and run the program. Use the same shadow and bright light you used when taking your readings. Can you make the flower close fully, open fully, then hold it somewhere in between?

--- /task ---

--- collapse ---
---
title: Experiment with smoother petals
---

If the petals twitch when your hand is still, try averaging two values. Replace the line you just added with these two lines at the same indentation.

```python
level = flower_openness(ldr.value)
readings["light"] = (readings["light"] + level) / 2
```

Each update takes the flower halfway from its previous value to the new one. Run the program again. Hold your hand still, then move it away quickly. Which version do you prefer?

--- /collapse ---
