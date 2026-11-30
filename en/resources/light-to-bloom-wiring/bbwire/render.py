"""Render a .fzz to SVG and PNG using Fritzing's headless exporter.

`Fritzing -svg FOLDER` exports every sketch in FOLDER to SVGs of all three
views. We copy the one sketch into a scratch folder first: Fritzing renders
whatever it finds, and a malformed file there pops up a modal dialog that
would hang the run.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

FRITZING = (os.environ.get('FRITZING_BIN') or shutil.which('Fritzing')
            or shutil.which('fritzing')
            or '/Applications/Fritzing.app/Contents/MacOS/Fritzing')
RSVG_CONVERT = os.environ.get('RSVG_CONVERT') or shutil.which('rsvg-convert')
SVG_NS = 'http://www.w3.org/2000/svg'


class RenderError(RuntimeError):
    pass


def strip_watermark(svg_text: str) -> str:
    """Remove Fritzing's corner watermark, preserving everything else.

    Done via the XML tree rather than a regex: the watermark is a group of
    nested groups, and a non-greedy regex silently truncates it and corrupts
    the rest of the document.
    """
    ET.register_namespace('', SVG_NS)
    root = ET.fromstring(svg_text)
    removed = False
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get('id') == 'watermark':
                parent.remove(child)
                removed = True
    if not removed:
        return svg_text
    out = ET.tostring(root, encoding='unicode', xml_declaration=True)
    return out


def render(fzz_path: str, out_dir: str | None = None,
           png_width: int = 1600, background: str = 'white',
           keep_svg: bool = True, timeout: int = 300,
           remove_watermark: bool = True) -> dict:
    """Export a sketch's breadboard view. Returns {'svg':..., 'png':...}."""
    fzz_path = os.path.abspath(fzz_path)
    if not os.path.exists(fzz_path):
        raise FileNotFoundError(fzz_path)
    if not os.path.exists(FRITZING):
        raise RenderError(f'Fritzing not found at {FRITZING}. Install Fritzing '
                          'and set FRITZING_BIN to its executable path.')

    out_dir = os.path.abspath(out_dir or os.path.dirname(fzz_path))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(fzz_path))[0]

    with tempfile.TemporaryDirectory(prefix='bbwire-render-') as tmp:
        shutil.copy2(fzz_path, os.path.join(tmp, os.path.basename(fzz_path)))
        try:
            proc = subprocess.run([FRITZING, '-svg', tmp],
                                  capture_output=True, text=True,
                                  timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RenderError(
                f'Fritzing timed out after {timeout}s rendering {stem}. '
                f'A modal dialog may be open — check for a Fritzing window.')

        src = os.path.join(tmp, f'{stem}_breadboard.svg')
        if not os.path.exists(src):
            tail = (proc.stderr or proc.stdout or '')[-1500:]
            raise RenderError(
                f'Fritzing produced no breadboard SVG for {stem}.\n{tail}')
        svg_text = open(src, encoding='utf-8').read()

    if remove_watermark:
        svg_text = strip_watermark(svg_text)

    result: dict[str, str] = {}
    svg_out = os.path.join(out_dir, f'{stem}.svg')
    with open(svg_out, 'w', encoding='utf-8') as fh:
        fh.write(svg_text)
    result['svg'] = svg_out

    png_out = os.path.join(out_dir, f'{stem}.png')
    if not RSVG_CONVERT:
        raise RenderError('Install rsvg-convert (librsvg), or set RSVG_CONVERT '
                          'to its executable path.')
    cmd = [RSVG_CONVERT, '-w', str(png_width)]
    if background:
        cmd += ['-b', background]
    cmd += [svg_out, '-o', png_out]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        result['png'] = png_out
    except FileNotFoundError:
        raise RenderError('rsvg-convert not found (brew install librsvg)')
    except subprocess.CalledProcessError as e:
        raise RenderError(f'rsvg-convert failed: {e.stderr.decode()[:500]}')

    if not keep_svg:
        os.unlink(svg_out)
        result.pop('svg')
    return result


def svg_size(svg_path: str) -> tuple[float, float]:
    """viewBox width/height of an exported SVG, in Fritzing pixels."""
    root = ET.parse(svg_path).getroot()
    vb = root.get('viewBox') or ''
    n = [float(x) for x in re.findall(r'-?\d*\.?\d+', vb)]
    return (n[2], n[3]) if len(n) >= 4 else (0.0, 0.0)
