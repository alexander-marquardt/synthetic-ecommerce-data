"""What is worn with a suit (gen#215, redrawn in gen#1204): ``formal_accessory(item)``.

* ``tie``: rolled up from its tail, the front blade laid out to its point, as a tie is boxed or
  laid on a counter. A knitted tie ends square. At full length a tie is sixteen times as long as
  it is wide.
* ``bow_tie``: tied ready, on its neck band with the slide that sets its length.
* ``braces``: a Y back with a leather patch, three clips and two slides, each strap laid in bends
  so that its true width shows.
* ``cummerbund``: its pleats across the front, its strap and buckle looped behind.
* ``pocket_square``: folded for a breast pocket, four points up, each with its rolled hem.

The item is stamped on its group (``class="item-bow_tie"``). ``cloth`` is the record's own
(:mod:`suit_looks`), and a striped tie's stripes run on the slant, as they are cut.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_suit_parts as parts
from synthetic_ecommerce_data.domains.retail.ground_shadow import ellipse
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_suit_parts import Point, group, seam

METAL, LEATHER = "#c9ced4", "#6b4426"
#: The slanted stripe's repeat, in sheet units.
REPEAT = 56


def _defs(fill: Fill, cloth: str) -> str:
    e = REPEAT
    run = f"M0,{e} L{e},0 M-{e / 2},{e / 2} L{e / 2},-{e / 2} M{e / 2},{e * 1.5} L{e * 1.5},{e / 2}"
    slant = (
        f'<pattern id="tie-stripe" width="{e}" height="{e}" patternUnits="userSpaceOnUse">'
        f'<path d="{run}" fill="none" stroke="{fill.accent}" stroke-width="11"/></pattern>'
        if fill.pattern == "stripe"
        else ""
    )
    roll = (
        '<linearGradient id="roll-light" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#000000" stop-opacity=".12"/>'
        '<stop offset=".26" stop-color="#ffffff" stop-opacity=".42"/>'
        '<stop offset=".5" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity=".4"/></linearGradient>'
    )
    return parts.defs(cloth) + f"<defs>{roll}{slant}</defs>"


def _cut(d: str, fill: Fill, cloth: str, round_: bool = False, width: float = 2.6) -> list[str]:
    """A piece in the record's cloth, a stripe on the slant."""
    own = parts.piece(d, fill.base, fill.base, cloth, round_, width)
    if fill.pattern == "stripe":
        own.insert(1, f'<path d="{d}" fill="url(#tie-stripe)"/>')
    return own


def _spiral(cx: float, cy: float, rx: float, ry: float, turns: float) -> str:
    """The edge of a rolled cloth, seen a little from the side."""
    n = int(turns * 22)
    points = []
    for i in range(n + 1):
        share, a = 1 - 0.86 * i / n, math.tau * turns * i / n + math.pi / 2
        points.append((cx + rx * share * math.cos(a), cy + ry * share * math.sin(a)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def _tie(paint: str, fill: Fill, cloth: str) -> list[str]:
    left, right, top, foot = 66.0, 292.0, 34.0, 190.0
    mid, tip = (left + right) / 2, 366.0
    square = cloth == "knit"
    if square:
        blade = f"M{left},150 L{left - 4},344 L{right + 4},344 L{right},150 Z"
    else:
        blade = f"M{left},150 L{left - 4},256 L{mid},{tip} L{right + 4},256 L{right},150 Z"
    bow, up, down = 36.0, 68.0, 156.0
    roll = f"M{left},{top} L{right},{top} C{right + bow},{top} {right + bow},{foot} {right},{foot} L{left},{foot} C{left - bow},{foot} {left - bow},{top} {left},{top} Z"
    end = f"M{right},{top} C{right + bow},{top} {right + bow},{foot} {right},{foot} C{right - bow},{foot} {right - bow},{top} {right},{top} Z"
    cy = (top + foot) / 2
    edge = _shade(fill.base, 0.3) if not parts.is_dark(fill.base) else _tint(fill.base, 0.3)
    out = [*_cut(blade, fill, cloth)]
    if square:
        out.append(_line(f"M{left - 3},330 L{right + 3},330", 1.6, "", seam(fill.base)))
    else:
        inner = f"M{left + 4},250 L{mid},{tip - 14} L{right - 4},250"
        out += [
            _line(inner, 1.2, ' stroke-opacity=".5"', seam(fill.base)),
            _dim(f"M{mid},{tip} L{right + 4},256 L{right},{foot} L{mid},{foot} Z", 0.09),
        ]
    return [
        *out,
        _dim(f"M{left - 2},{foot - 30} L{right + 2},{foot - 30} L{right + 3},{foot + 24} Q{mid},{foot + 10} {left - 3},{foot + 24} Z", 0.24),
        *_cut(roll, fill, cloth),
        f'<path d="{roll}" fill="url(#roll-light)"/>',
        _path(end, _shade(fill.base, 0.36), 2.2),
        _line(_spiral(right, cy, 25, 73, 4.6), 5.6, "", edge),
        _line(_spiral(right, cy, 25, 73, 4.6), 1.4, ' stroke-opacity=".6"', _shade(fill.base, 0.7)),
        _highlight(f"M{left - 8},{up} L{right - 30},{up}", 9, 0.16),
        _dim(f"M{left - 24},{down} L{right - 22},{down} L{right - 12},{foot - 2} L{left},{foot - 2} Z", 0.08),
    ]  # fmt: skip


def _bow_tie(paint: str, fill: Fill, cloth: str) -> list[str]:
    line = seam(fill.base)
    ring = (
        "M200,300 C60,300 74,34 200,34 C326,34 340,300 200,300 Z "
        "M200,266 C282,266 284,78 200,78 C116,78 118,266 200,266 Z"
    )
    rim = "M136,214 C120,170 122,82 200,82 C278,82 280,170 264,214"
    under = "M196,262 L58,200 Q34,264 62,344 Z"
    wing = (
        "M182,244 Q124,186 44,146 Q23,140 26,168 Q38,254 26,338 Q23,365 44,360 Q124,336 182,288 Z"
    )
    folds = "M178,258 Q130,240 84,226 M178,266 Q124,264 70,268 M178,273 Q132,288 92,306"
    hollow = "M178,262 Q130,246 96,238 Q128,262 98,292 Q132,280 178,270 Z"
    out = [
        f'<path d="{ring}" fill="{fill.base}" fill-rule="evenodd" stroke="#2b3440" stroke-width="2.4"/>',
        f'<path d="{ring}" fill="url(#suit-{cloth})" fill-rule="evenodd"/>',
        _line(rim, 7, ' stroke-opacity=".28"', "#000000"),
        _highlight("M104,140 Q118,62 190,50", 6, 0.36),
        group("slide", *_slide(281, 104, 52)),
    ]
    for side in (0, 1):
        for d, own in ((under, 0), (wing, 1)):
            d = _mirror(d) if side else d
            out += _cut(d, fill, cloth)
            if not own:
                out.append(_dim(d, 0.24))
        flip = _mirror if side else str
        out += [
            _dim(flip(hollow), 0.16),
            _line(flip(folds), 1.6, ' stroke-opacity=".7"', line),
            _highlight(flip("M50,168 Q100,194 150,228"), 7, 0.3),
        ]
    knot = "M176,238 Q200,226 224,238 Q232,266 224,294 Q200,306 176,294 Q168,266 176,238 Z"
    return [
        *out,
        _dim("M170,240 Q200,232 234,244 Q242,270 232,300 Q200,314 172,300 Z", 0.24),
        *_cut(knot, fill, cloth, round_=True),
        _line("M188,236 Q183,266 188,297 M211,235 Q216,266 210,298", 1.4, ' stroke-opacity=".6"', line),
    ]  # fmt: skip


def _slide(cx: float, cy: float, turn: float) -> list[str]:
    """A metal slide across a band, turned ``turn`` degrees."""
    a = math.radians(turn)

    def box(w: float, h: float) -> str:
        corners = ((-w, -h), (w, -h), (w, h), (-w, h))
        pts = [(cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)) for u, v in corners]  # fmt: skip
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"

    return [_path(box(9, 25), METAL, 1.8), _path(box(4, 19), "#8d949c", 1.0), _path(box(1.4, 24), "#e8ebee", 1.0)]  # fmt: skip


def _ribbon(points: list[Point], half: float) -> str:
    """The outline of a strap ``2 * half`` wide along ``points``."""
    left, right = [], []
    for i, (x, y) in enumerate(points):
        (x0, y0), (x1, y1) = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        run = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / run * half, (x1 - x0) / run * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in [*left, *reversed(right)]) + " Z"


def _bend(x0: float, x1: float, y: float, up: bool) -> list[Point]:
    """The half turn a strap makes from the column ``x0`` to ``x1``."""
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    sign = -1 if up else 1
    return [(c - r * math.cos(math.pi * i / 12), y + sign * abs(r) * math.sin(math.pi * i / 12)) for i in range(13)]  # fmt: skip


#: Half the width of a strap, and the columns one front strap is laid in, from its clip inward.
STRAP = 20.0
COLUMNS = (52.0, 103.0, 153.0)


def _clip(x: float, y: float) -> list[str]:
    """A brace clip hung from a strap's end: its loop, its body and the lever that shuts it."""
    return [
        _path(f"M{x - 19},{y - 8} L{x + 19},{y - 8} L{x + 17},{y + 4} L{x - 17},{y + 4} Z", METAL, 1.6),
        _path(f"M{x - 15},{y + 4} L{x + 15},{y + 4} L{x + 18},{y + 36} Q{x},{y + 43} {x - 18},{y + 36} Z", METAL, 1.8),
        _path(f"M{x - 9},{y + 9} L{x + 9},{y + 9} L{x + 11},{y + 27} Q{x},{y + 32} {x - 11},{y + 27} Z", "#eef0f2", 1.2),
        _highlight(f"M{x - 6},{y + 12} L{x - 7},{y + 25}", 3, 0.9),
        _line(f"M{x - 14},{y + 36} L{x + 14},{y + 36}", 2, ' stroke-dasharray="3 2"', "#5b636b"),
    ]  # fmt: skip


def _braces(paint: str, fill: Fill, cloth: str) -> list[str]:
    a, b, c = COLUMNS
    foot, top, low = 312.0, 72.0, 316.0
    front = [
        (a, foot), *[(a, foot - (foot - top) * i / 6) for i in range(1, 6)],
        *_bend(a, b, top, True), *[(b, top + (low - top) * i / 6) for i in range(1, 6)],
        *_bend(b, c, low, False), *[(c, low - (low - 150) * i / 5) for i in range(1, 6)],
        (157, 126), (170, 104), (190, 84),
    ]  # fmt: skip
    line = seam(fill.base)
    out = []
    back = [(200.0, 90.0 + 37 * i) for i in range(7)]
    for run in (back, front, [(400 - x, y) for x, y in front]):
        d = _ribbon(run, STRAP)
        out += [_dim(_ribbon([(x + 3, y + 5) for x, y in run], STRAP), 0.16)]
        out += _cut(d, fill, cloth)
        spine = [("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(run)]
        out += [
            _line(" ".join(spine), STRAP * 1.5, ' stroke-opacity=".12"', line),
            _line(_ribbon(run, STRAP - 5), 1.1, ' stroke-dasharray="3 2.4" stroke-opacity=".8"', line),
            _highlight(_ribbon(run, 9).split(" Z")[0], 3, 0.16),
        ]  # fmt: skip
    for x in (a, 400 - a):
        out.append(group("slide", _path(f"M{x - 25},176 L{x + 25},176 L{x + 25},196 L{x - 25},196 Z", METAL, 1.8),
                         _path(f"M{x - 19},181 L{x + 19},181 L{x + 19},191 L{x - 19},191 Z", fill.base, 1.2),
                         _highlight(f"M{x - 22},179 L{x + 20},179", 2, 0.9)))  # fmt: skip
    patch = "M200,32 Q226,38 240,66 L222,112 Q200,136 178,112 L160,66 Q174,38 200,32 Z"
    out += [
        _path(patch, LEATHER, 2.4),
        _dim("M200,32 Q226,38 240,66 L222,112 Q210,128 200,128 Z", 0.2),
        _line("M200,40 Q220,45 232,67 L216,108 Q200,125 184,108 L168,67 Q180,45 200,40 Z", 1.3, ' stroke-dasharray="3 2.4"', "#e2c9a0"),
        _highlight("M174,62 Q182,48 196,44", 4, 0.4),
    ]  # fmt: skip
    clips = [part for x in (a, 200, 400 - a) for part in _clip(x, 316)]
    return [*out, group("clips", *clips)]


def _cummerbund(paint: str, fill: Fill, cloth: str) -> list[str]:
    line = seam(fill.base)
    inside = _shade(fill.base, 0.3) if not parts.is_dark(fill.base) else _tint(fill.base, 0.16)
    wing = "M26,214 C22,116 74,66 160,62 L160,100 C118,104 96,140 92,206 Z"
    strap = "M150,62 L250,62 L250,100 L150,100 Z"
    out = [*_cut(strap, fill, cloth)]
    for d in (wing, _mirror(wing)):
        out += [*parts.piece(d, inside, inside, cloth), _dim(d, 0.08)]
    out += [
        _line("M44,196 C46,126 90,82 156,76 M356,196 C354,126 310,82 244,76", 1.2, ' stroke-dasharray="4 3"', line),
        group("buckle", _path("M182,52 L226,52 L226,110 L182,110 Z", METAL, 2),
              _path("M190,61 L218,61 L218,101 L190,101 Z", _shade(fill.base, 0.4), 1.4),
              _path("M201,54 L207,54 L207,108 L201,108 Z", "#eef0f2", 1.0),
              _highlight("M186,56 L222,56", 2.4, 0.9)),
    ]  # fmt: skip
    n, top, deep = 5, 178.0, 33.0
    panel = f"M24,{top} Q200,{top - 40} 376,{top} L372,{top + n * deep} Q200,{top + n * deep + 34} 28,{top + n * deep} Z"
    shade = "M27,190 Q29,172 32,160 L101,150 Q94,166 93,186 Z"
    out += [_dim(shade, 0.3), _dim(_mirror(shade), 0.3)]
    out += _cut(panel, fill, cloth)
    for i in range(n):  # each pleat opens upward and lies over the next
        y, sag = top + i * deep, -40 + 74 * i / n
        edge = f"M{24 + i * 0.8:.1f},{y:.1f} Q200,{y + sag:.1f} {376 - i * 0.8:.1f},{y:.1f}"
        fold = f"{edge} L{375 - i:.1f},{y + 10:.1f} Q200,{y + sag + 11:.1f} {25 + i:.1f},{y + 10:.1f} Z"
        lit = f"M30,{y + 21:.1f} Q200,{y + sag + 21:.1f} 370,{y + 21:.1f}"
        out += [_line(edge, 2.0, "", line) if i else "", _dim(fold, 0.2), _highlight(lit, 6, 0.24)]
    ends = "M36,186 L40,336 M364,186 L360,336"
    return [group("pleats", *out), _line(ends, 1.4, ' stroke-dasharray="4 3"', line)]


def _pocket_square(paint: str, fill: Fill, cloth: str) -> list[str]:
    line = seam(fill.base)
    out: list[str] = []
    #: Each point, back to front: its lean in degrees, its length and half its width.
    for lean, long, half in ((-25, 296, 72), (24, 290, 72), (-9, 318, 74), (10, 288, 70)):
        a = math.radians(lean)

        def at(u: float, v: float, a: float = a, x: float = 200 + lean * 1.6) -> str:
            y = 346.0
            return f"{x + u * math.cos(a) + v * math.sin(a):.1f},{y + u * math.sin(a) - v * math.cos(a):.1f}"

        leaf = f"M{at(-30, 0)} L{at(-half, long * 0.62)} L{at(0, long)} L{at(half, long * 0.62)} L{at(30, 0)} Z"
        hem = f"M{at(-half + 9, long * 0.62)} L{at(0, long - 14)} L{at(half - 9, long * 0.62)}"
        out += [
            _dim(leaf, 0.2) if out else "",
            *_cut(leaf, fill, cloth),
            _dim(f"M{at(0, long)} L{at(half, long * 0.62)} L{at(34, 0)} L{at(4, 0)} Z", 0.15),
            _line(hem, 5, ' stroke-opacity=".3"', line),
            _line(hem, 1.2, ' stroke-dasharray="5 3"', line),
            _line(f"M{at(0, long - 20)} Q{at(6, long * 0.5)} {at(2, 60)}", 1.4, ' stroke-opacity=".55"', line),
            _highlight(f"M{at(-half * 0.55, long * 0.68)} Q{at(-half * 0.5, long * 0.4)} {at(-20, 90)}", 7, 0.3),
        ]  # fmt: skip
    for d in (
        "M322,236 L312,358 Q240,366 150,361 L196,312 Z",
        "M78,236 L88,358 Q170,367 262,362 L216,308 Z",
    ):
        run = "M314,250 L200,320" if d.startswith("M322") else "M86,250 L212,316"
        lit = "M300,268 L294,340" if d.startswith("M322") else "M100,268 L108,342"
        out += [
            _dim(
                d.replace(",236 ", ",228 ").replace(",312 ", ",302 ").replace(",308 ", ",298 "), 0.2
            ),
            *_cut(d, fill, cloth),
            _line(run, 1.2, ' stroke-dasharray="5 3"', line),
            _highlight(lit, 7, 0.24),
        ]
    return out


DRAWN = {"tie": _tie, "bow_tie": _bow_tie, "braces": _braces, "cummerbund": _cummerbund,
         "pocket_square": _pocket_square}  # fmt: skip


def formal_accessory(
    paint: str, fill: Fill, label: str | None, item: str = "tie", cloth: str = "silk"
) -> list[str]:
    item = item if item in DRAWN else "tie"
    own = DRAWN[item](paint, fill, cloth)
    return [_defs(fill, cloth), ellipse(200, 364, 110, 8), group(f"item-{item}", *own)]


SHAPES = {"formal_accessory": formal_accessory}
register(SHAPES)
