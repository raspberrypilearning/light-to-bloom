# Light to bloom: Pico Wi-Fi version

The Pico 2 W gets the wind direction, turns the LDR on the stepper, reads the
light and serves a small web page. Open that page on a phone or computer on the
same Wi-Fi network. The browser loads flower images directly from the GitHub repository;
the images are never stored on the Pico.

Students work in `main.py`: weather, motor movement and light readings. The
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
   libraries. Confirm `from picozero import Stepper` works in the Pico shell.
4. The teacher opens `connection.example.py`, enters the 2.4 GHz Wi-Fi name and
   password at the top, and saves it **on the Pico** as `connection.py`. Keep
   this file private; Git ignores this filename. If upgrading the working
   version, copy the values from the Pico's existing `wifi_config.py`. That old
   file is no longer used, but can remain for rollback.
5. In `main.py`, change `LATITUDE` and `LONGITUDE` to your location. The supplied
   coordinates are London examples. Later, calibrate `DARK` and `BRIGHT` using
   the raw sensor reading on the page.
6. Copy `index.html` and the updated `main.py` to the Pico's root folder,
   alongside `connection.py`. All three files must be on the Pico, not just
   saved on the Pi 500. Restart after uploading so the helper is reloaded.
7. With motor power off, align the LDR mount north with its wires unwound. Leave
   slack for one full turn; do not force the gearbox. Power the motor and run
   `main.py`. Thonny prints an address such as `http://192.168.1.42`.
8. Open the printed address in a browser on the same network. You can close
   Thonny afterwards. The Pico runs `main.py` when powered up again.

The browser needs internet access for images, and the Pico needs internet for
weather. Some school/guest networks prevent devices talking to one another;
use a network that permits local connections and does not require a web login.
The Pico's address may change after restarting; read the new address in Thonny.

## Wiring

| Connection | Pico |
| --- | --- |
| Driver IN1, IN2, IN3, IN4 | GP5, GP4, GP3, GP2 respectively |
| LDR / 10 kΩ resistor junction | GP26 |
| Other LDR leg | 3V3 OUT |
| Other 10 kΩ resistor leg | GND |
| Driver − | Common GND |
| Driver + | 5 V, using VBUS for the USB-powered test setup |

Mount the LDR on the motor and illuminate it with an external light source.
There is no LED connected to the Pico. Keep the driver's jumper fitted and plug
the motor into its five-pin socket. Check breadboard contacts if a driver LED
does not light; a bad contact caused a missing channel during the hardware test.

For external motor power, disconnect power and remove the VBUS-to-driver wire
before connecting external regulated 5 V. Keep the grounds connected. Power the
Pico through its USB connector, for example from a USB supply; USB data is no
longer needed. Do not connect external +5 V to VBUS while USB is connected.

## Read the code in order

1. **`get_wind_direction()`** asks Open-Meteo for one number, from 0 to 360.
2. **`main()`** moves one motor step, reads the light, then repeats. A timer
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

The motor uses the same half-step sequence and 5 ms delay as the successful
hardware test. It holds its position between moves. Returning from 359° to 0°
takes the long way back to unwind the LDR wires. The step count is approximate;
re-align north after restarting or if the motor slips. Change `MOTOR_DIRECTION`
to `-1` if increasing angles turn anticlockwise when viewed from above.

To keep this a simple loop, weather requests are made only when the motor has
reached its target. The page and light readings briefly pause during each
request. A socket timeout limits ordinary network waits, but DNS lookup and
TLS connection behaviour can add time. Failed requests keep the last direction
and retry after a minute. If Wi-Fi disconnects, the program switches off the
motor and asks you to reconnect and restart. Ctrl+C also switches off the coils.
This version has no background threads or asynchronous code.

## Images on GitHub

The five supplied SVG illustrations are stored in `en/images/flowers/`:

https://raw.githubusercontent.com/raspberrypilearning/light-to-bloom/master/en/images/flowers/0.svg

They are numbered `0.svg` (closed) to `4.svg` (open). To use photos, add five JPGs
to that folder and change the `.svg` image filenames in `index.html` to `.jpg`,
including the first `<img>` and the JavaScript URLs. Keep the plant in the same
position and use matching dimensions. Commit and push the images to update the repository.
Copy the updated `index.html` to the Pico too, then restart it.

The Pico serves `index.html` from this folder. Its image URLs point to raw files
in the repository; its `/data` request goes to the Pico. GitHub Pages is not used.
The repository must remain public for these image URLs to work without signing in.

## Roll back

Stop the Wi-Fi program in Thonny. Restore the previous USB `main.py` to the Pico,
then restart it with the mount aligned north. Close Thonny and run the original
Pi 500 host app at `~/light-to-bloom/host/app.py`.
The extra `index.html` and `wifi_config.py` files can remain on the Pico; the
USB version does not use them. Both versions use the same wiring.

For the previous all-in-one Wi-Fi version, restore its `main.py` and keep its
`wifi_config.py`. The new `connection.py` is unused by either older version.
The Pi 500's `backups/` folder holds a copy of the files from before this change.

## References

- [picozero Stepper](https://picozero.readthedocs.io/en/latest/api.html#stepper)
- [MicroPython Wi-Fi](https://docs.micropython.org/en/latest/rp2/quickref.html#networking)
- [MicroPython sockets](https://docs.micropython.org/en/latest/library/socket.html)
- [MicroPython requests](https://github.com/micropython/micropython-lib/tree/master/python-ecosys/requests)
- [Open-Meteo](https://open-meteo.com/en/docs)
