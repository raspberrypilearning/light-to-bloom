"""Minimal SVG geometry for Fritzing part files.

Locates an element by id and returns its centre in *pixels*, with all ancestor
transforms applied. Only the SVG subset that Fritzing parts actually use is
supported: rect / circle / ellipse / line / path / g, and the translate, scale,
matrix and rotate transforms.

Fritzing works internally at 90 DPI, so 0.1in of breadboard pitch is 9 px.
A part's SVG may declare its size in mm/in/px while its viewBox uses arbitrary
user units, so every part carries a scale factor (see `svg_scale`).
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET

DPI = 90.0  # Fritzing's internal resolution

_NUM = r'-?\d*\.?\d+(?:[eE]-?\d+)?'


def tag_of(el) -> str:
    """Local tag name, stripping any XML namespace."""
    return el.tag.split('}')[-1]


# --------------------------------------------------------------------------- #
# units
# --------------------------------------------------------------------------- #

_UNIT_TO_PX = {
    '': 1.0,          # unitless == px at 90 DPI (Fritzing convention)
    'px': 1.0,
    'in': DPI,
    'mm': DPI / 25.4,
    'cm': DPI / 2.54,
    'pt': DPI / 72.0,
    'pc': DPI / 6.0,
}


def length_to_px(value: str) -> float:
    """Convert an SVG length such as '21mm' or '292.41' into pixels."""
    m = re.match(r'\s*(' + _NUM + r')\s*([a-z%]*)\s*$', value or '', re.I)
    if not m:
        raise ValueError(f'cannot parse SVG length {value!r}')
    n, unit = float(m.group(1)), m.group(2).lower()
    if unit not in _UNIT_TO_PX:
        raise ValueError(f'unsupported SVG unit {unit!r} in {value!r}')
    return n * _UNIT_TO_PX[unit]


def svg_scale(root) -> tuple[float, float, float, float]:
    """Return (scale_x, scale_y, width_px, height_px) for an SVG root element.

    The scale converts viewBox user units into pixels.
    """
    vb = root.get('viewBox')
    w_attr, h_attr = root.get('width'), root.get('height')
    if vb:
        parts = [float(x) for x in re.findall(_NUM, vb)]
        _, _, vw, vh = parts[:4]
    else:
        vw = vh = None
    w_px = length_to_px(w_attr) if w_attr else (vw or 0.0)
    h_px = length_to_px(h_attr) if h_attr else (vh or 0.0)
    sx = (w_px / vw) if vw else 1.0
    sy = (h_px / vh) if vh else 1.0
    return sx, sy, w_px, h_px


# --------------------------------------------------------------------------- #
# affine transforms, stored as (a, b, c, d, e, f)
# --------------------------------------------------------------------------- #

IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def mul(m, n):
    """Compose two affine matrices (apply n, then m)."""
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + c * B, b * A + d * B,
            a * C + c * D, b * C + d * D,
            a * E + c * F + e, b * E + d * F + f)


def apply(m, pt):
    a, b, c, d, e, f = m
    x, y = pt
    return (a * x + c * y + e, b * x + d * y + f)


def parse_transform(s: str):
    """Parse an SVG transform attribute into a single affine matrix."""
    m = IDENTITY
    if not s:
        return m
    for name, args in re.findall(r'([a-zA-Z]+)\s*\(([^)]*)\)', s):
        v = [float(x) for x in re.findall(_NUM, args)]
        name = name.lower()
        if name == 'translate' and v:
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == 'scale' and v:
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == 'matrix' and len(v) >= 6:
            t = tuple(v[:6])
        elif name == 'rotate' and v:
            a = math.radians(v[0])
            ca, sa = math.cos(a), math.sin(a)
            t = (ca, sa, -sa, ca, 0, 0)
            if len(v) >= 3:
                cx, cy = v[1], v[2]
                t = mul((1, 0, 0, 1, cx, cy), mul(t, (1, 0, 0, 1, -cx, -cy)))
        else:
            continue
        m = mul(m, t)
    return m


# --------------------------------------------------------------------------- #
# path walking
# --------------------------------------------------------------------------- #

_CMD = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])|(' + _NUM + r')')


def path_points(d: str):
    """Absolute on-path points visited by a path's `d` attribute.

    Control points are ignored and arcs contribute only their endpoints, which
    is exactly right for Fritzing connector shapes: a hole drawn as the
    semicircle `m10.658 144 a2.992 2.992 0 0 1 5.984 0` yields its two ends,
    whose midpoint is the hole centre.
    """
    toks = [(c, n) for c, n in _CMD.findall(d or '')]
    i = 0
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    cmd = None
    pts: list[tuple[float, float]] = []

    def nums(k):
        """Consume k numbers from the token stream."""
        nonlocal i
        out = []
        while len(out) < k and i < len(toks):
            c, n = toks[i]
            if c:  # hit the next command letter early
                break
            out.append(float(n))
            i += 1
        return out if len(out) == k else None

    while i < len(toks):
        c, n = toks[i]
        if c:
            cmd = c
            i += 1
            if cmd in 'Zz':
                cur = start
                pts.append(cur)
                cmd = None
            continue
        if cmd is None:
            i += 1
            continue

        rel = cmd.islower()
        up = cmd.upper()
        if up == 'M':
            v = nums(2)
            if v is None:
                break
            cur = (cur[0] + v[0], cur[1] + v[1]) if rel else (v[0], v[1])
            start = cur
            pts.append(cur)
            cmd = 'l' if rel else 'L'  # subsequent pairs are implicit linetos
        elif up == 'L':
            v = nums(2)
            if v is None:
                break
            cur = (cur[0] + v[0], cur[1] + v[1]) if rel else (v[0], v[1])
            pts.append(cur)
        elif up == 'H':
            v = nums(1)
            if v is None:
                break
            cur = (cur[0] + v[0], cur[1]) if rel else (v[0], cur[1])
            pts.append(cur)
        elif up == 'V':
            v = nums(1)
            if v is None:
                break
            cur = (cur[0], cur[1] + v[0]) if rel else (cur[0], v[0])
            pts.append(cur)
        elif up in ('C', 'S', 'Q', 'T'):
            k = {'C': 6, 'S': 4, 'Q': 4, 'T': 2}[up]
            v = nums(k)
            if v is None:
                break
            ex, ey = v[-2], v[-1]
            cur = (cur[0] + ex, cur[1] + ey) if rel else (ex, ey)
            pts.append(cur)
        elif up == 'A':
            v = nums(7)
            if v is None:
                break
            ex, ey = v[5], v[6]
            cur = (cur[0] + ex, cur[1] + ey) if rel else (ex, ey)
            pts.append(cur)
        else:
            i += 1
    return pts


# --------------------------------------------------------------------------- #
# element bounding boxes
# --------------------------------------------------------------------------- #

def _f(el, name, default=0.0):
    v = el.get(name)
    if v is None or v == '':
        return default
    try:
        return length_to_px(v) if re.search(r'[a-z%]', v, re.I) else float(v)
    except ValueError:
        return default


def local_bbox(el):
    """Bounding box (x0, y0, x1, y1) of one element in its own coordinates."""
    t = tag_of(el)
    if t == 'rect':
        x, y = _f(el, 'x'), _f(el, 'y')
        return (x, y, x + _f(el, 'width'), y + _f(el, 'height'))
    if t == 'circle':
        cx, cy, r = _f(el, 'cx'), _f(el, 'cy'), _f(el, 'r')
        return (cx - r, cy - r, cx + r, cy + r)
    if t == 'ellipse':
        cx, cy = _f(el, 'cx'), _f(el, 'cy')
        rx, ry = _f(el, 'rx'), _f(el, 'ry')
        return (cx - rx, cy - ry, cx + rx, cy + ry)
    if t == 'line':
        x1, y1 = _f(el, 'x1'), _f(el, 'y1')
        x2, y2 = _f(el, 'x2'), _f(el, 'y2')
        return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
    if t in ('path',):
        pts = path_points(el.get('d', ''))
        if not pts:
            return None
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))
    if t in ('polygon', 'polyline'):
        v = [float(x) for x in re.findall(_NUM, el.get('points', ''))]
        if len(v) < 2:
            return None
        xs, ys = v[0::2], v[1::2]
        return (min(xs), min(ys), max(xs), max(ys))
    return None


def _union(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def subtree_bbox(el, m=IDENTITY):
    """Bounding box of `el` and its descendants, in the coordinate space that
    `m` maps into."""
    m = mul(m, parse_transform(el.get('transform', '')))
    box = local_bbox(el)
    if box is not None:
        pts = [apply(m, (box[0], box[1])), apply(m, (box[2], box[1])),
               apply(m, (box[0], box[3])), apply(m, (box[2], box[3]))]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        box = (min(xs), min(ys), max(xs), max(ys))
    for child in el:
        box = _union(box, subtree_bbox(child, m))
    return box


def element_segments(svg_text: str, wanted: set[str] | None = None):
    """Map element id -> (start, end) in pixels, for line and path elements.

    A Fritzing bendable leg is a `<line>` whose first point is where the leg
    joins the part body and whose second point is the tip of the leg the part
    ships with. Anchoring to the element's *centre* instead misplaces the leg by
    half its length, so the endpoints matter.
    """
    root = ET.fromstring(svg_text)
    sx, sy, _, _ = svg_scale(root)
    out: dict[str, tuple[tuple[float, float], tuple[float, float]]] = {}

    def walk(el, m):
        m = mul(m, parse_transform(el.get('transform', '')))
        eid = el.get('id')
        if eid and (wanted is None or eid in wanted):
            t = tag_of(el)
            pts = None
            if t == 'line':
                pts = [(_f(el, 'x1'), _f(el, 'y1')),
                       (_f(el, 'x2'), _f(el, 'y2'))]
            elif t == 'path':
                p = path_points(el.get('d', ''))
                if p:
                    pts = [p[0], p[-1]]
            if pts:
                a, b = apply(m, pts[0]), apply(m, pts[1])
                out[eid] = ((a[0] * sx, a[1] * sy), (b[0] * sx, b[1] * sy))
        for child in el:
            walk(child, m)

    walk(root, IDENTITY)
    return out


def element_centres(svg_text: str, wanted: set[str] | None = None):
    """Map element id -> (x, y) centre in pixels, for a Fritzing part SVG.

    Coordinates already include the viewBox->pixel scale, so they can be added
    straight to an instance's scene position.
    """
    root = ET.fromstring(svg_text)
    sx, sy, _, _ = svg_scale(root)
    out: dict[str, tuple[float, float]] = {}

    def walk(el, m):
        m = mul(m, parse_transform(el.get('transform', '')))
        eid = el.get('id')
        if eid and (wanted is None or eid in wanted):
            # bbox of the subtree, but computed *without* re-applying el's own
            # transform (already folded into m)
            box = local_bbox(el)
            if box is not None:
                pts = [apply(m, (box[0], box[1])), apply(m, (box[2], box[1])),
                       apply(m, (box[0], box[3])), apply(m, (box[2], box[3]))]
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                box = (min(xs), min(ys), max(xs), max(ys))
            for child in el:
                box = _union(box, subtree_bbox(child, m))
            if box is not None:
                out[eid] = ((box[0] + box[2]) / 2.0 * sx,
                            (box[1] + box[3]) / 2.0 * sy)
        for child in el:
            walk(child, m)

    walk(root, IDENTITY)
    return out
