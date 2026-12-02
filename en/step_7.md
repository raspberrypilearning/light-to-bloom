## Help your flower open fully

Let’s make your darkest shadow close the flower and your brightest light open it wide.

--- task ---

Stop the program. In **main.py**, replace these example numbers with your two readings. **BRIGHT** must be bigger than **DARK**.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 10
line_highlights:
---
DARK = 0.1
BRIGHT = 0.9
--- /code ---

Add this function above **def main()**. It turns your dark reading into **0** and your bright reading into **1**.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 21
line_highlights:
---
def flower_openness(raw):
    level = (raw - DARK) / (BRIGHT - DARK)
    return max(0, min(1, level))
--- /code ---

--- /task ---

--- task ---

At the bottom, swap **main()** for these three test lines. Run the file.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 41
line_highlights:
---
print(flower_openness(DARK))
print(flower_openness((DARK + BRIGHT) / 2))
print(flower_openness(BRIGHT))
--- /code ---

Did you get **0**, about **0.5**, and **1**? Put **main()** back in place of the test lines.

--- /task ---

--- task ---

In the loop, change the light line to use your function.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 32
line_highlights:
---
                readings["light"] = flower_openness(ldr.value)
--- /code ---

--- /task ---

### Now run your code

--- task ---

Save and run. Try a shadow, torchlight, then a little of each. Can you stop the flower just as it starts to open?

--- /task ---

--- collapse ---
---
title: My petals twitch
---

Try these two lines in place of the light line. They move the petals halfway towards each new reading.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 32
line_highlights:
---
                level = flower_openness(ldr.value)
                readings["light"] = (readings["light"] + level) / 2
--- /code ---

Run it again. Which way feels smoother?

--- /collapse ---
