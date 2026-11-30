"""bbwire — generate accurate, good-looking Fritzing breadboard diagrams.

    from bbwire import Sketch, render, HALF_BREADBOARD, LED_5MM, RESISTOR

    s = Sketch()
    bb = s.add_breadboard()
    s.wire(bb.hole('16J'), bb.hole('21J'), colour='blue', bow=0.25)
    s.save('diagrams/demo.fzz')
    render('diagrams/demo.fzz')

Everything is placed by hole name. One hole pitch is 9 px at Fritzing's
internal 90 DPI; the centre channel is 27 px.
"""

import os

from .parts import (Part, PartLibrary, Connector, hole_connector,
                    needs_layer_fix, write_fixed_part, PROJECT_PARTS)
from .sketch import (Sketch, Instance, Breadboard, Ref, Wire, COLOURS,
                     DEFAULT_MILS, HALF_BREADBOARD, FULL_BREADBOARD,
                     LED_5MM, RESISTOR, HandEditedError, adopt)
from .render import render, strip_watermark, svg_size, RenderError
from . import geom
from . import pico
from . import rpi


def emit(sketch, path: str, png_width: int = 1600, force: bool = False) -> dict:
    """Save a sketch and render it, reporting a hand edit as advice not a crash.

    Every diagram script ends the same way, and a refused overwrite is an
    expected outcome rather than a bug, so it should read as guidance instead of
    a traceback. Pass `--force` on the command line to overwrite regardless.
    """
    import sys

    try:
        fzz = sketch.save(path, force=force or '--force' in sys.argv)
    except HandEditedError as exc:
        print(f'\n{exc}\n', file=sys.stderr)
        raise SystemExit(1) from None
    print('wrote', fzz)
    out = render(fzz, out_dir=os.path.dirname(fzz), png_width=png_width)
    for k, v in out.items():
        print(f'  {k}: {v}')
    return out

__all__ = [
    'Sketch', 'Instance', 'Breadboard', 'Ref', 'Wire',
    'Part', 'PartLibrary', 'Connector',
    'render', 'strip_watermark', 'svg_size', 'RenderError',
    'hole_connector', 'needs_layer_fix', 'write_fixed_part', 'PROJECT_PARTS',
    'COLOURS', 'DEFAULT_MILS', 'HandEditedError', 'adopt', 'emit',
    'HALF_BREADBOARD', 'FULL_BREADBOARD', 'LED_5MM', 'RESISTOR',
    'geom', 'pico', 'rpi',
]
