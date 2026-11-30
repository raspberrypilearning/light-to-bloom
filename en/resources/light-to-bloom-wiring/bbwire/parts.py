"""Fritzing part discovery and connector geometry.

A `Part` knows its moduleId, its breadboard SVG, and where every connector sits
in pixels relative to the part's top-left corner. That last bit is what lets us
drop a component into an exact breadboard hole.

`PartLibrary` indexes every .fzp Fritzing can see: the bundled core/contrib
parts, the user's own parts folder, per-sketch local_parts, and this project's
`parts/` directory.
"""

from __future__ import annotations

import glob
import os
import re
import shutil
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from . import geom

APP_PARTS = os.path.expanduser(os.environ.get(
    'FRITZING_PARTS', '/Applications/Fritzing.app/Contents/Resources/fritzing-parts'))
USER_FRITZING = os.path.expanduser('~/Documents/Fritzing')
LOCAL_PARTS = os.path.expanduser(
    '~/Library/Application Support/Fritzing/Fritzing/local_parts')
PROJECT_PARTS = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'parts')

#: Fritzing's four part views, and the prefix each uses inside a .fzz bundle.
VIEWS = ('iconView', 'breadboardView', 'schematicView', 'pcbView')
VIEW_PREFIX = {'iconView': 'icon', 'breadboardView': 'breadboard',
               'schematicView': 'schematic', 'pcbView': 'pcb'}


@dataclass
class Connector:
    id: str
    name: str
    svg_id: str | None
    terminal_id: str | None
    #: set when the part declares a bendable leg for this connector. Such parts
    #: (LEDs, resistors) get a Fritzing-chosen default leg unless the sketch
    #: writes an explicit one, which is what makes bodies float off their holes.
    leg_id: str | None = None
    pin_centre: tuple[float, float] | None = None
    terminal_centre: tuple[float, float] | None = None
    #: where a bendable leg joins the body, and the leg the part ships with
    leg_anchor: tuple[float, float] | None = None
    leg_default: tuple[float, float] | None = None

    @property
    def centre(self) -> tuple[float, float]:
        """Where a wire should attach: the terminal if the part defines one."""
        return self.terminal_centre or self.pin_centre


@dataclass
class Part:
    module_id: str
    title: str
    fzp_path: str
    bb_svg_path: str | None
    width_px: float = 0.0
    height_px: float = 0.0
    connectors: dict[str, Connector] = field(default_factory=dict)
    bundled: bool = False       # embed this part inside generated .fzz files
    #: view name ('breadboardView', 'iconView', ...) -> resolved SVG path.
    #: Fritzing's -svg export renders all views, so a bundled part must ship
    #: every one of these or the export aborts with no output.
    view_svgs: dict[str, str] = field(default_factory=dict)
    #: sets of connector ids shorted together inside the part (breadboard strips)
    buses: list[set[str]] = field(default_factory=list)

    @property
    def bendable(self) -> set[str]:
        """Connectors that carry a bendable leg."""
        return {c.id for c in self.connectors.values() if c.leg_id}
    _fzp_text: str | None = None
    _svg_text: str | None = None

    # -- geometry ---------------------------------------------------------- #
    def centre(self, connector_id: str) -> tuple[float, float]:
        c = self.connectors.get(connector_id)
        if c is None:
            raise KeyError(
                f'{self.title}: no connector {connector_id!r} '
                f'(have {len(self.connectors)}: '
                f'{sorted(self.connectors)[:8]}...)')
        if c.centre is None:
            raise ValueError(
                f'{self.title}: connector {connector_id!r} has no geometry '
                f'(svgId={c.svg_id!r} not found in breadboard SVG)')
        return c.centre

    def has(self, connector_id: str) -> bool:
        c = self.connectors.get(connector_id)
        return c is not None and c.centre is not None

    def seat_point(self, connector_id: str) -> tuple[float, float]:
        """Where this connector meets the board when the part is seated.

        For a part with bendable legs that is the tip of its default leg, not
        the pin on the body — so a seated LED stands on legs of the length its
        designer intended, with the tips in the holes.
        """
        c = self.connectors.get(connector_id)
        if c is not None and c.leg_anchor and c.leg_default:
            return (c.leg_anchor[0] + c.leg_default[0],
                    c.leg_anchor[1] + c.leg_default[1])
        return self.centre(connector_id)

    def leg_anchor(self, connector_id: str) -> tuple[float, float] | None:
        c = self.connectors.get(connector_id)
        return c.leg_anchor if c is not None else None

    def by_name(self, name: str) -> list[str]:
        """Connector ids whose declared name matches, e.g. 'GPIO17' or 'GND'.

        Boards that label their pins — the Raspberry Pi parts name every header
        pin — can be addressed by function instead of by connector index.
        Returns a list because names repeat (a Pi has nine GND pins).
        """
        want = name.strip().lower()
        return [c.id for c in self.connectors.values()
                if (c.name or '').strip().lower() == want]

    def one_by_name(self, name: str) -> str:
        """As `by_name`, but insists on exactly one match."""
        hits = self.by_name(name)
        if len(hits) != 1:
            raise KeyError(
                f'{self.title}: {len(hits)} connectors named {name!r}'
                + (f' ({hits})' if hits else ''))
        return hits[0]

    # -- bundling ---------------------------------------------------------- #
    def fzp_text(self) -> str:
        if self._fzp_text is None:
            self._fzp_text = open(self.fzp_path, encoding='utf-8').read()
        return self._fzp_text

    def svg_text(self) -> str:
        if self._svg_text is None and self.bb_svg_path:
            self._svg_text = open(self.bb_svg_path, encoding='utf-8').read()
        return self._svg_text or ''


def _svg_roots_for(fzp_path: str) -> list[str]:
    """Candidate directories that a part's `image` path may be relative to."""
    d = os.path.dirname(fzp_path)
    roots = []
    if fzp_path.startswith(APP_PARTS):
        roots += [os.path.join(APP_PARTS, 'svg', sub)
                  for sub in ('core', 'contrib', 'obsolete', 'user')]
    if fzp_path.startswith(USER_FRITZING):
        roots += [os.path.join(USER_FRITZING, 'parts', 'svg', sub)
                  for sub in ('user', 'core', 'contrib')]
    # local_parts and project parts keep svg alongside the fzp
    roots += [d, os.path.join(d, 'svg'),
              os.path.join(os.path.dirname(d), 'svg'),
              os.path.join(d, '..', 'svg')]
    roots += [os.path.join(PROJECT_PARTS, 'svg'), PROJECT_PARTS]
    return roots


def load_part(fzp_path: str, bundled: bool = False) -> Part | None:
    """Read a .fzp and resolve its breadboard connector geometry."""
    try:
        root = ET.parse(fzp_path).getroot()
    except ET.ParseError:
        return None
    module_id = root.get('moduleId')
    if not module_id:
        return None
    title = (root.findtext('title') or '').strip()

    roots = _svg_roots_for(fzp_path)

    def resolve(view: str, image: str) -> str | None:
        short = VIEW_PREFIX.get(view, view)
        for r in roots:
            cand = os.path.normpath(os.path.join(r, image))
            if os.path.exists(cand):
                return cand
            # local_parts / fzz bundles flatten svgs as "svg.<view>.<name>"
            flat = os.path.normpath(
                os.path.join(r, f'svg.{short}.' + os.path.basename(image)))
            if os.path.exists(flat):
                return flat
        return None

    view_svgs: dict[str, str] = {}
    for view in VIEWS:
        layers = root.find(f'./views/{view}/layers')
        image = layers.get('image') if layers is not None else None
        if not image:
            continue
        found = resolve(view, image)
        if found:
            view_svgs[view] = found

    svg_path = view_svgs.get('breadboardView')

    part = Part(module_id=module_id, title=title, fzp_path=fzp_path,
                bb_svg_path=svg_path, bundled=bundled, view_svgs=view_svgs)

    conns: dict[str, Connector] = {}
    for c in root.findall('./connectors/connector'):
        p = c.find('./views/breadboardView/p')
        conns[c.get('id')] = Connector(
            id=c.get('id'), name=c.get('name') or '',
            svg_id=p.get('svgId') if p is not None else None,
            terminal_id=p.get('terminalId') if p is not None else None,
            leg_id=p.get('legId') if p is not None else None)
    part.connectors = conns

    # internal strips: for a breadboard these are the row and rail buses, which
    # is what makes two different holes the same electrical node
    for bus in root.findall('./buses/bus'):
        members = {m.get('connectorId') for m in bus.findall('nodeMember')
                   if m.get('connectorId')}
        if len(members) > 1:
            part.buses.append(members)

    if svg_path:
        text = open(svg_path, encoding='utf-8').read()
        part._svg_text = text
        wanted = set()
        for c in conns.values():
            if c.svg_id:
                wanted.add(c.svg_id)
            if c.terminal_id:
                wanted.add(c.terminal_id)
        centres = geom.element_centres(text, wanted or None)
        for c in conns.values():
            if c.svg_id:
                c.pin_centre = centres.get(c.svg_id)
            if c.terminal_id:
                c.terminal_centre = centres.get(c.terminal_id)
        leg_ids = {c.leg_id for c in conns.values() if c.leg_id}
        if leg_ids:
            segs = geom.element_segments(text, leg_ids)
            for c in conns.values():
                seg = segs.get(c.leg_id) if c.leg_id else None
                if seg:
                    (ax, ay), (bx, by) = seg
                    c.leg_anchor = (ax, ay)
                    c.leg_default = (bx - ax, by - ay)
        svg_root = ET.fromstring(text)
        _, _, w, h = geom.svg_scale(svg_root)
        part.width_px, part.height_px = w, h
    return part


class PartLibrary:
    """Index of every .fzp available, keyed by moduleId."""

    def __init__(self, extra_dirs: list[str] | None = None):
        self._index: dict[str, str] = {}      # moduleId -> fzp path
        self._bundled: set[str] = set()
        self._cache: dict[str, Part] = {}
        self._scan()
        for d in (extra_dirs or []):
            self.add_dir(d, bundled=True)

    def _scan(self):
        pats = [
            os.path.join(APP_PARTS, 'core', '*.fzp'),
            os.path.join(APP_PARTS, 'contrib', '*.fzp'),
            # Fritzing still resolves obsolete parts, and sketches in the wild
            # reference them — the older half breadboard among them.
            os.path.join(APP_PARTS, 'obsolete', '*.fzp'),
            os.path.join(USER_FRITZING, 'parts', 'user', '*.fzp'),
            os.path.join(USER_FRITZING, 'parts', 'contrib', '*.fzp'),
            os.path.join(LOCAL_PARTS, 'user', '*', '*.fzp'),
            os.path.join(LOCAL_PARTS, '*', '*.fzp'),
        ]
        # Portable validation must not silently borrow parts from this machine.
        for pat in ([] if os.environ.get('BBWIRE_PROJECT_ONLY') == '1' else pats):
            for f in glob.glob(pat):
                mid = _module_id_of(f)
                if mid and mid not in self._index:
                    self._index[mid] = f
        # project parts win, and are bundled into generated sketches
        self.add_dir(PROJECT_PARTS, bundled=True)

    def add_dir(self, d: str, bundled: bool = False):
        for f in glob.glob(os.path.join(d, '*.fzp')):
            mid = _module_id_of(f)
            if mid:
                self._index[mid] = f       # override: project parts take priority
                self._cache.pop(mid, None)
                if bundled:
                    self._bundled.add(mid)

    def get(self, module_id: str) -> Part:
        if module_id in self._cache:
            return self._cache[module_id]
        path = self._index.get(module_id)
        if not path:
            raise KeyError(f'no part with moduleId {module_id!r}')
        part = load_part(path, bundled=module_id in self._bundled)
        if part is None:
            raise ValueError(f'could not load part {path}')
        self._cache[module_id] = part
        return part

    def search(self, text: str, limit: int = 20):
        """Find parts whose title or moduleId contains `text`."""
        t = text.lower()
        hits = []
        for mid, path in self._index.items():
            if t in mid.lower() or t in os.path.basename(path).lower():
                hits.append((mid, path))
                continue
            try:
                title = (ET.parse(path).getroot().findtext('title') or '')
            except ET.ParseError:
                continue
            if t in title.lower():
                hits.append((mid, path))
        return hits[:limit]

    def module_ids(self):
        return sorted(self._index)


def _module_id_of(fzp_path: str) -> str | None:
    """Read just the moduleId attribute without a full parse."""
    try:
        with open(fzp_path, encoding='utf-8', errors='replace') as fh:
            head = fh.read(4096)
    except OSError:
        return None
    m = re.search(r'<module[^>]*moduleId="([^"]+)"', head)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- #
# breadboard hole naming
# --------------------------------------------------------------------------- #

_HOLE = re.compile(r'^(\d+)\s*([A-JWXYZ])$', re.I)


def hole_connector(name: str) -> str:
    """'16J' -> 'pin16J'. Accepts 'pin16J' unchanged."""
    n = name.strip()
    if n.lower().startswith('pin'):
        return 'pin' + n[3:].upper()
    m = _HOLE.match(n)
    if not m:
        raise ValueError(
            f'bad hole {name!r}; expected like "16J" (rows 1-30, cols A-J, '
            f'rails W/X bottom, Y/Z top)')
    return f'pin{int(m.group(1))}{m.group(2).upper()}'


# --------------------------------------------------------------------------- #
# repairing parts whose breadboard SVG lacks its layer group
# --------------------------------------------------------------------------- #

def needs_layer_fix(part: Part) -> list[str]:
    """Breadboard layerIds declared by the .fzp but absent from its SVG.

    Fritzing silently renders nothing for such a part in breadboard view. Both
    of the Raspberry Pi Pico parts in this user's library have this defect.
    """
    if not part.bb_svg_path:
        return []
    root = ET.parse(part.fzp_path).getroot()
    layers = root.find('./views/breadboardView/layers')
    if layers is None:
        return []
    declared = [l.get('layerId') for l in layers.findall('layer')]
    ids = set(re.findall(r'id="([^"]+)"', part.svg_text()))
    return [d for d in declared if d and d not in ids]


SVG_NS = 'http://www.w3.org/2000/svg'
_STRUCTURAL = {'defs', 'desc', 'style', 'title', 'metadata'}


_CSS_RULE = re.compile(r'([^{}]+)\{([^{}]*)\}')

# CSS properties worth folding onto elements as presentation attributes
_PRESENTATION = {
    'fill', 'fill-opacity', 'fill-rule', 'stroke', 'stroke-width',
    'stroke-opacity', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray',
    'stroke-miterlimit', 'opacity', 'font-family', 'font-size', 'font-weight',
    'display', 'visibility', 'color',
}


def inline_css(root) -> int:
    """Fold `<style>` class rules into presentation attributes.

    Fritzing renders parts with Qt's SVG engine, which implements SVG Tiny and
    ignores CSS class selectors. Illustrator-exported parts (both Pico parts in
    this library) colour everything through `.cls-N` classes, so under Fritzing
    every shape falls back to black. Returns the number of attributes set.
    """
    rules: dict[str, dict[str, str]] = {}
    for el in root.iter():
        if tag_of_local(el) != 'style':
            continue
        for sel, body in _CSS_RULE.findall(el.text or ''):
            decls = {}
            for decl in body.split(';'):
                if ':' not in decl:
                    continue
                k, v = decl.split(':', 1)
                k, v = k.strip().lower(), v.strip()
                if k in _PRESENTATION:
                    decls[k] = v
            if not decls:
                continue
            for s in sel.split(','):
                s = s.strip()
                if s.startswith('.') and ' ' not in s:
                    rules.setdefault(s[1:], {}).update(decls)
    if not rules:
        return 0
    n = 0
    for el in root.iter():
        cls = el.get('class')
        if not cls:
            continue
        merged: dict[str, str] = {}
        for name in cls.split():
            merged.update(rules.get(name, {}))
        for k, v in merged.items():
            if el.get(k) is None:
                el.set(k, v)
                n += 1
    return n


def tag_of_local(el) -> str:
    return geom.tag_of(el)


#: Legacy Fritzing parts were drawn assuming 72 DPI while Fritzing now renders
#: at 90, so their holes come out at 7.2 px instead of the true 0.1in = 9 px.
#: Every breadboard in the bundled library except the newer half board is
#: affected, and mixing one with a correctly scaled part means pins never line
#: up with holes.
DPI_72_TO_90 = 90.0 / 72.0


def rewrite_svg(text: str, add_layers: list[str], rotate: int = 0,
                fold_css: bool = True, mirror: bool = False,
                scale: float = 1.0) -> str:
    """Add missing layer groups to a part SVG, and optionally rotate/mirror it.

    Transforming the artwork itself, rather than setting a transform on the
    Fritzing instance, keeps connector geometry computable by
    `geom.element_centres` and avoids reproducing Qt's transform bookkeeping.
    `rotate` must be 0, 90, 180 or 270 degrees clockwise; `mirror` flips
    left-to-right afterwards, which swaps which lead of a two-pin part sits on
    which side without tipping it over.
    """
    if rotate not in (0, 90, 180, 270):
        raise ValueError('rotate must be 0, 90, 180 or 270')
    ET.register_namespace('', SVG_NS)
    root = ET.fromstring(text)

    if fold_css:
        inline_css(root)

    # Rescale by restating the declared physical size, leaving the viewBox be:
    # the artwork is unchanged, it just occupies its correct number of pixels.
    if scale != 1.0:
        for attr in ('width', 'height'):
            v = root.get(attr)
            if v:
                root.set(attr, f'{geom.length_to_px(v) * scale:.6g}')

    vb = root.get('viewBox')
    nums = [float(n) for n in re.findall(geom._NUM, vb)] if vb else []
    vw, vh = (nums[2], nums[3]) if len(nums) >= 4 else (None, None)

    # swap declared size for quarter turns
    if rotate in (90, 270):
        w_attr, h_attr = root.get('width'), root.get('height')
        if w_attr is not None and h_attr is not None:
            root.set('width', h_attr)
            root.set('height', w_attr)
        if vw is not None:
            root.set('viewBox', f'0 0 {vh} {vw}')

    keep, move = [], []
    for child in list(root):
        (keep if geom.tag_of(child) in _STRUCTURAL else move).append(child)
    for child in move:
        root.remove(child)

    container = root
    for layer in add_layers:
        g = ET.SubElement(container, f'{{{SVG_NS}}}g')
        g.set('id', layer)
        container = g

    if vw is not None and (rotate or mirror):
        parts_t = []
        # width of the artwork *after* any quarter turn, for the mirror flip
        out_vw = vh if rotate in (90, 270) else vw
        if mirror:
            parts_t.append(f'translate({out_vw} 0) scale(-1 1)')
        if rotate:
            parts_t.append({
                90: f'translate({vh} 0) rotate(90)',
                180: f'translate({vw} {vh}) rotate(180)',
                270: f'translate(0 {vw}) rotate(270)',
            }[rotate])
        rg = ET.SubElement(container, f'{{{SVG_NS}}}g')
        rg.set('transform', ' '.join(parts_t))
        container = rg

    for child in move:
        container.append(child)
    return ET.tostring(root, encoding='unicode', xml_declaration=True)


def write_fixed_part(part: Part, new_module_id: str, out_dir: str,
                     new_title: str | None = None, rotate: int = 0,
                     mirror: bool = False, scale: float = 1.0) -> str:
    """Write a corrected copy of `part` whose breadboard SVG has its layer group.

    The copy gets a *new* moduleId so it can never collide with the original in
    Fritzing's database, leaving the user's own parts library untouched.
    Returns the path of the new .fzp.
    """
    os.makedirs(out_dir, exist_ok=True)
    svg = rewrite_svg(part.svg_text(), needs_layer_fix(part), rotate,
                      mirror=mirror, scale=scale)

    svg_name = os.path.basename(part.bb_svg_path)
    svg_name = re.sub(r'^svg\.breadboard\.', '', svg_name)
    svg_name = f'fixed_{svg_name}'
    svg_dir = os.path.join(out_dir, 'svg', 'breadboard')
    os.makedirs(svg_dir, exist_ok=True)
    with open(os.path.join(svg_dir, svg_name), 'w', encoding='utf-8') as fh:
        fh.write(svg)

    fzp = part.fzp_text()
    fzp = re.sub(r'(<module[^>]*moduleId=")[^"]+(")',
                 lambda m: m.group(1) + new_module_id + m.group(2), fzp, count=1)
    # Point breadboard view at the corrected svg. The element may carry
    # attributes — the 5mm LED declares fliphorizontal/flipvertical — so this
    # must not assume a bare `<breadboardView>` tag.
    fzp, n = re.subn(
        r'(<breadboardView[^>]*>\s*<layers\s+image=")[^"]+(")',
        lambda m: m.group(1) + 'breadboard/' + svg_name + m.group(2),
        fzp, count=1)
    if n != 1:
        raise ValueError(
            f'could not repoint breadboardView image in {part.fzp_path}; '
            f'the rewritten part would still reference the original SVG')
    if new_title:
        fzp = re.sub(r'<title>.*?</title>', f'<title>{new_title}</title>',
                     fzp, count=1, flags=re.S)

    # Copy the other views' SVGs across unchanged, preserving the relative path
    # the .fzp refers to. Without these, `Fritzing -svg` cannot render the
    # schematic/pcb views and aborts the whole export with no output at all.
    src_root = ET.parse(part.fzp_path).getroot()
    for view in VIEWS:
        if view == 'breadboardView':
            continue
        layers = src_root.find(f'./views/{view}/layers')
        image = layers.get('image') if layers is not None else None
        src = part.view_svgs.get(view)
        if not image or not src:
            continue
        dest = os.path.join(out_dir, 'svg', image)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.realpath(src) != os.path.realpath(dest):
            shutil.copyfile(src, dest)

    out_fzp = os.path.join(out_dir, new_module_id + '.fzp')
    with open(out_fzp, 'w', encoding='utf-8') as fh:
        fh.write(fzp)
    return out_fzp
