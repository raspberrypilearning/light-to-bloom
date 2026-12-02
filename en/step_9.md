## Let the wind guide the view

--- task ---

Stop the program. Remove **print(get_wind_direction())** from **main()**. Try this near the top of the file.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 18
line_highlights:
---
readings = {"light": 0.5, "wind_direction": 0}
--- /code ---

Run it and pick a lily pad to watch. Change **0** to **90** and run again. See it move? Stop and put **None** back.

--- /task ---

--- task ---

Above **def main()**, add this function. It gets fresh wind every five minutes. If the weather check fails, it tries again in one minute.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 42
line_highlights:
---
def update_wind():
    try:
        direction = get_wind_direction()
    except:
        print("Weather unavailable. Trying again in a minute.")
        return 60

    readings["wind_direction"] = direction
    print("Wind direction:", direction)
    return 300
--- /code ---

--- /task ---

--- task ---

In **main()**, add the highlighted lines. Match the spaces at the start of each line. Your Pico can now read the light while it waits for the next weather check.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 54
line_highlights: 57, 60-62
---
def main():
    connection.start()
    try:
        next_weather = ticks_ms()
        last_reading = ticks_ms()
        while True:
            if ticks_diff(ticks_ms(), next_weather) >= 0:
                wait = update_wind()
                next_weather = ticks_add(ticks_ms(), wait * 1000)
--- /code ---

--- /task ---

### Now run your code

--- task ---

Save and run. Look for **Wind direction** in the Shell. Open the flower page and drag the pond sideways. Let go and watch the view drift back. Can you close the petals while it turns?

--- /task ---
