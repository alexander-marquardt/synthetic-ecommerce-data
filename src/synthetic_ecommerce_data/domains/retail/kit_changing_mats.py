"""A baby changing mat lying on the floor, seen from its foot (gen#1418).

:data:`DRAWINGS` holds the look :mod:`home_piece_looks` gives a Changing Mat. The mat is a padded
section (:func:`_section`) run from its foot to its head and drawn in perspective, so the foot shows
how thick it is and how far its sides rise over the hollow the baby lies in. A wipe-clean mat is
glossy vinyl, welded across and embossed with small stars in its own color; a fabric one is a flat
quilted cotton pad, each diamond swelling between its stitches, creased where it folds.

``edges`` raised gives the high sides the record states. ``compartments`` are pockets on a panel at
its right side, ``fitting`` its carry handle, its zip pouch or its pram clips, and ``trim`` a
contrast binding. A large mat is longer than a standard one.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit, _quad
from synthetic_ecommerce_data.domains.retail.kit_textured import _light

Point = tuple[float, float]

DEFS = (
    _light("mat-light", 0.3, 0.26)
    + '<linearGradient id="mat-end" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".2"/>'
    '<stop offset=".4" stop-color="#000000" stop-opacity=".04"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></linearGradient>'
    '<radialGradient id="mat-puff" cx=".4" cy=".34" r=".7">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".4"/>'
    '<stop offset=".5" stop-color="#ffffff" stop-opacity=".03"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".24"/></radialGradient>'
)
#: How far off the head is, against the foot: the head is drawn at 1 / (1 + this).
FAR = 0.36
#: The foot of a mat on the sheet.
FLOOR = 350.0


def _over(d: str, gid: str) -> str:
    return f'<path d="{d}" fill="url(#{gid})"/>'


def _box(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    return (
        f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} "
        f"L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"
    )


def _seen(base: str) -> str:
    """A thread that shows on the cloth."""
    dark = sum(int(base[i : i + 2], 16) for i in (1, 3, 5)) < 330
    return _tint(base, 0.55) if dark else _shade(base, 0.45)


def _section(u: float, side: float, middle: float) -> float:
    """How thick the padding is ``u`` of the way across: round at its edges, ``side`` at the crest
    of each raised side, and ``middle`` in the hollow."""
    out = min(u, 1 - u)
    if out < 0.1:
        return side * math.sqrt(max(1 - (1 - out / 0.1) ** 2, 0))
    if out < 0.27:
        return middle + (side - middle) * (1 + math.cos(math.pi * (out - 0.1) / 0.17)) / 2
    return middle


@dataclass(frozen=True)
class Pad:
    """A mat on the sheet: its middle, its width at the foot, its length up the sheet, and the
    thickness of its sides and its hollow."""

    cx: float
    width: float
    length: float
    side: float
    middle: float

    def at(self, u: float, v: float, lift: float | None = None) -> Point:
        """The point ``u`` across and ``v`` of the way from the foot to the head: on the mat, or
        ``lift`` over the floor."""
        k = 1 / (1 + FAR * v)
        high = _section(u, self.side, self.middle) if lift is None else lift
        return (self.cx + (u - 0.5) * self.width * k, FLOOR - self.length * (1 + FAR) * v * k - high * k)

    def across(self, v: float, start: float = 0.0, end: float = 1.0) -> list[Point]:
        """The line over the mat at ``v``."""
        return [self.at(start + (end - start) * i / 30, v) for i in range(31)]


def _run(pts: list[Point]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _surface(pad: Pad, paint: str) -> list[str]:
    """The top of the mat, in strips that run from foot to head, each lit by how it leans."""
    n = 40
    edge = [*pad.across(0), *reversed(pad.across(1))]
    out = [_path(_run(edge) + " Z", paint, 2.8)]
    for i in range(n):
        a, b = i / n, (i + 1) / n
        lean = (_section(b, pad.side, pad.middle) - _section(a, pad.side, pad.middle)) / (pad.width / n)
        strip = _quad(pad.at(a, 0), pad.at(b, 0), pad.at(b, 1), pad.at(a, 1))
        light = 0.3 * lean / (1 + abs(lean)) + 0.03
        out.append(_lit(strip, round(light * 1.5, 3)) if light > 0 else _dim(strip, round(-light * 1.5, 3)))
    return [*out, _over(_run(edge) + " Z", "mat-light")]


def _foot(pad: Pad, paint: str) -> list[str]:
    """The end that faces the viewer, which shows the mat's section."""
    end = _run([*pad.across(0), pad.at(0.99, 0, 0), pad.at(0.01, 0, 0)]) + " Z"
    return [_path(end, paint, 2.4, ' class="foot"'), _dim(end, 0.1), _over(end, "mat-end")]


def _star(x: float, y: float, r: float) -> str:
    """A five-pointed star lying on the mat, so a little flat."""
    pts = [(x + math.sin(math.pi * k / 5) * (r if k % 2 == 0 else r * 0.45), y - math.cos(math.pi * k / 5) * (r if k % 2 == 0 else r * 0.45) * 0.72) for k in range(10)]
    return _run(pts) + " Z"


def _vinyl(pad: Pad) -> list[str]:
    """Wipe-clean vinyl: its welds, its embossed stars and the shine on it."""
    welds = [_run(pad.across(v, 0.28, 0.72)) for v in (0.3, 0.62)]
    out = []
    for row, v in enumerate((0.1, 0.22, 0.4, 0.52, 0.72, 0.85)):
        for col in range(4 - row % 2):
            x, y = pad.at(0.32 + 0.12 * (col + 0.5 * (row % 2)), v)
            r = 10 / (1 + FAR * v)
            out += [_dim(_star(x + 1, y + 1.4, r), 0.2), _lit(_star(x, y, r), 0.3)]
    for d in welds:
        out += [_line(d, 4.5, ' stroke-opacity=".2"', "#000000"), f'<g transform="translate(0 4)">{_highlight(d, 2.4, 0.45)}</g>']
    at = pad.at
    gloss = [_quad(at(0.3, 0.9), at(0.42, 0.93), at(0.36, 0.42), at(0.29, 0.3)), _quad(at(0.45, 0.93), at(0.48, 0.93), at(0.42, 0.5), at(0.39, 0.46))]
    crests = " ".join(_run([at(u, v / 10) for v in range(1, 10)]) for u in (0.07, 0.87))
    return [*out, '<g class="sheen">', *(_lit(d, 0.22) for d in gloss), _highlight(crests, 5, 0.5), "</g>"]


def _quilt(pad: Pad, base: str) -> list[str]:
    """Quilted cotton: diamonds stitched through the padding, each swelling between its seams, and
    the two creases it folds at."""
    wide, tall = 6, 6
    puffs, seams = [], []
    for row in range(2 * tall - 1):
        for col in range(wide - row % 2):
            u, v = (col + 0.5 + 0.5 * (row % 2)) / wide, (row + 1) / 2 / tall
            du, dv = 0.5 / wide, 0.5 / tall
            d = _quad(*(pad.at(0.05 + 0.9 * (u + a * du), 0.03 + 0.94 * (v + b * dv)) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))))
            puffs.append(_over(d, "mat-puff"))
            seams.append(d)
    lines = " ".join(seams)
    out = ['<g class="quilt-stitch">', *puffs, _line(lines, 2.8, ' stroke-opacity=".16"', "#000000"), _line(lines, 1.3, ' stroke-dasharray="4 3"', _seen(base)), "</g>"]
    for v in (0.34, 0.67):
        crease = _run(pad.across(v, 0.01, 0.99))
        out += [_line(crease, 7, ' class="crease" stroke-opacity=".24"', "#000000"), f'<g transform="translate(0 5)">{_highlight(crease, 3, 0.45)}</g>']
    return out


def _binding(pad: Pad, color: str) -> list[str]:
    """The piped edge all round the top, and its light."""
    d = _run([*pad.across(0, 0.02, 0.98), *reversed(pad.across(1, 0.02, 0.98))]) + " Z"
    return [_path(d, "none", 10, "", _shade(color, 0.5)), _path(d, "none", 7.4, ' class="binding"', color), f'<g transform="translate(-1 -1.4)">{_highlight(d, 1.8, 0.5)}</g>']


def _wipes(x: float, y: float) -> list[str]:
    """A pack of wipes in its pocket."""
    d = _box(x - 23, y - 32, x + 23, y + 30, 5)
    return [_path(d, "#e9f1f5", 1.8), _over(d, "mat-light"), _path(_box(x - 13, y - 24, x + 13, y - 9, 5), "#8fb7cc", 1.4), _highlight(f"M{x - 18:.1f},{y - 26:.1f} L{x - 18:.1f},{y + 4:.1f}", 2, 0.8)]


def _balm(x: float, y: float) -> list[str]:
    """A tube of balm in its pocket."""
    tube = f"M{x - 14:.1f},{y - 18:.1f} L{x + 14:.1f},{y - 18:.1f} L{x + 16:.1f},{y + 30:.1f} L{x - 16:.1f},{y + 30:.1f} Z"
    return [_path(_box(x - 10, y - 32, x + 10, y - 17, 3), "#c9ced3", 1.6), _path(tube, "#f6efe2", 1.8), _over(tube, "mat-light"), _line(f"M{x - 8:.1f},{y - 7:.1f} L{x + 8:.1f},{y - 7:.1f}", 3, "", "#d98a86")]


def _pockets(pad: Pad, count: int, paint: str, base: str, trim: str) -> list[str]:
    """A panel lying at the mat's right side with ``count`` pockets (``class="compartment"``), the
    wipes and the balm in them."""
    at = pad.at
    panel = _quad(at(0.97, 0.05, 4), at(1.35, 0.05, 4), at(1.35, 0.92, 4), at(0.97, 0.92, 4))
    out = [_path(panel, paint, 2.6), _dim(panel, 0.12), _over(panel, "mat-light")]
    for k in reversed(range(count)):
        low, high = 0.09 + 0.42 * k, 0.09 + 0.42 * k + 0.26
        a, b, c, d = at(1.05, low, 4), at(1.32, low, 4), at(1.32, high, 4), at(1.05, high, 4)
        x, y = (c[0] + d[0]) / 2, c[1]
        out += [*(_wipes(x, y - 2) if k % 2 else _balm(x, y - 2)), '<g class="compartment">']
        front = _quad(a, b, (c[0] + 2, c[1]), (d[0] - 2, d[1]))
        out += [_path(front, paint, 2.2), _over(front, "mat-light"), _line(f"M{d[0]:.1f},{d[1] + 2:.1f} L{c[0]:.1f},{c[1] + 2:.1f}", 6.5, "", trim)]
        out += [_line(f"M{d[0] + 4:.1f},{d[1] + 12:.1f} L{c[0] - 3:.1f},{c[1] + 12:.1f}", 1.3, ' stroke-dasharray="4 3"', _seen(base)), "</g>"]
    return out


def _handle(pad: Pad, base: str) -> list[str]:
    """A webbing handle at the head."""
    (a, b), (c, e) = pad.at(0.34, 0.99), pad.at(0.66, 0.99)
    d = f"M{a:.1f},{b + 8:.1f} Q{a + 2:.1f},{b - 19:.1f} {(a + c) / 2:.1f},{b - 19:.1f} Q{c - 2:.1f},{e - 19:.1f} {c:.1f},{e + 8:.1f}"
    return [_line(d, 16, "", INK), _line(d, 12, ' class="handle"', _shade(base, 0.16)), _line(d, 1.5, ' stroke-dasharray="5 3"', _seen(base))]


def _clips(pad: Pad, base: str) -> list[str]:
    """A strap and a snap clip at each corner of the head, which hold it to a pram."""
    out = []
    for u in (0.16, 0.84):
        x, y = pad.at(u, 1)
        d = f"M{x:.1f},{y + 14:.1f} L{x:.1f},{y - 12:.1f}"
        out += [_line(d, 18, "", INK), _line(d, 14, ' class="strap"', _tint(base, 0.2)), _path(_box(x - 13, y - 32, x + 13, y - 8, 7), "#c3c8cd", 2), _path(_box(x - 6, y - 26, x + 6, y - 15, 3), "#fbfaf6", 1.4), _highlight(f"M{x - 9:.1f},{y - 28:.1f} L{x + 4:.1f},{y - 28:.1f}", 2, 0.8)]
    return out


def _pouch(paint: str, base: str) -> list[str]:
    """The zip pouch that comes with the mat, leaning on its foot."""
    d = _box(238, 252, 366, 354, 14)
    return [
        '<g class="pouch">', _dim(_box(232, 256, 362, 356, 14), 0.26), _path(d, paint, 2.6), _over(d, "mat-light"),
        _lit("M250,290 Q292,282 334,290 Q296,300 256,342 Q246,318 250,290 Z", 0.2),
        _line("M248,274 L356,274", 11, "", _shade(base, 0.5)), _line("M248,274 L356,274", 5, ' stroke-dasharray="3 2.4"', "#d6dade"),
        _path("M334,268 L352,270 L352,278 L334,280 Z M347,278 L354,278 L355,300 L346,300 Z", "#c3c8cd", 1.4), "</g>",
    ]  # fmt: skip


def padded(
    paint: str, fill: Fill, label: str | None, wipe_clean: str = "yes", compartments: str = "0",
    size: str = "standard", fitting: str = "", trim: str = "", edges: str = "",
) -> list[str]:  # fmt: skip
    """A changing mat of ``size``, seen from its foot."""
    base, pockets, glossy = fill.base, int(compartments), wipe_clean == "yes"
    side, middle = (92.0, 34.0) if edges else (66.0, 32.0) if glossy else (30.0, 30.0)
    length = (238 if size == "large" else 222) - (0.74 * side - 22) * 0.6
    pad = Pad(148, 232, length, side, middle) if pockets else Pad(200, 332, length, side, middle)
    bind = trim or _shade(base, 0.2)
    out = [DEFS, _shadow(200, 356, 160), *(_pockets(pad, pockets, paint, base, bind) if pockets else [])]
    out += _handle(pad, base) if fitting == "handle" else _clips(pad, base) if fitting == "clips" else []
    out += [*_surface(pad, paint), *(_vinyl(pad) if glossy else _quilt(pad, base)), *_foot(pad, paint), *_binding(pad, bind)]
    return [*out, *(_pouch(paint, base) if fitting == "pouch" else [])]


DRAWINGS = {"padded mat": padded}
