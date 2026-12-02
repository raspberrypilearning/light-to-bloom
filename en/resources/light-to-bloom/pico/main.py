"""Run on the Pico with picozero installed; save on the Pico as main.py.

The motor points an LDR towards the wind direction received over USB.
An external light source illuminates the LDR; there is no LED to control.
"""

import json
import select
import sys
from time import sleep, ticks_diff, ticks_ms
from picozero import AnalogInputDevice, Stepper

# 5 V 28BYJ-48 with a ULN2003 driver (confirmed from the motor label).
STEPS_PER_TURN = 4096  # Approximate half-steps per output-shaft revolution.
MOTOR_DIRECTION = 1  # Change to -1 if clockwise movement is reversed.
DARK = 0.1  # Replace with your covered LDR reading.
BRIGHT = 0.9  # Replace with your brightly lit LDR reading.

ldr = AnalogInputDevice(26)
# IN1, IN2, IN3, IN4: use the same half-step sequence and speed as the working test.
motor = Stepper((5, 4, 3, 2), step_sequence="half",
                steps_per_rotation=STEPS_PER_TURN, step_delay=0.005)

if BRIGHT <= DARK:
    raise ValueError("BRIGHT must be greater than DARK")

# Before starting, point the LDR mount north. This becomes position zero.
position = 0
target = 0
light = ldr.value
last_reading = ticks_ms()
message = ""
usb = select.poll()
usb.register(sys.stdin, select.POLLIN)

try:
    while True:
        # Read one character at a time, so waiting for USB cannot stop the motor.
        if usb.poll(0):
            character = sys.stdin.read(1)
            if character == "\n":
                try:
                    angle = float(json.loads(message)["wind_direction"])
                    if 0 <= angle <= 360:
                        target = round((angle % 360) / 360 * STEPS_PER_TURN)
                except (ValueError, KeyError, TypeError):
                    pass  # Ignore messages that are not wind directions.
                message = ""
            elif len(message) < 100:
                message += character
            else:
                message = ""

        # Stay within one turn. Returning from 359 to 0 unwinds the LDR wires.
        if position < target:
            motor.step(1, MOTOR_DIRECTION)
            position += 1
        elif position > target:
            motor.step(1, -MOTOR_DIRECTION)
            position -= 1
        else:
            sleep(0.002)

        # Send a reading ten times a second, even while the motor is moving.
        if ticks_diff(ticks_ms(), last_reading) >= 100:
            raw = ldr.value
            light = light * 0.8 + raw * 0.2  # Smooth small changes.
            brightness = (light - DARK) / (BRIGHT - DARK)
            brightness = max(0, min(1, brightness))
            print(json.dumps({"light": round(brightness, 3),
                              "raw": round(raw, 3)}))
            last_reading = ticks_ms()
finally:
    motor.off()
