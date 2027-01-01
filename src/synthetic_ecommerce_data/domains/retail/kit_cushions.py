"""A cushion drawn as a filled, sewn thing in its own fabric (gen#1418).

:data:`DRAWINGS` holds the look :mod:`home_piece_looks` gives a Cushion. ``form`` is its shape: a
square with pulled-out corners, one with a fringe or with ties, an oblong, a pleated round, a
bolster, an empty cover, or a cat, a mouse or a lizard. ``fabric`` is what it is made of, a
texture over the record's own paint, so a patchwork still shows. ``trim`` is a contrast piping, and
``motif`` what its title says is printed on it (:mod:`kit_cushion_prints`).

Each is lit from the upper left, swells in the middle and is shaded to its seam.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
from itertools import pairwise
from typing import Any

from synthetic_ecommerce_data.domains.retail import kit_cushion_prints as prints
from synthetic_ecommerce_data.domains.retail.bag_light import points
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

Point = tuple[float, float]

FABRICS = ("velvet", "linen", "cotton", "chenille", "corduroy", "boucle", "needlepoint")

#: The light on a swollen cushion, and on a round bar of cloth.
DEFS = (
    '<radialGradient id="cushion-swell" cx=".36" cy=".3" r=".82">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".34" stop-color="#ffffff" stop-opacity=".08"/>'
    '<stop offset=".6" stop-color="#000000" stop-opacity=".02"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".4"/></radialGradient>'
    '<linearGradient id="cushion-roll" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".1"/>'
    '<stop offset=".26" stop-color="#ffffff" stop-opacity=".38"/>'
    '<stop offset=".55" stop-color="#000000" stop-opacity=".04"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".46"/></linearGradient>'
)


def _sewn(x0: float, y0: float, x1: float, y1: float, pull: float = 15) -> str:
    """Two panels sewn round a pad: the corners stand out, the sides draw in by ``pull``."""
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, 9
    return (
        f"M{x0 + r:g},{y0:g} Q{cx:g},{y0 + pull * 2:g} {x1 - r:g},{y0:g} Q{x1 + 2:g},{y0 - 2:g} {x1:g},{y0 + r:g} "
        f"Q{x1 - pull * 2:g},{cy:g} {x1:g},{y1 - r:g} Q{x1 + 2:g},{y1 + 2:g} {x1 - r:g},{y1:g} "
        f"Q{cx:g},{y1 - pull * 2:g} {x0 + r:g},{y1:g} Q{x0 - 2:g},{y1 + 2:g} {x0:g},{y1 - r:g} "
        f"Q{x0 + pull * 2:g},{cy:g} {x0:g},{y0 + r:g} Q{x0 - 2:g},{y0 - 2:g} {x0 + r:g},{y0:g} Z"
    )


def _spans(poly: list[Point], axis: int, step: float, inset: float = 4) -> list[tuple[Point, Point]]:
    """The lines across ``poly``, ``step`` apart, each cut to its inside: along x for ``axis`` 0."""
    other = 1 - axis
    low, high = min(p[other] for p in poly), max(p[other] for p in poly)
    out = []
    at = low + step / 2
    while at < high:
        cuts = sorted(
            a[axis] + (b[axis] - a[axis]) * (at - a[other]) / (b[other] - a[other])
            for a, b in pairwise([*poly, poly[0]])
            if (a[other] < at) != (b[other] < at)
        )
        for k in range(0, len(cuts), 2):  # a closed outline is crossed an even number of times
            start, end = cuts[k], cuts[k + 1]
            if end - start > 2 * inset:
                ends = ((start + inset, at), (end - inset, at))
                out.append(ends if axis == 0 else tuple((y, x) for x, y in ends))
        at += step
    return out  # type: ignore[return-value]


def _moved(dx: float, dy: float, part: str) -> str:
    return f'<g transform="translate({dx:g} {dy:g})">{part}</g>'


def _ruled(poly: list[Point], axis: int, step: float) -> str:
    return " ".join(f"M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}" for (a, b), (c, d) in _spans(poly, axis, step))


def _holds(poly: list[Point], x: float, y: float) -> bool:
    """Whether ``poly`` holds the point."""
    within = False
    for (ax, ay), (bx, by) in pairwise([*poly, poly[0]]):
        if (ay < y) != (by < y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            within = not within
    return within


def _inside(poly: list[Point], step: float, rng: random.Random) -> list[Point]:
    """Points spread over ``poly``, about ``step`` apart, off the grid, each with room for a stroke
    above it, below it and at its right."""
    out = []
    for (x0, y), (x1, _) in _spans(poly, 0, step, 7):
        n = int((x1 - x0) // step) + 1
        out += [(x0 + (x1 - x0) * (k + rng.random()) / n, y + rng.uniform(-step, step) / 3) for k in range(n)]
    return [(x, y) for x, y in out if _holds(poly, x - 6, y - 11) and _holds(poly, x + 8, y - 11) and _holds(poly, x, y + 17)]


def weave(poly: list[Point], fabric: str, base: str) -> list[str]:
    """What ``fabric`` shows over the outline ``poly``: its thread, rib, pile or loop."""
    if fabric not in FABRICS:
        raise ValueError(f"unknown cushion fabric {fabric!r}; one of {FABRICS}")
    dark, pale = _shade(base, 0.45), _tint(base, 0.55)
    rng = random.Random(fabric)
    if fabric == "corduroy":
        ribs = _ruled(poly, 1, 11)
        return [_line(ribs, 3.6, ' stroke-opacity=".34"', dark), _moved(-4, 0, _line(ribs, 2.6, ' stroke-opacity=".3"', "#ffffff"))]
    if fabric == "chenille":
        rows = _ruled(poly, 0, 11)
        return [_line(rows, 2.4, ' stroke-opacity=".34"', dark), _moved(0, 5, _line(rows, 5, ' stroke-dasharray="7 5" stroke-opacity=".26"', "#ffffff"))]
    if fabric == "boucle":
        loops = " ".join(f"M{x - 4:.1f},{y:.1f} q{rng.uniform(1, 4):.1f},{rng.uniform(-9, -5):.1f} 7,-1 q1,5 -5,4" for x, y in _inside(poly, 13, rng))
        return [_line(loops, 2.4, ' stroke-opacity=".3"', dark), _moved(-1.5, -1.5, _line(loops, 1.6, ' stroke-opacity=".55"', pale))]
    if fabric == "needlepoint":
        slants = " ".join(f"M{x:.1f},{y + 3:.1f} l6,-6" for (x0, y), (x1, _) in _spans(poly, 0, 9) for x in (x0 + 9 * k for k in range(int((x1 - x0) // 9))))
        return [_line(slants, 3.4, ' stroke-opacity=".3"', dark), _moved(-1, -1.4, _line(slants, 1.6, ' stroke-opacity=".6"', pale))]
    if fabric == "velvet":
        nap = " ".join(f"M{x:.1f},{y:.1f} l{rng.uniform(-2, 2):.1f},{rng.uniform(7, 13):.1f}" for x, y in _inside(poly, 15, rng))
        return [_line(nap, 2.2, ' stroke-opacity=".16"', "#ffffff"), _moved(5, 4, _line(nap, 2, ' stroke-opacity=".13"', "#000000"))]
    step, strong = (6.5, 0.3) if fabric == "linen" else (4.5, 0.16)
    dashes = "9 2 4 3" if fabric == "linen" else "3 2"
    thread = f' stroke-dasharray="{dashes}" stroke-opacity="{strong:g}"'
    return [_line(_ruled(poly, 0, step), 1.2, thread, dark), _line(_ruled(poly, 1, step), 1.1, thread, pale if fabric == "linen" else dark)]


def _piping(d: str, color: str) -> list[str]:
    """A covered cord sewn into the seam ``d``: its shadow on the cloth, itself, and its light."""
    return [
        _line(d, 15, ' stroke-opacity=".16"', "#000000"),
        _path(d, "none", 10, "", _shade(color, 0.5)),
        _path(d, "none", 7.4, ' class="piping"', color),
        _moved(-1.2, -1.2, _line(d, 2, ' stroke-dasharray="5 3" stroke-opacity=".5"', "#ffffff")),
    ]


def _creases(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """The folds that run in from each corner, and the lit ridge beside each."""
    out = []
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for a, b, c, e in ((16, 20, 70, 44), (20, 15, 46, 68)):
            fold = f"M{x + sx * a:g},{y + sy * b:g} Q{x + sx * (a + c) / 2:g},{y + sy * ((b + e) / 2 - 5):g} {x + sx * c:g},{y + sy * e:g} Q{x + sx * ((a + c) / 2 - 3):g},{y + sy * ((b + e) / 2 + 5):g} {x + sx * a:g},{y + sy * b:g} Z"
            out += [_dim(fold, 0.2), _moved(-3 * sx, -3 * sy, _lit(fold, 0.13))]
    return out


def _pad(d: str, paint: str, fill: Fill, fabric: str, trim: str, motif: str, words: str, center: Point = (200, 200), size: float = 1.0) -> list[str]:
    """A filled cushion of outline ``d``: its cloth, what is printed on it, its light and its seam."""
    poly = points(d)
    return [
        _path(d, paint, 2.4),
        *prints.printed(motif, words, fill.base, center, size, [_ruled(poly, axis, 48) for axis in (0, 1)]),
        *weave(poly, fabric, fill.base),
        f'<path d="{d}" fill="url(#cushion-swell)"/>',
        *_piping(d, trim or _shade(fill.base, 0.12)),
    ]


def _square(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    box = (42, 44, 358, 356)
    return [*_pad(_sewn(*box), paint, fill, **cloth), *_creases(*box)]


def _oblong(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    box = (32, 94, 368, 304)
    return [*_pad(_sewn(*box, 9), paint, fill, **cloth, size=0.8), *_creases(*box)]


def _headboard(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A thick wedge as wide as a bed, buttoned in two rows, seen from a little above."""
    face = "M40,110 Q200,92 360,110 Q372,112 372,126 L366,314 Q365,326 352,328 Q200,342 48,328 Q35,326 34,314 L28,126 Q28,112 40,110 Z"
    lid = "M40,110 Q200,92 360,110 L338,72 Q200,56 62,72 Z"
    out = [_path(lid, _tint(fill.base, 0.16), 2.4), _lit(lid, 0.2), *_pad(face, paint, fill, **cloth, center=(200, 218))]
    for y in (176, 256):
        for x in range(80, 340, 60):
            out += [_dim(f"M{x - 20},{y} Q{x},{y - 13} {x + 20},{y} Q{x},{y + 13} {x - 20},{y} Z", 0.16), _ellipse(x, y, 6, 6, _shade(fill.base, 0.15), 1.6), _highlight(f"M{x - 3},{y - 2} Q{x - 1},{y - 4} {x + 2},{y - 3}", 1.6, 0.7)]
    return out


def _fringed(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A square with a knotted fringe on all four sides."""
    yarn = _shade(fill.base, 0.08)
    tassels, knots = [], []
    for k in range(22):
        t = 54 + k * (292 / 21)
        for x, y, dx, dy in ((t, 58, 0, -1), (t, 342, 0, 1), (58, t, -1, 0), (342, t, 1, 0)):
            lean = (k % 3 - 1) * 2
            tassels.append(f"M{x:.1f},{y:.1f} l{dx * 27 + dy * lean:.1f},{dy * 27 + dx * lean:.1f} m{-3 * abs(dy)},{-3 * abs(dx)} l{-dx * 18:.1f},{-dy * 18:.1f}")
            knots.append(_ellipse(x + dx * 9, y + dy * 9, 3.6, 3.6, yarn, 1))
    d = " ".join(tassels)
    box = (56, 57, 344, 343)
    return [_line(d, 6, "", _shade(fill.base, 0.5)), _line(d, 3.6, ' class="fringe"', yarn), *knots, *_pad(_sewn(*box, 9), paint, fill, **cloth), *_creases(*box)]


def _tied(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A flat seat pad with a pair of ties at its two back corners."""
    tape = _shade(fill.base, 0.14)
    out = []
    for d in ("M66,64 Q44,62 34,34 M66,64 Q92,52 88,31", "M334,64 Q356,62 366,34 M334,64 Q308,52 312,31"):
        out += [_line(d, 11, "", _shade(fill.base, 0.55)), _line(d, 8, ' class="tie"', tape), _line(d, 1.4, ' stroke-dasharray="4 3" stroke-opacity=".6"', "#ffffff")]
    box = (40, 62, 360, 358)
    stitches = "".join(_ellipse(x, y, 4.5, 4.5, _shade(fill.base, 0.3), 1.2) for x in (135, 265) for y in (145, 275))
    return [*out, *_pad(_sewn(*box, 6), paint, fill, **cloth), *_creases(*box), stitches]


def _round(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A round cushion printed edge to edge."""
    return _pad(_ring(160), paint, fill, **cloth, center=(200, 196), size=1.75)


def _ring(r: float, cx: float = 200, cy: float = 196) -> str:
    k = r * 0.5523
    return (
        f"M{cx - r:g},{cy:g} C{cx - r:g},{cy - k:.1f} {cx - k:.1f},{cy - r:g} {cx:g},{cy - r:g} C{cx + k:.1f},{cy - r:g} {cx + r:g},{cy - k:.1f} {cx + r:g},{cy:g} "
        f"C{cx + r:g},{cy + k:.1f} {cx + k:.1f},{cy + r:g} {cx:g},{cy + r:g} C{cx - k:.1f},{cy + r:g} {cx - r:g},{cy + k:.1f} {cx - r:g},{cy:g} Z"
    )


def _pleated(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A round cushion, its cloth drawn in by pleats to a covered button."""
    out = _pad(_ring(160), paint, fill, **cloth)
    folds: list[str] = []
    ridges: list[str] = []
    for k in range(28):
        a = math.tau * k / 28
        for lines, turn in ((folds, 0.0), (ridges, 0.09)):
            (x0, y0), (x1, y1), (x2, y2) = ((200 + r * math.cos(a + turn + b), 196 + r * math.sin(a + turn + b)) for r, b in ((20, 0), (86, 0.07), (150, 0)))
            lines.append(f"M{x0:.1f},{y0:.1f} Q{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}")
    button = _ring(21)
    return [
        *out, _line(" ".join(folds), 4, ' class="pleat" stroke-opacity=".26"', "#000000"), _line(" ".join(ridges), 3.4, ' stroke-opacity=".3"', "#ffffff"),
        _dim(_ring(34, 202, 200), 0.24), _path(button, _shade(fill.base, 0.06), 2), f'<path d="{button}" fill="url(#cushion-swell)"/>',
    ]  # fmt: skip


def _bolster(paint: str, fill: Fill, fabric: str, trim: str) -> list[str]:
    """A long round bolster lying at an angle, one gathered end turned to the viewer. It is drawn
    level, then turned."""
    # a cylinder 2.5 times as long as it is thick, foreshortened to 1.8
    body = "M84,126 Q206,112 318,124 Q362,132 362,200 Q362,268 318,276 Q206,288 84,274 Q34,268 34,200 Q34,132 84,126 Z"
    end = "M84,126 C52,128 32,160 32,200 C32,240 52,272 84,274 C112,272 130,240 130,200 C130,160 112,128 84,126 Z"
    side = points("M92,128 Q206,114 318,126 Q358,134 358,200 Q358,266 318,274 Q206,286 92,272 Q134,248 134,200 Q134,152 92,128 Z")
    gathers: list[str] = []
    puffs: list[str] = []
    for k in range(18):
        a = math.tau * k / 18
        for lines, turn in ((gathers, 0.0), (puffs, 0.17)):
            (x0, y0), (x1, y1), (x2, y2) = ((82 + r * 0.64 * math.cos(a + turn + b), 200 + r * math.sin(a + turn + b)) for r, b in ((14, 0), (44, 0.14), (70, 0)))
            lines.append(f"M{x0:.1f},{y0:.1f} Q{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}")
    button = _ring(11, 82, 200)
    parts = [
        _path(body, paint, 2.6), *weave(side, fabric, fill.base), f'<path d="{body}" fill="url(#cushion-roll)"/>',
        _path(end, paint, 0), *weave(points(end), fabric, fill.base), f'<path d="{end}" fill="url(#cushion-swell)"/>',
        _line(" ".join(gathers), 3.2, ' class="gather" stroke-opacity=".3"', "#000000"), _line(" ".join(puffs), 4, ' stroke-opacity=".35"', "#ffffff"),
        *_piping(end, trim or _shade(fill.base, 0.12)), _path(button, _shade(fill.base, 0.1), 1.8), f'<path d="{button}" fill="url(#cushion-swell)"/>',
        _dim("M196,118 Q216,200 200,282 Q226,200 196,118 Z M276,122 Q294,200 280,278 Q304,200 276,122 Z", 0.12),
    ]  # fmt: skip
    return [f'<g transform="rotate(-34 200 200) translate(-4 -40) scale(1.03 1.2)">{"".join(parts)}</g>']


def _cover(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """An empty cover lying flat, its zip along its foot. A set of two is two of these
    (``pack_copies``)."""
    flat = "M44,46 Q200,52 356,47 Q350,200 357,354 Q200,349 43,354 Q49,200 44,46 Z"
    zip_ = "M80,334 Q200,329 318,334"
    return [
        *_pad(flat, paint, fill, **cloth),
        *(part for d in ("M78,104 Q190,158 322,116 Q190,178 78,104 Z", "M70,236 Q150,262 250,238 Q160,282 70,236 Z") for part in (_dim(d, 0.16), _moved(0, -5, _lit(d, 0.12)))),
        _line(zip_, 9, "", _shade(fill.base, 0.55)), _line(zip_, 4, ' class="zip" stroke-dasharray="3 2.4"', "#d6dade"), _path("M316,328 L336,330 L336,338 L316,340 Z", "#c3c8cd", 1.4),
    ]  # fmt: skip


def _cat(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A cat shaped cushion, sitting up, its tail round its feet."""
    d = "M112,40 Q128,38 158,72 Q200,58 242,72 Q272,38 288,40 Q300,80 292,118 Q296,150 276,172 Q332,214 334,300 Q336,354 284,356 L116,356 Q64,354 66,300 Q68,214 124,172 Q104,150 108,118 Q100,80 112,40 Z"
    tail = "M330,286 Q372,300 360,334 Q344,362 262,346 Q216,338 196,344"
    face = [
        _path("M126,62 L150,84 L122,104 Z M274,62 L250,84 L278,104 Z", "#e7b9b4", 1.4),
        *(part for x in (164, 236) for part in (_ellipse(x, 122, 10, 12, "#2b2d31", 1), _ellipse(x - 3, 118, 3, 4, "#ffffff", 0))),
        _path("M192,142 L208,142 L200,152 Z", "#d98a86", 1.4),
        _line("M200,152 Q198,164 186,162 M200,152 Q202,164 214,162 M150,146 L112,140 M150,154 L114,160 M250,146 L288,140 M250,154 L286,160", 2.2, "", INK),
    ]
    return [*_pad(d, paint, fill, **cloth), _dim("M124,172 Q200,196 276,172 Q200,214 124,172 Z", 0.22), _line(tail, 25, "", INK), _line(tail, 20, ' class="tail"', fill.base), _moved(-2, -4, _line(tail, 4, ' stroke-opacity=".4"', "#ffffff")), *face]


def _mouse(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A harvest mouse shaped cushion, side on, its long tail curled over its back."""
    body = "M38,240 Q50,192 98,172 Q132,100 224,98 Q334,102 352,216 Q362,312 304,338 Q200,354 104,336 Q66,308 60,270 Q38,262 38,240 Z"
    tail = "M338,236 Q376,170 338,104 Q306,46 250,46 Q210,48 212,72 Q220,90 244,82"
    ear = _ring(43, 136, 138)
    return [
        _line(tail, 21, "", INK), _line(tail, 16, ' class="tail"', _tint(fill.base, 0.25)), _line(tail, 4, ' stroke-opacity=".5"', "#ffffff"),
        *_pad(body, paint, fill, **cloth),
        _path(ear, paint, 2.4), _path(_ring(28, 138, 143), "#dfa9a0", 1.4), f'<path d="{ear}" fill="url(#cushion-swell)"/>',
        _ellipse(86, 212, 8, 9, "#2b2d31", 1), _ellipse(83, 209, 2.6, 3, "#ffffff", 0), _ellipse(40, 240, 10, 9, "#d98a86", 1.6),
        _line("M62,250 L36,268 M66,256 L46,282", 2, "", INK), _path("M112,330 Q122,357 160,350 L164,334 Z M262,340 Q276,360 314,348 L306,328 Z", "#dfa9a0", 2),
    ]  # fmt: skip


def _lizard(paint: str, fill: Fill, **cloth: Any) -> list[str]:
    """A monitor lizard shaped cushion from above, curled, with a striped tail."""
    d = "M52,78 Q78,30 126,48 Q160,64 166,92 Q246,70 308,124 Q372,186 352,272 Q322,358 216,358 Q112,358 84,300 Q72,250 118,242 Q156,242 168,274 Q188,296 218,284 Q246,268 240,242 Q232,220 188,222 Q112,222 88,166 Q82,148 86,136 Q46,124 52,78 Z"
    legs = "M190,92 Q196,58 232,50 M104,186 Q74,208 50,200 M316,142 Q330,108 352,104"
    toes = "M234,50 l18,-10 M234,50 l20,4 M48,200 l-14,-10 M48,200 l-12,12 M354,104 l8,-14"
    bands = "M348,262 L246,250 M334,306 L240,270 M294,340 L226,286 M236,354 L214,292 M180,350 L196,292 M130,334 L170,282 M94,300 L146,256"
    spots = "".join(_ellipse(x, y, 6, 5, _tint(fill.base, 0.5), 0.8) for x, y in ((124, 128), (160, 124), (198, 112), (238, 112), (274, 128), (304, 156), (324, 194), (136, 168), (176, 160), (218, 152), (256, 168), (286, 202), (170, 196), (214, 190)))
    return [
        _line(legs, 30, "", INK), _line(legs, 25, "", fill.base), _line(toes, 7, "", INK), _line(toes, 4, "", fill.base),
        *_pad(d, paint, fill, **cloth), _line(bands, 11, ' class="band" stroke-opacity=".55"', _shade(fill.base, 0.6)), spots,
        *(part for x, y in ((84, 72), (122, 66)) for part in (_ellipse(x, y, 7, 7, "#f2d26b", 1.6), _ellipse(x, y, 2.6, 5, "#1f2124", 0))),
        _line("M56,66 Q42,56 44,46 M44,46 L36,40 M44,46 L48,36", 3, "", "#c8322b"),
    ]  # fmt: skip


#: ``form`` -> its drawing.
FORMS = {
    "square": _square, "oblong": _oblong, "headboard": _headboard, "fringed": _fringed, "tied": _tied, "round": _round,
    "pleated": _pleated, "cover": _cover, "cat": _cat, "mouse": _mouse, "lizard": _lizard,
}  # fmt: skip


def plump(
    paint: str, fill: Fill, label: str | None, trim: str = "", form: str = "square",
    fabric: str = "cotton", motif: str = "", words: str = "",
) -> list[str]:  # fmt: skip
    """A cushion of ``form`` in ``fabric``, piped in ``trim``, with ``motif`` or ``words`` printed on it."""
    base = [DEFS, _shadow(200, 352, 150)]
    if form == "bolster":
        return [*base, *_bolster(paint, fill, fabric, trim)]
    return [*base, *FORMS[form](paint, fill, fabric=fabric, trim=trim, motif=motif, words=words)]


DRAWINGS = {"plump cushion": plump}
