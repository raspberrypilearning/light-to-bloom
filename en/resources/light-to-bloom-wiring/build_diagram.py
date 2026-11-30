"""Build the Light to bloom wiring using the Build Lab bbwire tools.

Adapted from skills-bricks/breadboard/diagrams/pico_ldr.py.
Run with --check to verify without rendering; otherwise writes .fzz/.svg/.png.
The source and .bbwire-stamps preserve subsequent manual Fritzing edits.
"""
from pathlib import Path
from copy import deepcopy
import subprocess
import sys
import xml.etree.ElementTree as ET

from bbwire import Sketch, PartLibrary, HALF_BREADBOARD, RESISTOR, pico, emit

HERE = Path(__file__).resolve().parent
DRIVER = '28byj-48-driver_roboteach_es_1'
MOTOR = '28BYJ-48_roboteach_es_1'


def floating(s, module, at, title, properties=None):
    """Give off-board flexible legs explicit endpoints for Fritzing and bbwire."""
    inst = s.add(module, at, title=title, properties=properties)
    inst.part = deepcopy(inst.part)
    for cid in inst.part.bendable:
        c = inst.part.connectors[cid]
        if module == RESISTOR:
            inst.legs[cid] = (-12, 0) if cid == 'connector0' else (12, 0)
        else:
            inst.legs[cid] = c.leg_default
        c.terminal_centre = (c.leg_anchor[0] + inst.legs[cid][0],
                             c.leg_anchor[1] + inst.legs[cid][1])
    return inst


def build(driver_at=(90, 265), signal_bow=24, check=True, external=False):
    s = Sketch(library=PartLibrary())
    bb = s.add_breadboard(HALF_BREADBOARD, at=(0, 0))
    board = s.seat('PicoX-bbfix', {pico.pin(1): '1C', pico.pin(40): '1H'},
                   bb, title='Pico')
    r1 = s.seat(RESISTOR, {'connector0': '23H', 'connector1': '27H'}, bb,
                title='R1 - 10k LDR divider', properties={'resistance': '10k'})
    ldr = s.seat('2010BBCD20113PhotocellModuleID',
                {'connector0': '27J', 'connector1': '30J'}, bb, title='LDR')

    # Original nested 3V3 and analogue-signal arcs.
    s.wire(bb.hole('5I'), bb.hole('30H'), colour='red', bow_px=-36)
    s.wire(bb.hole('10I'), bb.hole('27I'), colour='blue', bow_px=-18)

    def rail(hole, letter='X'):
        x = bb.hole_scene(hole)[0]
        names = [c for c in bb.part.connectors if c.endswith(letter)]
        return bb.hole(min(names, key=lambda h: abs(bb.hole_scene(h)[0] - x)))

    s.wire(bb.hole('23G'), rail('23G'), colour='black', bow=.12)
    s.wire(bb.hole('13A'), rail('13A'), colour='black', bow=-.12)

    driver = s.add(DRIVER, at=driver_at, title='ULN2003 driver')
    # The stock motor artwork includes its five-wire cable and keyed plug.
    # Align that plug with the driver's socket, then record all five contacts.
    dp = driver.ref('connector8').scene
    mp = s.lib.get(MOTOR).centre('connector0')
    motor = s.add(MOTOR, at=(dp[0]-mp[0], dp[1]-mp[1]), title='28BYJ-48 5V motor')
    for i in range(5):
        a, b = driver.ref(f'connector{i+8}'), motor.ref(f'connector{i}')
        assert abs(a.scene[0]-b.scene[0]) < .5 and abs(a.scene[1]-b.scene[1]) < .5
        s.connect(a, b)

    # Route first: GP5, GP4, GP3, GP2 -> IN1, IN2, IN3, IN4.
    for i, colour in enumerate(['blue', 'orange', 'yellow', 'green']):
        gp = (5, 4, 3, 2)[i]
        row = pico.find(f'GP{gp}')
        s.wire(bb.hole(f'{row}A'), driver.ref(f'connector{i}'),
               colour=colour, bow_px=signal_bow)
        s.assert_connected(board.ref(pico.gp(gp)), driver.ref(f'connector{i}'),
                           f'GP{gp} -> IN{i+1}')

    ignored_bodies = [driver, motor]
    if external:
        supply = s.add('screw_terminal_2_200mil', at=(-15, 240), title='External regulated 5V input')
        s.wire(rail('1A'), supply.ref('connector0'), colour='black', bow=.12)
        s.wire(supply.ref('connector0'), driver.ref('connector4'), colour='black', bow=.10)
        s.wire(supply.ref('connector1'), driver.ref('connector5'), colour='red', bow=.10)
        s.assert_connected(supply.ref('connector1'), driver.ref('connector5'), 'external 5V -> driver +')
        s.assert_connected(supply.ref('connector0'), board.ref(pico.pin(13)), 'external negative -> ground')
        assert ('Pico', pico.pin(40)) not in s.net_of(driver.ref('connector5'))
        ignored_bodies.append(supply)
    else:
        # USB testing: VBUS (physical pin 40) is row 1 on the Pico's upper side.
        # Sweep outside the USB end, leaving the Pico body and input wires clear.
        power = s.wire(bb.hole('1I'), driver.ref('connector5'), colour='red')
        # Approach + from below so the thick red wire clears the adjacent − pin.
        # Control points are offsets from the wire's origin, as used by bbwire.
        power.bezier = lambda: ((-180, 100), (power.x2, power.y2 + 90))
        s.wire(rail('1A'), driver.ref('connector4'), colour='black', bow=.20)
        s.assert_connected(board.ref(pico.pin(40)), driver.ref('connector5'), 'VBUS -> driver +')

    # The always-on light is off-board, mounted on the moving motor arm.
    r2 = floating(s, RESISTOR, (335, 70), 'R2 - 330 ohm LED resistor', {'resistance': '330'})
    led = floating(s, 'Bloom-LED-mirrored', (405, 20), 'LED - mount on motor arm')
    s.wire(bb.hole('5J'), r2.ref('connector0'), colour='red', bow_px=-100)
    s.wire(r2.ref('connector1'), led.ref('connector1'), colour='red', bow=.20)
    s.wire(led.ref('connector0'), rail('28A'), colour='black', bow=-.25)

    for a,b,description in [
        (board.ref(pico.pin(36)), ldr.ref('connector1'), '3V3 -> LDR'),
        (ldr.ref('connector0'), r1.ref('connector1'), 'LDR -> divider junction'),
        (board.ref(pico.gp(26)), ldr.ref('connector0'), 'GP26 -> divider junction'),
        (r1.ref('connector0'), board.ref(pico.pin(13)), '10k -> ground'),
        (driver.ref('connector4'), board.ref(pico.pin(13)), 'driver -> common ground'),
        (board.ref(pico.pin(36)), r2.ref('connector0'), '3V3 -> LED resistor'),
        (r2.ref('connector1'), led.ref('connector1'), 'LED resistor -> anode'),
        (led.ref('connector0'), board.ref(pico.pin(13)), 'LED cathode -> ground'),
    ]:
        s.assert_connected(a,b,description)
    for i in range(5):
        s.assert_connected(driver.ref(f'connector{i+8}'),motor.ref(f'connector{i}'))
    # Supplies and the analogue input must never be shorted together.
    isolated = [board.ref(pico.pin(36)), board.ref(pico.gp(26)),
                board.ref(pico.pin(13)), driver.ref('connector5')]
    for i,a in enumerate(isolated):
        for b in isolated[i+1:]:
            assert (b.inst.title,b.connector) not in s.net_of(a), 'Shorted supply or ADC'

    # Wires terminate on the driver's header and supply terminals, on their bodies.
    # The motor's transparent bounding box also encloses its attached cable.
    if check:
        s.assert_no_crossings(ignore_bodies=ignored_bodies)
    return s


if __name__ == '__main__':
    external = '--external' in sys.argv
    sketch = build(external=external)
    print('Verified: divider, motor inputs, motor plug, LED, isolated supplies and no crossings.')
    if '--check' not in sys.argv:
        name = 'light-to-bloom-external' if external else 'light-to-bloom'
        files = emit(sketch, str(HERE / f'{name}.fzz'), png_width=2400)
        # Give the exported artwork a small white margin, including the LED's rim.
        # This changes only the export canvas, never the circuit or wire geometry.
        from bbwire.render import RSVG_CONVERT
        svg = ET.parse(files['svg'])
        root = svg.getroot()
        x, y, width, height = map(float, root.get('viewBox').split())
        root.set('viewBox', f'{x-width*.025} {y-height*.025} {width*1.05} {height*1.05}')
        svg.write(files['svg'], encoding='unicode', xml_declaration=True)
        subprocess.run([RSVG_CONVERT, '-w', '2400', '-b', 'white',
                        files['svg'], '-o', files['png']], check=True)
