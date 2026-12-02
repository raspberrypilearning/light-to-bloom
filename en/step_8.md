## Let the wind guide the view

The flower page already knows how to turn the camera. Give it a bearing in `readings["wind_direction"]` and see which way it turns.

--- task ---

Stop the program and remove the test line `print(get_wind_direction())`. In the `readings` dictionary near the top of **main.py**, change `"wind_direction": None` to `"wind_direction": 0`. Save, run and give the camera time to settle. Pick a lily pad at the edge of the screen to use as a landmark.

Try `90` in place of `0` and run again. Watch where the lily pad moves as the view turns from north to east. When you have tested both bearings, stop the program and put `None` back.

--- /task ---

--- task ---

Below `get_wind_direction()` and above `main()`, add a function called `update_wind()`.

```python
def update_wind():
    try:
        direction = get_wind_direction()
    except:
        print("Weather unavailable. Trying again in a minute.")
        return 60

    readings["wind_direction"] = direction
    print("Wind direction:", direction)
    return 300
```

A successful lookup updates the camera bearing and returns the number of seconds to wait before asking again. If the lookup fails, the Pico keeps the last bearing and returns a shorter wait. The light sensor can still open the flower.

--- /task ---

--- task ---

Inside `main()`, find `last_reading = ticks_ms()` just before the loop. Add this line directly above it at the same indentation.

```python
next_weather = ticks_ms()
```

Immediately below `while True:`, insert these three lines. Line up the new `if` with the existing `if` that checks the light sensor.

```python
if ticks_diff(ticks_ms(), next_weather) >= 0:
    wait = update_wind()
    next_weather = ticks_add(ticks_ms(), wait * 1000)
```

The first lookup is due straight away. After that, the Pico checks the clock each time around the loop. Multiplying by `1000` turns seconds into milliseconds. The Pico can keep taking light readings between weather lookups.

--- /task ---

--- collapse ---
---
title: Check the indentation in main()
---

Here is the loop with the smoothing experiment from step 6 included. If you chose the direct sensor response, your light update will be the single line that calls `flower_openness(ldr.value)`.

```python
def main():
    connection.start()
    try:
        next_weather = ticks_ms()
        last_reading = ticks_ms()
        while True:
            if ticks_diff(ticks_ms(), next_weather) >= 0:
                wait = update_wind()
                next_weather = ticks_add(ticks_ms(), wait * 1000)

            if ticks_diff(ticks_ms(), last_reading) >= 100:
                level = flower_openness(ldr.value)
                readings["light"] = (readings["light"] + level) / 2
                last_reading = ticks_ms()

            connection.update(readings)
            sleep(0.002)
    finally:
        connection.close()
```

--- /collapse ---

### Now run your code

--- task ---

Save and run **main.py**. Find **Wind direction** in the Shell, then open your flower page. Drag sideways to look at a different lily pad. Let go. After about two seconds the view starts to drift back towards the wind.

Shade the sensor while the camera is turning. Can you close the flower and still see the view move? You can also refresh `/data` to see both values together.

--- /task ---
