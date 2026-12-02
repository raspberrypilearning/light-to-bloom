## Challenge – grow a night flower

Can you grow a flower that opens in the dark and closes in torchlight?

--- task ---

Stop the program. Find **flower_openness** in **main.py**. What should it return for dark, bright and halfway between? Change its last line to make that happen.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 21
line_highlights: 23
---
def flower_openness(raw):
    level = (raw - DARK) / (BRIGHT - DARK)
    return max(0, min(1, level))
--- /code ---

--- /task ---

--- collapse ---
---
title: A little hint
---

Try these in the Shell. What happens to each number?

--- code ---
---
language: python
filename: Shell
line_numbers: true
line_number_start: 1
line_highlights:
---
print(1 - 0)
print(1 - 0.5)
print(1 - 1)
--- /code ---

--- /collapse ---

### Now run your code

--- task ---

Save and run. Cover the sensor, shine a light, then try half shade. Does your night flower bloom under your hand?

--- /task ---
