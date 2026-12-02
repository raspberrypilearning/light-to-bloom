## Find the wind direction

--- task ---

Stop the program. These numbers in **main.py** tell the Pico where to find the weather. Keep London or find your town’s latitude and longitude on [Open-Meteo](https://open-meteo.com/en/docs).

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 14
line_highlights:
---
LATITUDE = 51.5074
LONGITUDE = -0.1278
--- /code ---

--- /task ---

--- task ---

Above **def main()**, add this function. It asks for the wind direction at your chosen place.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 26
line_highlights:
---
def get_wind_direction():
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}"
        f"&longitude={LONGITUDE}&current=wind_direction_10m"
    )
    gc.collect()
    response = requests.get(url, timeout=5)
    try:
        if response.status_code != 200:
            raise ValueError("Weather unavailable")
        weather = response.json()
        return weather["current"]["wind_direction_10m"]
    finally:
        response.close()
--- /code ---

--- /task ---

### Now run your code

--- task ---

Inside **main()**, add the highlighted line just below **try:**.

--- code ---
---
language: python
filename: main.py
line_numbers: true
line_number_start: 42
line_highlights: 45
---
def main():
    connection.start()
    try:
        print(get_wind_direction())
        last_reading = ticks_ms()
--- /code ---

Save and run. Find the number in the Shell. It tells you where the wind comes from.

| North | East | South | West |
| --- | --- | --- | --- |
| 0° or 360° | 90° | 180° | 270° |

Which way is your wind blowing from?

--- /task ---

--- collapse ---
---
title: I can’t get the weather
---

Check that your Pico can reach the internet. Check the web address in your code, including both **&** signs, and try again.

--- /collapse ---
