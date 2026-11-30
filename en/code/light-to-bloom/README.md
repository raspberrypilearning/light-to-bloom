# Light to bloom

The host computer gets the local wind direction and sends it to the Pico over USB.
The Pico turns an LDR towards that direction and sends its light readings back.
The LDR is mounted on the stepper and receives light from an external source.
There is no LED connected to the Pico.
The web page uses the light level to choose one of five flower images.

## Files

- `pico/main.py`: copy to the Pico.
- `host/app.py`: run on Windows, macOS, or Raspberry Pi OS.
- `host/web/index.html`: the web page, including its JavaScript.
- `host/web/static/flowers/`: five supplied flower images, from closed to open.
- `host/requirements.txt`: the two extra host libraries, requests and pyserial.

## 1. Connect the components

The supplied motor is a **5 V DC 28BYJ-48 with a ULN2003 driver**. These settings
use approximately 4096 half-steps per turn, with the same 5 ms delay as the
successful hardware test. For a different motor, check its voltage and
adjust `STEPS_PER_TURN` in the Pico program.

Use the [Fritzing diagram](../../resources/light-to-bloom-wiring/light-to-bloom.fzz)
or its [PNG image](../../resources/light-to-bloom-wiring/light-to-bloom.png).
The [wiring key](../../resources/light-to-bloom-wiring/README.md) explains the
USB-powered testing and switching to external 5 V.
These earlier diagrams show an LED: omit that LED, its 330 Ω resistor and its
wires. Mount the LDR on the motor instead of leaving it on the breadboard;
extend its two connections with flexible wires. Keep the 10 kΩ divider resistor.

Disconnect power while wiring.

| Component connection | Pico connection |
| --- | --- |
| Driver IN1 | GP5 (physical pin 7) |
| Driver IN2 | GP4 (physical pin 6) |
| Driver IN3 | GP3 (physical pin 5) |
| Driver IN4 | GP2 (physical pin 4) |
| Driver supply + (USB testing) | VBUS (physical pin 40) |
| Driver supply negative / GND | Ground rail → GND (physical pin 13) |
| LDR and resistor junction | GP26 / ADC0 (physical pin 31) |

Plug the motor into the driver's white socket. For USB testing, connect Pico
**VBUS (pin 40)** to driver **+**, and driver **−** to the common ground rail.
Leave the driver's on/off jumper fitted. The USB port and cable must supply both
the Pico and motor. Do not power the motor from a GPIO or 3V3 pin.

For the finished installation, use the
[external-power diagram](../../resources/light-to-bloom-wiring/light-to-bloom-external.fzz).
Disconnect all power, **remove the VBUS-to-driver wire**, then connect an external
regulated **5 V DC** supply to the driver's + and − terminals. Keep supply
negative connected to Pico GND through the ground rail. Keep external positive
separate from the Pico; reconnect USB for host communication and Pico power.
The photographed motor needs **5 V**, not 12 V. No software changes are needed.

Connect the LDR as a voltage divider:

```text
Pico 3V3 OUT (pin 36) ── LDR ──┬── GP26 (pin 31)
                               │
                         10 kΩ resistor
                               │
                         Ground rail → GND (pin 13)
```

More light now gives a higher reading. Keep this circuit at 3.3 V, never at the
motor supply voltage. The 10 kΩ resistor is a starting value for a typical LDR.

Mount the LDR on a lightweight arm on the motor shaft. Aim an external light
source towards it so that rotating the sensor changes the light it receives.
A short opaque tube around the LDR can make it more sensitive to direction.
Leave enough slack in its two wires for a full turn, starting with them unwound.

## 2. Set up the Pico

1. Install MicroPython for your Pico using [Thonny](https://thonny.org/).
2. In Thonny, select the **MicroPython (Raspberry Pi Pico)** interpreter.
3. Use **Tools → Manage packages** to install **picozero 0.6.1 or later** on the
   Pico. Older versions may not include `Stepper`. See the
   [picozero installation guide](https://picozero.readthedocs.io/en/latest/gettingstarted.html).
4. Open `pico/main.py` and save it **on the Pico** as `main.py`.
5. Close Thonny before running the host program; both programs cannot own the
   same USB serial port.

The program treats the starting motor position as north (0°). Before each Pico
restart, with motor power off, align the LDR's mount with your north mark
without forcing the motor's gearbox. If necessary, loosen and reposition the
mount. Then power the motor and restart the Pico. There is no automatic homing
sensor in this version.

Check that increasing angles turn clockwise when viewed from above. If they do
not, change `MOTOR_DIRECTION` to `-1` in the Pico program.

The motor moves within one turn. Going from 359° to 0° takes the long way back
to unwind the cable. It does not repeatedly cross north and wind up the wires.
The position is estimated by counting steps; slipping or missed steps requires
realignment. The example step count may need adjustment for your motor's gearing.

## 3. Install the host libraries

Install Python **3.10 or later** on the host computer. Open a terminal in the
`host` folder. On Windows, the commands below work in PowerShell or Command Prompt.

**Windows**

```text
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m serial.tools.list_ports
```

**macOS or Raspberry Pi OS**

```text
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m serial.tools.list_ports
```

If Raspberry Pi OS says that creating a virtual environment is unavailable, run
`sudo apt install python3-venv` and retry.

Unplug and reconnect the Pico to identify which port belongs to it. Use a USB
cable that carries data. Edit the three settings near the top of `host/app.py`:

```python
PORT = "COM3"
LATITUDE = 51.5074
LONGITUDE = -0.1278
```

Use your location's latitude and longitude. Typical port names are:

| Host | Example PORT value |
| --- | --- |
| Windows | `"COM3"` |
| macOS | `"/dev/cu.usbmodem1101"` |
| Raspberry Pi OS | `"/dev/ttyACM0"` |

Use the actual port reported on your computer, not necessarily these examples.
On macOS, use the `/dev/cu.usbmodem…` name for your Pico if available.

## 4. Run the project

Keep Thonny closed and the Pico connected. In the `host` folder, run:

**Windows**

```text
.venv\Scripts\python app.py
```

**macOS or Raspberry Pi OS**

```text
.venv/bin/python app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser on that computer.
Keep the terminal open. Cover the LDR, then shine the light on it: the flower
should close and open. The page also shows the sensor reading and wind direction.

Press **Ctrl+C** in the host terminal to stop the web server. The Pico continues
running and holds its last motor position until its power is removed or its
program is stopped. Disconnect motor power when you finish.

## 5. Calibrate the light levels

1. Cover the LDR and note the page's **Sensor reading**.
2. Illuminate the LDR with the external light source and note the new reading.
3. Enter those readings as `DARK` and `BRIGHT` near the top of `pico/main.py`.
   For example, `DARK = 0.15` and `BRIGHT = 0.72`.
4. Stop the host before reopening Thonny. Save the changed file to the Pico,
   realign the mount before restarting the Pico, close Thonny, and restart the host.

`BRIGHT` must be larger than `DARK`. If more light gives a lower reading, check
the voltage-divider wiring. Calibrate in the room where the project will run.

## How the code works

The host uses `requests` to get weather, `serial` (pyserial) to talk over USB,
and Python's built-in `http.server` to serve the page. There is no Flask.

Read `host/app.py` in three parts:

1. **`get_weather()`** asks Open-Meteo for the wind direction and puts it in
   the `readings` dictionary. It waits five minutes before asking again.
2. **`talk_to_pico()`** sends the direction over USB and puts incoming light
   readings in the same dictionary.
3. **`WebPage`** serves the page and pictures from the `web` folder. When the
   browser asks for `/data`, it sends a copy of the dictionary as JSON.

The two loops run in background threads so waiting for the weather does not
stop the USB readings or web page. A thread just lets a function run alongside
the rest of the program. The page's JavaScript chooses the flower picture.

For a workshop, build it in this order: print a wind direction, print a Pico
reading, send a direction to the Pico, then add the web page. Teach the small
`WebPage` class last: most of its lines tell the browser what kind of reply it
is receiving. The built-in server already knows how to send HTML and images.

- The Pico reads USB without waiting for a whole message, moves one motor step,
  and checks whether it is time to send another sensor reading.
- Every 0.1 seconds it sends the raw reading and a smoothed, calibrated light
  level between 0 and 1.
- The host has two small background jobs: one checks the weather, the other
  handles USB. A slow weather request cannot stop the light readings.
- The host checks Open-Meteo every five minutes and sends the latest direction
  to the Pico once a second. Repeated directions do not add extra rotations.
- The web page checks `/data` every 0.2 seconds. A small margin between image
  changes helps prevent flickering.

Each USB message is JSON followed by a newline:

```text
Host → Pico: {"wind_direction": 225}
Pico → Host: {"light": 0.73, "raw": 0.684}
```

Wind direction means where the wind comes **from**: 0° north, 90° east, 180° south,
270° west. Open-Meteo provides modelled current conditions, not a local physical
wind-sensor reading. If the weather request fails, the motor retains the last
direction and the host retries after a minute. Until the first successful
request, the motor stays at its starting position.

The supplied SVG drawings are numbered `0.svg` (closed) to `4.svg` (open).
Replace them with your own five drawings using those names. To use PNGs or JPGs,
change the `.svg` filenames in `index.html` too. Keep the plant in the same
position and use the same image dimensions for each frame.

## If something does not work

- **Cannot open the port:** check `PORT`, close Thonny and other serial monitors,
  and check the USB cable. On Raspberry Pi OS, if the error is “permission denied”,
  add your account to the serial-access group with `sudo usermod -a -G dialout "$USER"`,
  then log out and back in.
- **No light readings:** check that the Pico has `main.py` and picozero installed.
  Stop the host, then use Thonny to see any Pico error messages.
- **USB disconnected:** reconnect the Pico and restart the host. If the Pico
  restarted too, realign its north position before running again.
- **Motor vibrates but does not turn:** check IN1–IN4 order, the common ground,
  motor power, and the assumed motor model. Also check jumper and breadboard
  contacts; a faulty breadboard hole caused a missing channel during testing.
- **Flower stays open or closed:** check the raw reading changes, then calibrate
  `DARK` and `BRIGHT`. Keep the LDR out of direct ambient light if it overwhelms
  the external light source.
- **Address already in use:** stop an earlier copy of the host, or change `port=8000`
  at the bottom of `app.py` and open the corresponding address.

## References

- [picozero API and stepper support](https://picozero.readthedocs.io/en/latest/api.html#stepper)
- [MicroPython USB input polling](https://docs.micropython.org/en/latest/library/select.html)
- [Open-Meteo forecast API](https://open-meteo.com/en/docs)
- [pySerial port discovery](https://pyserial.readthedocs.io/en/latest/tools.html#serial-tools-list-ports)
- [Python's built-in HTTP server](https://docs.python.org/3/library/http.server.html)
- [Requests quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/)
