"""Raspberry Pi Pico pinout helpers.

The Pico part names its connectors "pin 1".."pin 40" — physical positions, with
no idea which is GP15 or ground. This maps the datasheet pinout onto them so a
diagram can say `pico.gp(15)` and `pico.gnd(18)` instead of `connector19`.

Physical pins 1-20 run down one long side, 21-40 back up the other. Pin 1 and
pin 40 are the USB end.
"""

from __future__ import annotations

#: physical pin number -> label, from the Pico datasheet
PINOUT: dict[int, str] = {
    1: 'GP0', 2: 'GP1', 3: 'GND', 4: 'GP2', 5: 'GP3',
    6: 'GP4', 7: 'GP5', 8: 'GND', 9: 'GP6', 10: 'GP7',
    11: 'GP8', 12: 'GP9', 13: 'GND', 14: 'GP10', 15: 'GP11',
    16: 'GP12', 17: 'GP13', 18: 'GND', 19: 'GP14', 20: 'GP15',
    21: 'GP16', 22: 'GP17', 23: 'GND', 24: 'GP18', 25: 'GP19',
    26: 'GP20', 27: 'GP21', 28: 'GND', 29: 'GP22', 30: 'RUN',
    31: 'GP26', 32: 'GP27', 33: 'GND', 34: 'GP28', 35: 'ADC_VREF',
    36: '3V3_OUT', 37: '3V3_EN', 38: 'GND', 39: 'VSYS', 40: 'VBUS',
}

#: the USB connector sits at this end of the board
USB_END_PINS = (1, 40)


def pin(n: int) -> str:
    """Connector id for physical pin `n` (1-40)."""
    if not 1 <= n <= 40:
        raise ValueError(f'Pico physical pins are 1-40, got {n}')
    return f'connector{n - 1}'


def label(n: int) -> str:
    return PINOUT[n]


def find(name: str) -> int:
    """Physical pin number for a label such as 'GP15'. Raises if ambiguous."""
    hits = [p for p, l in PINOUT.items() if l == name.upper()]
    if not hits:
        raise KeyError(f'no Pico pin labelled {name!r}')
    if len(hits) > 1:
        raise KeyError(f'{name!r} appears on pins {hits}; pick one with pin()')
    return hits[0]


def gp(n: int) -> str:
    """Connector id for GPIO `n`, e.g. gp(15) -> pin 20."""
    return pin(find(f'GP{n}'))


def gnd(physical: int) -> str:
    """Connector id for a specific ground pin, checked against the pinout."""
    if PINOUT.get(physical) != 'GND':
        raise ValueError(
            f'pin {physical} is {PINOUT.get(physical)}, not GND '
            f'(ground pins: {gnd_pins()})')
    return pin(physical)


def gnd_pins() -> list[int]:
    return [p for p, l in PINOUT.items() if l == 'GND']


def row_of(physical: int, usb_row: int, step: int = 1) -> int:
    """Board row a pin lands on, given the row the USB end is seated at.

    Pins 1 and 40 share the USB end row; the numbering then walks away from it
    down both sides. `step` is +1 when rows increase away from the USB end (the
    Pico at the left of the board, USB overhanging the left edge) and -1 when
    they decrease (Pico at the right).
    """
    away = (physical - 1) if physical <= 20 else (40 - physical)
    return usb_row + step * away
