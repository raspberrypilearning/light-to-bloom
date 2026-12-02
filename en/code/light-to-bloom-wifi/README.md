# Light to bloom: Pico Wi-Fi version

The Pico 2 W gets the wind direction, reads the LDR and serves a Three.js water lily. Open the page on a phone or computer on
the same Wi-Fi network. The browser renders the flower and loads Three.js from
jsDelivr. The Pico streams the HTML from flash in 1 KB chunks and serves live
readings at `/data`.

Students work in `main.py`: weather and light readings. The
teacher prepares `connection.py`, which contains the Wi-Fi settings and web
server code. The page remains in `index.html`.

The original [USB version](../light-to-bloom/README.md) is kept separately.
You do not need to run its host app for this version.

## Set up in Thonny

1. Select **MicroPython (Raspberry Pi Pico)** and your Pico's USB port.
2. Back up the current `main.py` from the Pico before replacing it. The original
   USB program also remains in `../light-to-bloom/pico/main.py`.
3. Use **Tools → Manage packages** to install **picozero 0.6.1 or later** and
   **requests** on the Pico. Use the MicroPython packages, not the host computer's
   libraries. Confirm `from picozero import AnalogInputDevice` works in the Pico shell.
4. The teacher opens `connection.example.py`, enters the 2.4 GHz Wi-Fi name and
   password at the top, and saves it **on the Pico** as `connection.py`. Keep
   this file private; Git ignores this filename. If upgrading the working
   version, copy the values from the Pico's existing `wifi_config.py`. That old
   file is no longer used, but can remain for rollback.
5. In `main.py`, change `LATITUDE` and `LONGITUDE` to your location. The supplied
   coordinates are London examples. Later, calibrate `DARK` and `BRIGHT` using
   the `raw` sensor reading at `/data`.
6. Copy `index.html` and the updated `main.py` to the Pico's root folder,
   alongside `connection.py`. All three files must be on the Pico, not just
   saved on the Pi 500. Restart after uploading so the helper is reloaded.
7. Run `main.py`. Thonny prints an address such as `http://192.168.1.42`.
8. Open the printed address in a browser on the same network. You can close
   Thonny afterwards. The Pico runs `main.py` when powered up again.

The browser needs internet access for Three.js, and the Pico needs internet for
weather. Some school/guest networks prevent devices talking to one another;
use a network that permits local connections and does not require a web login.
The Pico's address may change after restarting; read the new address in Thonny.

## Wiring

| Connection | Pico |
| --- | --- |
| LDR / 10 kΩ resistor junction | GP26 |
| Other LDR leg | 3V3 OUT |
| Other 10 kΩ resistor leg | GND |

Power the Pico over USB. Shine a light on the LDR to open the flower.

## Read the code in order

1. **`get_wind_direction()`** asks Open-Meteo for one number, from 0 to 360.
2. **`main()`** reads the light and serves it to the browser. A timer
   checks the weather every five minutes.

Students only need these three calls to the supplied helper:

```python
import connection

connection.start()           # Connect and prepare the webpage once.
connection.update(readings)  # Share the latest readings each time around the loop.
connection.close()           # Close the server when the program stops.
```

The actual program places these calls before the loop, inside the loop and in
its cleanup block respectively. Students do not need to write the networking
code. Inside `connection.py`, `/` sends HTML and `/data` sends readings.

The page and light readings briefly pause during each
weather request. A socket timeout limits ordinary network waits, but DNS lookup and
TLS connection behaviour can add time. Failed requests keep the last direction
and retry after a minute. If Wi-Fi disconnects, reconnect and restart the program.
This version has no background threads. The web helper uses non-blocking
sockets and sends one small chunk per loop so idle browser connections cannot
stop light sampling. An idle request expires after two seconds. Once the Pico
starts sending the HTML, it allows up to 15 seconds between writes so the
browser can pause partway through loading the page. Wi-Fi power saving is disabled for this
mains-powered installation to keep sensor replies responsive.

The Pico samples the LDR every 100 ms. It calibrates and clamps the reading
before smoothing it with equal weights for the previous value and new reading.
This avoids retaining an over-range bright value after the light is removed.
`/data` also includes `sample_ms`, the Pico timestamp of its latest light sample.

## Flower and camera

The LDR is the only control for flower openness: calibrated light 0 closes the
flower and 1 opens it fully. Intermediate values blend smoothly. Sensor mode
has no onscreen controls, no automatic day cycle, and no Space-key override.
If a request fails, the browser holds the last valid values and retries.

Wind direction controls the camera's horizontal orbit. North is -Z and east is
+X; the camera views the flower from the direction the wind comes from. Drag or
use the arrow keys to explore, and scroll or pinch to zoom. Two seconds after
interaction ends, the camera eases back to the wind bearing with an eight-second
time constant, taking the shortest path across north. Height and zoom remain
where you set them.

The browser polls `/data` up to ten times per second without overlapping
requests, and stops polling in hidden tabs. A 0.12-second smoothing time constant
keeps the flower moving between readings, equally in both directions. Weather requests can briefly delay sensor updates; rendering continues
in the browser. Rendering requires WebGL 2; performance depends on the viewing
device, not on the Pico's processor. Sensor mode uses smaller shadows, omits
depth of field and multisampling, and lowers resolution when needed for the Pi
500. Reflections, bloom and the procedural flower remain.

The scene source is [the water lily demo](../../resources/three-flower/index.html). That file
retains its standalone manual demo. After editing it, run:

```text
python3 en/resources/three-flower/build_sensor_page.py
```

This updates this folder's `index.html` with sensor mode enabled by default.
Upload that page and the updated `connection.py` to the Pico. For calibration,
open `http://<pico-address>/data`, cover and illuminate the LDR, and use the `raw`
values for `DARK` and `BRIGHT` in `main.py`.

## Roll back

Stop the Wi-Fi program in Thonny. Restore the previous USB `main.py` to the Pico,
then restart it with the mount aligned north. Close Thonny and run the original
Pi 500 host app at `~/light-to-bloom/host/app.py`.
The extra `index.html` and `wifi_config.py` files can remain on the Pico; the
USB version does not use them. The original USB version uses the earlier motor wiring.

For the previous all-in-one Wi-Fi version, restore its `main.py` and keep its
`wifi_config.py`. The new `connection.py` is unused by either older version.
The Pi 500's `backups/` folder holds a copy of the files from before this change.

## References

- [picozero AnalogInputDevice](https://picozero.readthedocs.io/en/latest/api.html#analoginputdevice)
- [MicroPython Wi-Fi](https://docs.micropython.org/en/latest/rp2/quickref.html#networking)
- [MicroPython sockets](https://docs.micropython.org/en/latest/library/socket.html)
- [MicroPython requests](https://github.com/micropython/micropython-lib/tree/master/python-ecosys/requests)
- [Open-Meteo](https://open-meteo.com/en/docs)

## Regression checks

On a development computer, run `python3 en/code/light-to-bloom-wifi/test_connection.py`
to check idle connections, fragmented requests, partial writes and full-page
streaming. The test uses local TCP sockets and does not access the Pico.

The [Playwright checks](../../resources/three-flower/test_sensor_browser.py) verify that sensor
input owns openness, opening and closing are symmetric, motion continues between
readings, and dragging temporarily overrides the wind bearing.
