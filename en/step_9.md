## Challenge – grow a night flower

Some flowers open after sunset. Can you make your water lily bloom when you cover the sensor and close when you shine a light on it?

--- task ---

Stop the program. Find `flower_openness(raw)` in **main.py**. Decide what the function should return for your `DARK` reading, for `BRIGHT` and for a reading halfway between them.

Change the function so those three predictions come true.

--- /task ---

--- collapse ---
---
title: I need a hint
---

Your flower already uses the whole range from `0` to `1`. Try these in the Shell and look for a pattern.

```python
print(1 - 0)
print(1 - 0.5)
print(1 - 1)
```

How could you use the same idea on the value your function returns?

--- /collapse ---

### Now run your code

--- task ---

Save and run **main.py**. Cover the LDR, give it bright light, then try half shade. Check each result against your predictions.

Ask someone to make your flower bloom without touching the computer. What clue could you give them?

--- /task ---
