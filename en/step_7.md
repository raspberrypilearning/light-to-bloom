## Find the wind direction

When the wind comes from the east, you will look at the flower from the east. First, get a wind direction you can read in the Shell.

--- task ---

Stop the program. Choose a place for your flower’s weather. The starter coordinates are for London. Keep them or pick a town using the location search in the [Open-Meteo weather API](https://open-meteo.com/en/docs). Put its latitude and longitude into `LATITUDE` and `LONGITUDE` at the top of **main.py**.

Open-Meteo can return the current wind direction at 10 metres above ground. It calls that value `wind_direction_10m`.

--- /task ---

--- task ---

Above `def main():`, add a function to ask for the weather. The `f` before each string lets Python put your coordinates into the web address.

```python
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
```

The Pico makes room in memory with `gc.collect()`. A response code of `200` means the request succeeded. The return line opens the `current` part of the reply and picks out one number. The `finally` block closes the connection after the Pico has read the reply.

--- /task ---

### Now run your code

--- task ---

Inside `main()`, add `print(get_wind_direction())` as the first line under `try:`. The starter has already joined Wi-Fi at this point. Save and run the file.

Read the bearing in the Shell. A bearing describes where the wind comes from, measured clockwise from north.

```text
                North 0° or 360°
                       |
       West 270°  -----+-----  East 90°
                       |
                  South 180°
```

A reading of `45` means the wind comes from the north-east. Which direction does your reading describe?

--- /task ---

--- collapse ---
---
title: The weather request failed
---

Check that the Pico printed its web address before the error. Compare the URL in your code with the example, including the `&` characters. Your Pico needs internet access to contact Open-Meteo. Try running the program again.

--- /collapse ---
