"""Raspberry Pi 40-pin header helpers.

The Fritzing Pi parts label every header connector by function ('GPIO17', 'GND',
'3V3'), so pins can be addressed by name via `Part.by_name`. What the part does
*not* give you is the physical pin numbering or the row layout, which is what
matters when routing:

  * connectorN is physical pin N+1, for pins 1-40.
  * Odd pins (1, 3, 5 ...) sit on the **inner** row, further from the board edge.
  * Even pins (2, 4, 6 ...) sit on the **outer** row, nearest the edge.
  * Pitch is 9 px, the same 0.1in as a breadboard.

So a wire coming down from above reaches an even pin first; reaching an odd pin
means passing the outer row. That is exactly what happens with real jumpers, but
it constrains which pins are comfortable to route to.
"""

from __future__ import annotations

HEADER_PINS = 40


def pin(n: int) -> str:
    """Connector id for physical header pin `n` (1-40)."""
    if not 1 <= n <= HEADER_PINS:
        raise ValueError(f'Pi header pins are 1-{HEADER_PINS}, got {n}')
    return f'connector{n - 1}'


def pin_number(connector_id: str) -> int:
    """Physical pin number for a connector id."""
    return int(connector_id.replace('connector', '')) + 1


def is_outer(n: int) -> bool:
    """True if physical pin `n` is on the row nearest the board edge."""
    return n % 2 == 0


def row_of(n: int) -> str:
    return 'outer' if is_outer(n) else 'inner'


#: physical pin -> BCM GPIO number, for the pins that carry one
GPIO_PINS: dict[int, int] = {
    3: 2, 5: 3, 7: 4, 8: 14, 10: 15, 11: 17, 12: 18, 13: 27, 15: 22, 16: 23,
    18: 24, 19: 10, 21: 9, 22: 25, 23: 11, 24: 8, 26: 7, 29: 5, 31: 6, 32: 12,
    33: 13, 35: 19, 36: 16, 37: 26, 38: 20, 40: 21,
}

#: pins that are ground
GND_PINS = (6, 9, 14, 20, 25, 30, 34, 39)
#: 3.3V and 5V supply pins
PIN_3V3 = (1, 17)
PIN_5V = (2, 4)


def gpio_pin(bcm: int) -> int:
    """Physical pin number carrying BCM GPIO `bcm`."""
    for p, g in GPIO_PINS.items():
        if g == bcm:
            return p
    raise KeyError(f'no header pin carries GPIO{bcm}')


def gpio(bcm: int) -> str:
    """Connector id for BCM GPIO `bcm`, e.g. gpio(17) -> pin 11."""
    return pin(gpio_pin(bcm))


def gnd(physical: int) -> str:
    """Connector id for a specific ground pin, checked against the pinout."""
    if physical not in GND_PINS:
        raise ValueError(f'pin {physical} is not a ground pin; '
                         f'ground is on {GND_PINS}')
    return pin(physical)


def v3v3(physical: int = 1) -> str:
    if physical not in PIN_3V3:
        raise ValueError(f'pin {physical} is not 3V3; 3V3 is on {PIN_3V3}')
    return pin(physical)


def v5(physical: int = 2) -> str:
    if physical not in PIN_5V:
        raise ValueError(f'pin {physical} is not 5V; 5V is on {PIN_5V}')
    return pin(physical)


def describe(connector_id: str) -> str:
    """'pin 11 (GPIO17, inner row)' — handy in comments and error messages."""
    n = pin_number(connector_id)
    if n in GPIO_PINS:
        what = f'GPIO{GPIO_PINS[n]}'
    elif n in GND_PINS:
        what = 'GND'
    elif n in PIN_3V3:
        what = '3V3'
    elif n in PIN_5V:
        what = '5V'
    else:
        what = 'other'
    return f'pin {n} ({what}, {row_of(n)} row)'
