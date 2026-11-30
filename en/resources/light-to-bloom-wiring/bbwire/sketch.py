"""Build Fritzing .fzz sketches with exact part and wire placement.

Coordinates are Fritzing scene pixels at 90 DPI, so one breadboard hole pitch
(0.1in) is 9 px. Everything is positioned by *hole name* rather than raw
coordinates, so a diagram reads like a wiring instruction:

    s = Sketch()
    bb = s.add_breadboard()
    s.wire(bb.hole('16J'), bb.hole('21J'), colour='blue', bow=0.25)
    s.save('out.fzz')
"""

from __future__ import annotations

import hashlib
import math
import os
import shutil
import zipfile
from collections.abc import Iterable
from dataclasses import dataclass, field

from .parts import Part, PartLibrary, hole_connector, VIEW_PREFIX

# Fritzing breadboard view layer names
L_BREADBOARD = 'breadboardbreadboard'   # the breadboard part's own layer
L_PART = 'breadboard'                   # ordinary components
L_WIRE = 'breadboardWire'               # wires

HALF_BREADBOARD = '0152b316-ca6e-11ee-a6fa-8be78db221f8BreadboardModuleID'
FULL_BREADBOARD = 'BreadboardModuleID'
LED_5MM = '5mmColorLEDModuleID'
RESISTOR = 'ResistorModuleID'
WIRE = 'WireModuleID'

#: Marc's wire palette, taken from his own sketches.
COLOURS = {
    'black': '#404040',   # ground / jumpers
    'red': '#cc1414',     # power
    'blue': '#418dd9',    # signal
    'orange': '#ef6100',  # signal
    # measured from Marc's PIR sketch, where the signal wire is matched to the
    # colour of the sensor module's own yellow pigtail
    'yellow': '#fff800',
    'green': '#25cc35',   # measured from HC-SR04P-pico.fzz
    'white': '#ffffff',
    'grey': '#8c8c8c',
}

#: Default breadboard wire thickness, matching Fritzing's own default.
DEFAULT_MILS = 22.2222


# --------------------------------------------------------------------------- #
# Hand-edit protection
#
# A .fzz is generated, but Marc also opens them in Fritzing to correct routing,
# and those corrections are the input to the WIRING-STYLE feedback loop. So each
# save records a digest of exactly what it wrote; if the file no longer matches,
# something else changed it and the next run must not just clobber it.
#
# Digests are kept beside the sketch in a hidden directory rather than inside the
# .fzz, so Fritzing never sees them and they cannot affect what it loads.
# --------------------------------------------------------------------------- #

STAMP_DIR = '.bbwire-stamps'


class HandEditedError(RuntimeError):
    """A .fzz was modified outside bbwire and would have been overwritten."""


def _stamp_path(path: str) -> str:
    d, name = os.path.split(os.path.abspath(path))
    return os.path.join(d, STAMP_DIR, name + '.sha256')


def _digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _read_stamp(path: str) -> str | None:
    try:
        with open(_stamp_path(path), encoding='utf-8') as fh:
            return fh.read().strip()
    except OSError:
        return None


def _write_stamp(path: str) -> None:
    sp = _stamp_path(path)
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    with open(sp, 'w', encoding='utf-8') as fh:
        fh.write(_digest(path) + '\n')


def adopt(path: str) -> None:
    """Record the sketch as it stands as 'generated'.

    For sketches that predate stamping, or after deliberately folding hand edits
    back into the script. Without this, an unstamped file is trusted on its next
    save, which is the one window where an edit could still be lost.
    """
    _write_stamp(path)


@dataclass
class Ref:
    """A specific connector on a specific instance."""
    inst: 'Instance'
    connector: str

    @property
    def scene(self) -> tuple[float, float]:
        return self.inst.connector_scene(self.connector)


@dataclass
class Instance:
    part: Part
    title: str
    model_index: int
    x: float = 0.0
    y: float = 0.0
    z: float = 2.5
    layer: str = L_PART
    properties: dict[str, str] = field(default_factory=dict)
    # connector -> list of (other_instance, other_connector)
    connects: dict[str, list[tuple['Instance', str]]] = \
        field(default_factory=dict)
    #: connector -> (dx, dy) from the body's attachment point to the hole, for
    #: parts with bendable legs (LEDs, resistors). Without an explicit leg,
    #: Fritzing draws its own default one and the body floats away from the hole.
    legs: dict[str, tuple[float, float]] = field(default_factory=dict)

    def connector_scene(self, connector: str) -> tuple[float, float]:
        cx, cy = self.part.centre(connector)
        return (self.x + cx, self.y + cy)

    def ref(self, connector: str) -> Ref:
        return Ref(self, connector)


class Breadboard(Instance):
    """An Instance that can be addressed by hole name."""

    def hole(self, name: str) -> Ref:
        cid = hole_connector(name)
        if not self.part.has(cid):
            raise KeyError(f'{self.title}: no hole {name!r} ({cid})')
        return Ref(self, cid)

    def hole_scene(self, name: str) -> tuple[float, float]:
        return self.hole(name).scene

    def hole_positions(self) -> dict[str, tuple[float, float]]:
        idx = getattr(self, '_hole_index', None)
        if idx is None:
            idx = {cid: self.connector_scene(cid)
                   for cid in self.part.connectors if self.part.has(cid)}
            self._hole_index = idx
        return idx

    def hole_at(self, pt: tuple[float, float],
                tol: float = 2.0) -> str | None:
        """The hole nearest `pt`, or None if none is within `tol` pixels."""
        best, best_d = None, tol
        for cid, p in self.hole_positions().items():
            d = math.dist(p, pt)
            if d <= best_d:
                best, best_d = cid, d
        return best


@dataclass
class Wire:
    model_index: int
    x: float
    y: float
    x2: float
    y2: float
    colour: str
    mils: float
    z: float
    bow: float
    ends: tuple[Ref, Ref]

    def bezier(self):
        """Control points for a smooth bow, as offsets from the wire origin.

        `bow` is the perpendicular bulge as a fraction of wire length; the sign
        picks the side. Control points sit at 1/4 and 3/4 along, which gives the
        clean symmetric arc seen in hand-routed Fritzing sketches.
        """
        if not self.bow:
            return None
        L = math.hypot(self.x2, self.y2)
        if L <= 0:
            return None
        ux, uy = self.x2 / L, self.y2 / L
        px, py = -uy, ux
        k = self.bow * L
        cp0 = (0.25 * L * ux + k * px, 0.25 * L * uy + k * py)
        cp1 = (0.75 * L * ux + k * px, 0.75 * L * uy + k * py)
        return cp0, cp1


def _flatten(w: Wire, steps: int = 40) -> list[tuple[float, float]]:
    """Sample a wire's cubic bezier (or its straight line) into points."""
    p0 = (w.x, w.y)
    p3 = (w.x + w.x2, w.y + w.y2)
    bez = w.bezier()
    if not bez:
        return [p0, p3]
    (c0x, c0y), (c1x, c1y) = bez
    p1 = (w.x + c0x, w.y + c0y)
    p2 = (w.x + c1x, w.y + c1y)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((
            u ** 3 * p0[0] + 3 * u * u * t * p1[0]
            + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1]
            + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def _ends(w: Wire) -> str:
    return (f'({w.x:.0f},{w.y:.0f})->'
            f'({w.x + w.x2:.0f},{w.y + w.y2:.0f})')


def _seg_cross(a1, a2, b1, b2):
    """Intersection point of two segments, or None."""
    d1 = (a2[0] - a1[0], a2[1] - a1[1])
    d2 = (b2[0] - b1[0], b2[1] - b1[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return None
    t = ((b1[0] - a1[0]) * d2[1] - (b1[1] - a1[1]) * d2[0]) / den
    u = ((b1[0] - a1[0]) * d1[1] - (b1[1] - a1[1]) * d1[0]) / den
    if 0 <= t <= 1 and 0 <= u <= 1:
        return (a1[0] + t * d1[0], a1[1] + t * d1[1])
    return None


def _segments_cross(pts_a, pts_b):
    """Every intersection between two polylines."""
    hits = []
    for i in range(len(pts_a) - 1):
        for j in range(len(pts_b) - 1):
            hit = _seg_cross(pts_a[i], pts_a[i + 1], pts_b[j], pts_b[j + 1])
            if hit:
                hits.append(hit)
    return hits


def _in_rect(p, rect, inset: float = 0.0) -> bool:
    x0, y0, x1, y1 = rect
    return (x0 + inset <= p[0] <= x1 - inset
            and y0 + inset <= p[1] <= y1 - inset)


def _esc(s: str) -> str:
    return (str(s).replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


class Sketch:
    def __init__(self, library: PartLibrary | None = None,
                 show_grid: bool = False, align_to_grid: bool = False):
        self.lib = library or PartLibrary()
        self.instances: list[Instance] = []
        self.wires: list[Wire] = []
        self._next_index = 1000
        self._counts: dict[str, int] = {}
        self.show_grid = show_grid
        self.align_to_grid = align_to_grid

    # -- ids ---------------------------------------------------------------- #
    def _index(self) -> int:
        self._next_index += 1
        return self._next_index

    def _title(self, stem: str) -> str:
        self._counts[stem] = self._counts.get(stem, 0) + 1
        return f'{stem}{self._counts[stem]}'

    # -- adding parts ------------------------------------------------------- #
    def add_breadboard(self, module_id: str = HALF_BREADBOARD,
                       at: tuple[float, float] = (0.0, 0.0)) -> Breadboard:
        part = self.lib.get(module_id)
        bb = Breadboard(part=part, title=self._title('Breadboard'),
                        model_index=self._index(), x=at[0], y=at[1],
                        z=1.5, layer=L_BREADBOARD)
        self.instances.append(bb)
        return bb

    def add(self, module_id: str, at: tuple[float, float],
            title: str | None = None,
            properties: dict[str, str] | None = None) -> Instance:
        """Place a part with its top-left corner at `at`."""
        part = self.lib.get(module_id)
        stem = ''.join(ch for ch in (part.title or 'Part')
                       if ch.isalnum()) or 'Part'
        inst = Instance(part=part, title=title or self._title(stem),
                        model_index=self._index(), x=at[0], y=at[1],
                        z=2.5 + 0.001 * len(self.instances), layer=L_PART,
                        properties=properties or {})
        self.instances.append(inst)
        return inst

    def seat(self, module_id: str, mapping: dict[str, str],
             board: Breadboard, title: str | None = None,
             properties: dict[str, str] | None = None,
             tolerance: float = 1.0, lift: float = 0.0) -> Instance:
        """Seat a part so its connectors land in given breadboard holes.

        `mapping` is {connector_id: hole_name}. The first entry fixes the
        position; every other entry is verified, so a component whose pin pitch
        does not match the requested holes raises instead of being drawn
        subtly wrong.
        """
        part = self.lib.get(module_id)
        items = list(mapping.items())
        if not items:
            raise ValueError('seat() needs at least one connector->hole pair')

        # Fit by centroid rather than pinning the first pin: some parts describe
        # a connector as its whole lead, so the measured pitch can be a fraction
        # of a pixel off nominal. Centroid alignment spreads that error evenly
        # instead of letting it pile up on the last pin.
        holes = [board.hole_scene(h) for _, h in items]
        offs = [part.seat_point(c) for c, _ in items]
        n = len(items)
        x = sum(h[0] for h in holes) / n - sum(o[0] for o in offs) / n
        y = sum(h[1] for h in holes) / n - sum(o[1] for o in offs) / n

        # Any part with bendable legs must get explicit ones. Left to itself
        # Fritzing supplies a default leg and the body ends up floating away
        # from its holes. Solving each leg individually as the exact vector from
        # its anchor to its hole puts every tip dead in its hole, and lets a
        # lifted part legitimately span holes further apart than its own pitch.
        # y decreases up the board, so a positive lift subtracts.
        if lift or part.bendable:
            iy = y - lift
            inst = self.add(module_id, (x, iy), title=title,
                            properties=properties)
            for (cid, hole), want in zip(items, holes):
                base = part.leg_anchor(cid) or part.centre(cid)
                anchor = (x + base[0], iy + base[1])
                inst.legs[cid] = (want[0] - anchor[0], want[1] - anchor[1])
                self.connect(inst.ref(cid), board.hole(hole))
            self._seat_contacts(inst, board, set(mapping))
            return inst

        problems = []
        for (cid, hole), want, off in zip(items, holes, offs):
            got = (x + off[0], y + off[1])
            d = math.dist(want, got)
            if d > tolerance:
                problems.append(
                    f'{cid}->{hole}: off by {d:.2f}px '
                    f'(want {want[0]:.1f},{want[1]:.1f} '
                    f'got {got[0]:.1f},{got[1]:.1f})')
        if problems:
            raise ValueError(
                f'{part.title} does not fit those holes:\n  '
                + '\n  '.join(problems)
                + '\n(pin pitch mismatch — pick holes matching the part, '
                  'use lift= to stand it on bendable legs, or place it with '
                  'add() and wire it instead)')

        inst = self.add(module_id, (x, y), title=title, properties=properties)
        for cid, hole in items:
            self.connect(inst.ref(cid), board.hole(hole))
        self._seat_contacts(inst, board, set(mapping))
        return inst

    def _seat_contacts(self, inst: Instance, board: Breadboard,
                       already: set[str]):
        """Connect every *other* pin of a seated part that lands in a hole.

        A 40-pin Pico is positioned by naming two pins, but all forty are really
        in holes. Fritzing works this out by proximity; without doing the same,
        the diagram looks correct while 38 pins float electrically — which is
        how an LED ends up ungrounded despite the picture appearing fine.
        """
        for cid in inst.part.connectors:
            if cid in already or not inst.part.has(cid):
                continue
            cx, cy = inst.part.seat_point(cid)
            hole = board.hole_at((inst.x + cx, inst.y + cy))
            if hole:
                self.connect(inst.ref(cid), Ref(board, hole))

    # -- connections -------------------------------------------------------- #
    def connect(self, a: Ref, b: Ref):
        """Record a direct (touching) connection, both ways."""
        a.inst.connects.setdefault(a.connector, []).append((b.inst, b.connector))
        b.inst.connects.setdefault(b.connector, []).append((a.inst, a.connector))

    # -- wires -------------------------------------------------------------- #
    def wire(self, a: Ref, b: Ref, colour: str = 'black',
             bow: float = 0.22, mils: float = DEFAULT_MILS,
             bow_px: float | None = None) -> Wire:
        """Run a wire between two connectors.

        `bow` is the perpendicular bulge as a fraction of the wire's length;
        0 gives a straight wire, positive and negative bow to opposite sides.

        `bow_px` instead fixes the bulge in pixels, overriding `bow`. Use it for
        a bundle of wires that run alongside each other: an equal *fractional*
        bow makes the longer ones bulge further, which lifts them over their
        neighbours' endpoints and creates crossings. An equal absolute offset
        keeps the run parallel.
        """
        ax, ay = a.scene
        bx, by = b.scene
        if bow_px is not None:
            length = math.hypot(bx - ax, by - ay)
            bow = (bow_px / length) if length else 0.0
        hexcol = COLOURS.get(colour, colour)
        if not hexcol.startswith('#'):
            raise ValueError(f'unknown colour {colour!r}; '
                             f'use a name from {sorted(COLOURS)} or #rrggbb')
        w = Wire(model_index=self._index(), x=ax, y=ay,
                 x2=bx - ax, y2=by - ay, colour=hexcol, mils=mils,
                 z=3.5 + 0.001 * len(self.wires), bow=bow, ends=(a, b))
        self.wires.append(w)
        # a wire's connector0 is its origin end, connector1 the far end
        a.inst.connects.setdefault(a.connector, []).append((w, 'connector0'))
        b.inst.connects.setdefault(b.connector, []).append((w, 'connector1'))
        return w

    def rail(self, a: Ref, b: Ref, colour: str = 'red', **kw) -> Wire:
        """A power-rail wire: same as wire() but defaults to red."""
        return self.wire(a, b, colour=colour, **kw)

    # -- connectivity ------------------------------------------------------- #
    def nets(self) -> list[set[tuple[str, str]]]:
        """Electrical nets, as sets of (instance title, connector id).

        Three things short connectors together: a part's internal buses (the
        breadboard's row strips and power rails), a direct seated contact, and a
        wire. Components themselves are not shorts, so an LED's two legs stay on
        separate nets — which is what makes `net_of` able to prove that a
        cathode really does reach ground.
        """
        parent: dict[tuple[str, str], tuple[str, str]] = {}

        def find(n):
            parent.setdefault(n, n)
            while parent[n] != n:
                parent[n] = parent[parent[n]]
                n = parent[n]
            return n

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        for inst in self.instances:
            for bus in inst.part.buses:
                members = [(inst.title, c) for c in bus]
                for m in members[1:]:
                    union(members[0], m)
            for cid, targets in inst.connects.items():
                for other, ocid in targets:
                    title = (f'Wire{other.model_index}'
                             if isinstance(other, Wire) else other.title)
                    union((inst.title, cid), (title, ocid))
        # a wire is a short between its two ends
        for w in self.wires:
            union((f'Wire{w.model_index}', 'connector0'),
                  (f'Wire{w.model_index}', 'connector1'))

        groups: dict[tuple[str, str], set] = {}
        for node in list(parent):
            groups.setdefault(find(node), set()).add(node)
        return list(groups.values())

    def net_of(self, ref: Ref) -> set[tuple[str, str]]:
        key = (ref.inst.title, ref.connector)
        for net in self.nets():
            if key in net:
                return net
        return {key}

    def assert_connected(self, a: Ref, b: Ref, what: str = ''):
        """Fail loudly if two connectors are not on the same net."""
        net = self.net_of(a)
        if (b.inst.title, b.connector) not in net:
            raise AssertionError(
                f'not connected{" (" + what + ")" if what else ""}: '
                f'{a.inst.title}:{a.connector} and {b.inst.title}:{b.connector}'
                f'\n  net of {a.inst.title}:{a.connector} = '
                f'{sorted(x[0] + ":" + x[1] for x in net)}')

    # -- geometry checks ---------------------------------------------------- #
    def crossings(self, clearance: float = 4.0,
                  ignore_bodies: 'Iterable[Instance | str]' = ()) -> list[str]:
        """Places where a wire crosses another wire, a body, or a leg.

        The house rule is that nothing crosses anything unless it cannot be
        helped, and that is not reliably judged by eye — a bowed wire can pass
        within a pixel or two of a leg and look fine at one zoom level. Wires are
        flattened from their beziers and tested properly.

        Intersections within `clearance` of a wire end are ignored: wires
        legitimately meet legs and each other at the holes they share.

        `ignore_bodies` skips the body rectangle of the named instances, while
        still checking their legs. Use it for a module that stands clear of the
        board on its own pigtails or legs — a wire may quite reasonably pass
        underneath a PIR's overhanging case, and Marc's own routing does exactly
        that. It does *not* excuse a wire drawn across a component sitting flat
        on the board.
        """
        skip = {b if isinstance(b, str) else b.title for b in ignore_bodies}
        problems: list[str] = []
        flat = [(w, _flatten(w)) for w in self.wires]

        def far_from_ends(pt, pts_a, pts_b) -> bool:
            for pts in (pts_a, pts_b):
                for end in (pts[0], pts[-1]):
                    if math.dist(pt, end) <= clearance:
                        return False
            return True

        for i, (w1, p1) in enumerate(flat):
            for w2, p2 in flat[i + 1:]:
                for hit in _segments_cross(p1, p2):
                    if far_from_ends(hit, p1, p2):
                        problems.append(
                            f'wire {w1.colour} {_ends(w1)} crosses wire '
                            f'{w2.colour} {_ends(w2)} at '
                            f'({hit[0]:.0f},{hit[1]:.0f})')
                        break

        for inst in self.instances:
            if inst.layer == L_BREADBOARD:
                continue
            body = (inst.x, inst.y,
                    inst.x + inst.part.width_px, inst.y + inst.part.height_px)
            legs = []
            for cid, vec in inst.legs.items():
                base = inst.part.leg_anchor(cid) or inst.part.centre(cid)
                a = (inst.x + base[0], inst.y + base[1])
                legs.append((cid, a, (a[0] + vec[0], a[1] + vec[1])))

            for w, pts in flat:
                inside = ([] if inst.title in skip else
                          [p for p in pts[1:-1] if _in_rect(p, body, inset=1.0)])
                if inside:
                    problems.append(
                        f'wire {w.colour} {_ends(w)} passes through '
                        f'{inst.title} body')
                for cid, a, b in legs:
                    for hit in _segments_cross(pts, [a, b]):
                        if far_from_ends(hit, pts, [a, b]):
                            problems.append(
                                f'wire {w.colour} {_ends(w)} crosses '
                                f'{inst.title} leg {cid} at '
                                f'({hit[0]:.0f},{hit[1]:.0f})')
                            break
        return problems

    def assert_no_crossings(self, clearance: float = 4.0,
                            ignore_bodies: 'Iterable[Instance | str]' = ()):
        problems = self.crossings(clearance, ignore_bodies)
        if problems:
            raise AssertionError('layout crossings:\n  ' + '\n  '.join(problems))

    # -- serialising -------------------------------------------------------- #
    def _wire_layer_of(self, obj) -> str:
        return L_WIRE if isinstance(obj, Wire) else obj.layer

    def _connects_xml(self, owner, connector: str, indent: str) -> str:
        targets = owner.connects.get(connector, []) if hasattr(
            owner, 'connects') else []
        if not targets:
            return ''
        out = [f'{indent}<connects>']
        for other, ocid in targets:
            oi = other.model_index
            out.append(f'{indent}  <connect connectorId="{_esc(ocid)}" '
                       f'modelIndex="{oi}" '
                       f'layer="{self._wire_layer_of(other)}"/>')
        out.append(f'{indent}</connects>')
        return '\n'.join(out) + '\n'

    def to_fz(self) -> str:
        L = []
        L.append('<?xml version="1.0" encoding="UTF-8"?>')
        L.append('<module fritzingVersion="1.0.7" icon=".png">')
        L.append('    <views>')
        L.append(f'        <view name="breadboardView" backgroundColor="#ffffff"'
                 f' gridSize="0.1in" showGrid="{int(self.show_grid)}"'
                 f' alignToGrid="{int(self.align_to_grid)}" viewFromBelow="0"'
                 f' colorWiresByLength="0"/>')
        L.append('        <view name="schematicView" backgroundColor="#ffffff"'
                 ' gridSize="0.1in" showGrid="1" alignToGrid="1"'
                 ' viewFromBelow="0"/>')
        L.append('        <view name="pcbView" backgroundColor="#333333"'
                 ' gridSize="0.1in" showGrid="1" alignToGrid="1"'
                 ' viewFromBelow="0"/>')
        L.append('    </views>')
        L.append('    <instances>')

        for inst in self.instances:
            fzp = os.path.basename(inst.part.fzp_path)
            L.append(f'        <instance moduleIdRef="{_esc(inst.part.module_id)}"'
                     f' modelIndex="{inst.model_index}" path="{_esc(fzp)}">')
            for k, v in inst.properties.items():
                L.append(f'            <property name="{_esc(k)}"'
                         f' value="{_esc(v)}"/>')
            L.append(f'            <title>{_esc(inst.title)}</title>')
            L.append('            <views>')
            L.append(f'                <breadboardView layer="{inst.layer}">')
            L.append(f'                    <geometry z="{inst.z:.5f}"'
                     f' x="{inst.x:.4f}" y="{inst.y:.4f}"/>')
            if inst.connects:
                L.append('                    <connectors>')
                for cid in inst.connects:
                    L.append(f'                        <connector'
                             f' connectorId="{_esc(cid)}"'
                             f' layer="{inst.layer}">')
                    leg = inst.legs.get(cid)
                    if leg:
                        # geometry is the leg's anchor on the body, relative to
                        # the instance origin; the leg then runs to the hole.
                        ax, ay = (inst.part.leg_anchor(cid)
                                  or inst.part.centre(cid))
                        L.append(f'                            <geometry'
                                 f' x="{ax:.4f}" y="{ay:.4f}"/>')
                        L.append('                            <leg>')
                        L.append('                                '
                                 '<point x="0" y="0"/>')
                        L.append('                                <bezier/>')
                        L.append(f'                                '
                                 f'<point x="{leg[0]:.4f}" y="{leg[1]:.4f}"/>')
                        L.append('                                <bezier/>')
                        L.append('                            </leg>')
                    else:
                        L.append('                            '
                                 '<geometry x="0" y="0"/>')
                    body = self._connects_xml(
                        inst, cid, ' ' * 28)
                    if body:
                        L.append(body.rstrip('\n'))
                    L.append('                        </connector>')
                L.append('                    </connectors>')
            L.append('                </breadboardView>')
            L.append('            </views>')
            L.append('        </instance>')

        for w in self.wires:
            L.append(f'        <instance moduleIdRef="{WIRE}"'
                     f' modelIndex="{w.model_index}" path="wire.fzp">')
            L.append(f'            <title>Wire{w.model_index}</title>')
            L.append('            <views>')
            L.append(f'                <breadboardView layer="{L_WIRE}">')
            L.append(f'                    <geometry z="{w.z:.5f}"'
                     f' x="{w.x:.4f}" y="{w.y:.4f}" x1="0" y1="0"'
                     f' x2="{w.x2:.4f}" y2="{w.y2:.4f}" wireFlags="64">')
            bez = w.bezier()
            if bez:
                (c0x, c0y), (c1x, c1y) = bez
                L.append('                    </geometry>')
                L.append(f'                    <wireExtras mils="{w.mils:.4f}"'
                         f' color="{w.colour}" opacity="1" banded="0">')
                L.append('                        <bezier>')
                L.append(f'                            <cp0 x="{c0x:.4f}"'
                         f' y="{c0y:.4f}"/>')
                L.append(f'                            <cp1 x="{c1x:.4f}"'
                         f' y="{c1y:.4f}"/>')
                L.append('                        </bezier>')
                L.append('                    </wireExtras>')
            else:
                L.append('                    </geometry>')
                L.append(f'                    <wireExtras mils="{w.mils:.4f}"'
                         f' color="{w.colour}" opacity="1" banded="0"/>')
            L.append('                    <connectors>')
            for cid, ref in (('connector0', w.ends[0]), ('connector1', w.ends[1])):
                L.append(f'                        <connector'
                         f' connectorId="{cid}" layer="{L_WIRE}">')
                L.append('                            <geometry x="0" y="0"/>')
                L.append('                            <connects>')
                L.append(f'                                <connect'
                         f' connectorId="{_esc(ref.connector)}"'
                         f' modelIndex="{ref.inst.model_index}"'
                         f' layer="{ref.inst.layer}"/>')
                L.append('                            </connects>')
                L.append('                        </connector>')
            L.append('                    </connectors>')
            L.append('                </breadboardView>')
            L.append('            </views>')
            L.append('        </instance>')

        L.append('    </instances>')
        L.append('</module>')
        return '\n'.join(L) + '\n'

    # -- output ------------------------------------------------------------- #
    def save(self, path: str, force: bool = False) -> str:
        """Write a .fzz, bundling any project-local ('bundled') parts.

        Refuses to overwrite a sketch that has been edited in Fritzing since it
        was generated. Marc edits these by hand to correct routing, and a later
        script run would otherwise destroy that work silently — the edits are the
        input to the WIRING-STYLE feedback loop, so losing them loses the lesson
        as well as the picture.

        `force=True` overwrites anyway, keeping a `.bak` first.
        """
        path = os.path.abspath(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)

        if os.path.exists(path):
            stamped = _read_stamp(path)
            actual = _digest(path)
            if stamped is not None and stamped != actual:
                if not force:
                    raise HandEditedError(
                        f'{os.path.basename(path)} has been edited since it was '
                        f'generated — refusing to overwrite.\n'
                        f'  Keep the edits:  render them with '
                        f'`tools/rerender.py {os.path.basename(path)}`, then fold the '
                        f'geometry back into this script with `tools/learn.py`.\n'
                        f'  Discard them:    re-run with --force (a .bak is kept).')
                backup = path + '.bak'
                shutil.copy2(path, backup)
                print(f'  ! overwriting hand-edited sketch; previous kept as '
                      f'{os.path.basename(backup)}')

        stem = os.path.splitext(os.path.basename(path))[0]
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr(f'{stem}.fz', self.to_fz())
            seen = set()
            for inst in self.instances:
                p = inst.part
                if not p.bundled or p.module_id in seen:
                    continue
                seen.add(p.module_id)
                part_name = os.path.basename(p.fzp_path).removeprefix('part.')
                z.writestr('part.' + part_name, p.fzp_text())
                # Every view's SVG must be present: `Fritzing -svg` renders all
                # three views and aborts silently if any referenced SVG is
                # missing, producing no output at all.
                for view, svg_path in p.view_svgs.items():
                    prefix = VIEW_PREFIX.get(view)
                    if not prefix:
                        continue
                    with open(svg_path, encoding='utf-8') as fh:
                        svg_name = os.path.basename(svg_path).removeprefix(f'svg.{prefix}.')
                        archive_name = f'svg.{prefix}.' + svg_name
                        svg_text = fh.read()
                        if archive_name not in z.namelist():
                            z.writestr(archive_name, svg_text)
                        elif z.read(archive_name).decode('utf-8') != svg_text:
                            raise ValueError(f'Conflicting bundled SVG: {archive_name}')
        _write_stamp(path)
        return path
