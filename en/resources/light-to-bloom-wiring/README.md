# Light to bloom wiring

**Hardware update:** the project now uses an LDR mounted on the stepper and an
external light source. These diagrams show the earlier arrangement. Omit the
LED, its 330 Ω resistor and its wires; extend the LDR's two connections to the
motor-mounted sensor. Retain the 10 kΩ divider resistor and all motor wiring.

[Open the editable Fritzing sketch](light-to-bloom.fzz) ·
[PNG](light-to-bloom.png) · [SVG](light-to-bloom.svg)

![Light to bloom wiring](light-to-bloom.png)

This version uses Pico VBUS to power the motor during USB testing.
For the finished installation, use the [external 5 V version](light-to-bloom-external.fzz)
([PNG](light-to-bloom-external.png) · [SVG](light-to-bloom-external.svg)).

## Wiring key

- **Pico:** USB supplies power and connects to the host computer. USB is at the
  left edge of the breadboard; the host and USB cable are not drawn.
- **LDR:** 3V3 → LDR → GP26 junction → **10 kΩ** resistor → ground.
- **Motor:** the supplied motor is a **28BYJ-48, 5 V DC**, confirmed from Marc's
  photograph. Push its existing five-wire plug into the driver's white socket.
- **Driver:** GP5 → IN1 (blue), GP4 → IN2 (orange), GP3 → IN3 (yellow),
  GP2 → IN4 (green). IN5–IN7 are unused. Leave the on/off jumper fitted.
- **Motor power during testing:** Pico **VBUS (physical pin 40)** connects to the
  driver's **+** terminal through the long red wire around the left of the Pico.
  Driver **−** connects to the ground rail, which connects to Pico GND at pin 13.
  VBUS takes its 5 V from USB; the USB port and cable must supply the Pico and
  motor together. Do not use the Pico's 3V3 pin for motor power.
- **Light:** an ordinary LED with a **330 Ω** series resistor, powered from Pico
  3V3. The anode connects to the resistor and the cathode to ground. Mount the
  LED on the motor's moving arm and aim it towards the LDR. The arm is not drawn;
  the LED is separated in the diagram to make its wiring clear. Leave slack for
  one full turn. A larger lamp needs a different power circuit.

The motor inputs have been reordered from the initial software draft to avoid
crowded wire routing. The accompanying Pico program and setup guide now match.
The ground rail is the bottom rail nearest the breadboard's blue line. Its other
bottom rail and both top rails are unused.

The sketch is a breadboard wiring diagram, not a PCB design or simulation.
Check the north alignment and light calibration using the software setup guide.

## Switch to external motor power

Disconnect USB and all power before changing the wiring. **Remove the red wire
from VBUS to driver +**, then connect an external regulated **5 V DC** supply:
positive to driver **+**, negative to driver **−** and the common ground rail.
Keep the Pico-to-ground connection. Reconnect USB for the host connection.
Do not connect external +5 V to VBUS while USB is connected.

The external version shows a blue two-way terminal for the supply connection.
All GPIO, LDR and LED wiring stays the same; no software changes are needed.

## Rebuild

This folder includes the bbwire tools and the parts used by this diagram.
Python 3.10+, Fritzing and `rsvg-convert` (librsvg) are required for export.
The sketch itself opens in Fritzing with its custom parts bundled.

```text
python3 build_diagram.py --check
python3 build_diagram.py
python3 build_diagram.py --external --check
python3 build_diagram.py --external
```

Set `BBWIRE_PROJECT_ONLY=1` to verify that the script uses only the bundled
parts. The checks cover component connections, five motor-plug contacts,
isolation of the 5 V, 3.3 V, ground and ADC nets, and wire crossings.
The final PNG must also be inspected visually. Module header contacts are
allowed to sit over their own board artwork; no crossings between jumpers
are waived. The manufacturer's motor-cable artwork includes its own lead
crossover, which is not an extra jumper added by this diagram.

Keep `.bbwire-stamps/`: it protects manual Fritzing edits from being overwritten.
After editing the sketch in Fritzing, reconcile those edits into the Python
source before adopting a new generated version. Do not use `--force` to discard
manual edits. See the original Build Lab wiring workflow for the learn/adopt
process.

## Sources and credits

- Adapted from Marc's Build Lab `skills-bricks/breadboard/diagrams/pico_ldr.py`.
  The house rules are recorded in the accompanying `WIRING-STYLE.md` snapshot.
  Its references describe the original Build Lab project, not paths in this folder.
- `bbwire/` was copied from the same project, preserving its hand-edit protection.
- [ROBOteach / mgesteiro Fritzing parts](https://github.com/mgesteiro/fritzing-parts):
  28BYJ-48 motor and matching ULN2003 driver module, downloaded 30 November 2026.
  Media/data are CC BY-SA 4.0; source code is GPL v3. Licence texts are in `parts/`.
- The Pico, breadboard, LDR, resistors, LED and supply terminal use the existing
  Build Lab or installed Fritzing parts. The LED artwork was mirrored with
  `write_fixed_part`, placing its cathode on the right.
- This image was created with Fritzing. See `parts/FRITZING-LICENSE.txt`.
