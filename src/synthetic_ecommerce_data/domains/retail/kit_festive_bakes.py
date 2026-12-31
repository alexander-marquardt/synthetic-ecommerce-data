"""Festive bakes, each its own (gen#1195): a tall domed panettone in its paper case, with the
fruit or chocolate its name states, and a round Christmas pudding."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    BLACK,
    at,
    card,
    curve,
    lump,
    over,
    pebble,
    scatter,
    specks,
    stage,
)

CASE = "#6e4022"
GILT = "#d9b45a"
#: The bits baked into each panettone: their colors, and whether they are chips or strips of peel.
PEEL, LEMON, BERRY, CHOCOLATE = "#ee8a1e", "#f7dc3c", "#a81c34", "#3a2014"
BITS = {
    "cranberry panettone": ((PEEL, False), (BERRY, True)),
    "lemon panettone": ((PEEL, False), (LEMON, False)),
    "chocolate panettone": ((CHOCOLATE, True), (CHOCOLATE, True)),
}


def _bit(rng: random.Random, x: float, y: float, color: str, chip: bool) -> list[str]:
    """One berry or chip, or one strip of candied peel."""
    rx, ry = (rng.uniform(6, 9), rng.uniform(5, 6.5)) if chip else (rng.uniform(9, 13), 3.8)
    d = pebble(rng, x, y, rx, ry, rng.uniform(-60, 60), 0.1)
    return [_path(d, color, 1.2, stroke=_shade(color, 0.45)), over(d, "lump")]


def panettone(paint: str, fill: Fill, label: str | None, trim: str = BLACK, *, kind: str) -> list[str]:
    """A panettone: a tall browned loaf risen in a dome over its straight paper case, crossed with
    two cuts, with a gilt border round the case."""
    rng = random.Random(kind)
    crust = _mix(fill.base, "#7a3f16", 0.42)
    dome = "M64,176 C46,120 62,66 116,44 C152,30 248,30 284,44 C338,66 354,120 336,176 Q200,212 64,176 Z"
    case = "M66,166 Q200,204 334,166 L330,320 Q200,352 70,320 Z"
    out = [
        *stage(338, 136),
        _path(dome, crust, 2.2, stroke=_shade(crust, 0.5)),
        _path("M92,132 C86,86 128,54 200,52 C272,54 314,86 308,132 Q200,166 92,132 Z", paint, 0, ' fill-opacity=".5"'),
        over(dome, "lump"),
    ]
    for d in ("M200,38 Q191,78 200,130", "M100,88 Q152,102 200,84 Q250,102 302,86"):
        out += [_line(d, 13, ' stroke-opacity=".75"', _shade(crust, 0.28)), _line(d, 8, stroke=_tint(fill.base, 0.42))]
    for i, (x, y) in enumerate(scatter(rng, 26, (92, 62, 308, 158), 26)):
        out += _bit(rng, x, y, *BITS[kind][i % 2])
    scallops = " ".join(f"M{72 + i * 16:g},{sag(72 + i * 16) + 16:.1f} q8,13 16,{sag(88 + i * 16) - sag(72 + i * 16):.1f}" for i in range(16))
    return [
        *out,
        _highlight("M98,104 Q108,72 146,58", 8, 0.4),
        _dim("M66,164 Q200,202 334,164 L334,178 Q200,216 66,178 Z", 0.24),
        _path(case, CASE),
        over(case, "side"),
        over(case, "fall"),
        _line("M68,176 Q200,214 332,176 M71,308 Q200,340 329,308", 5, stroke=GILT),
        _line(scallops, 2.6, stroke=GILT),
        _highlight("M68,170 Q200,208 332,170", 2.2, 0.5),
        *card(90, 234, 220, 74, label, 44, trim),
    ]


def sag(x: float) -> float:
    """The height of the case's rim at ``x``: it curves toward the viewer."""
    return 185 - ((x - 200) / 134) ** 2 * 19


def _holly(x: float, y: float, turn: float) -> list[str]:
    """One holly leaf from its stalk at (x, y)."""
    pts = [(0, 0), (12, -13), (22, -8), (34, -17), (44, -9), (58, -12), (76, 0), (58, 12), (44, 9), (34, 17), (22, 8), (12, 13)]
    placed = at([(float(a), float(b)) for a, b in pts], x, y, 1.0, turn)
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in placed) + " Z"
    tip = placed[6]
    return [*lump(d, "#2f7a3c", 1.8), _highlight(f"M{x:g},{y:g} L{tip[0]:.1f},{tip[1]:.1f}", 1.8, 0.5)]


def pudding(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """A Christmas pudding turned out on a plate: a dark dome packed with vine fruit, glace cherries
    and orange peel, with a sprig of holly."""
    rng = random.Random("pudding")
    dome = "M46,268 C36,150 96,78 200,76 C304,78 364,150 354,268 Q350,312 200,316 Q50,312 46,268 Z"
    plate = "M28,290 A172,40 0 0 1 372,290 A172,48 0 0 1 28,290 Z"
    out = [
        *stage(338, 150),
        _path(plate, "#eef0f1"), over(plate, "side"),
        _path(dome, paint, 2.6, stroke=_shade(fill.base, 0.6)),
    ]  # fmt: skip
    for x, y in scatter(rng, 74, (66, 96, 334, 300), 20):
        a = math.hypot((x - 200) / 150, (y - 250) / 165)
        if a < 0.98:
            tone = rng.choice(("#20110a", "#2c160c", "#6b3c1e", "#7a4a26", "#35190f"))
            d = pebble(rng, x, y, rng.uniform(8, 12), rng.uniform(6, 8), rng.uniform(-60, 60), 0.2)
            out += [_path(d, tone, 1.2, stroke="#160b06"), over(d, "lump")]
    for x, y in ((106, 168), (170, 128), (246, 150), (308, 190), (142, 218), (222, 204), (84, 226), (282, 132)):
        d = pebble(rng, x, y, 13, 11, 0, 0.06)
        out += lump(d, "#c4162c", 1.4)
    for x, y, turn in ((134, 146, -30), (208, 168, 18), (276, 218, -40), (320, 226, 60), (112, 202, 30), (182, 222, -16), (238, 116, 10)):
        out += lump(curve(at([(-13, -4), (12, -6), (14, 4), (-11, 6)], x, y, 1.1, turn)), PEEL, 1.2)
    out += [
        over(dome, "lump"),
        _highlight("M82,172 Q100,118 158,98", 9, 0.35),
        specks(rng, 50, (90, 110, 310, 290), "#8a5a34", 3),
        *_holly(196, 84, 200), *_holly(204, 84, -22), *_holly(200, 80, -92 + 180 + 14),
    ]  # fmt: skip
    for x, y in ((190, 78), (210, 76), (200, 92)):
        out += lump(pebble(rng, x, y, 9, 9, 0, 0.02), "#d61f2c", 1.4, 3)
    return [*out, *card(84, 246, 232, 76, label, 44, trim)]


DRAWINGS = {
    **{kind: functools.partial(panettone, kind=kind) for kind in BITS},
    "christmas pudding": pudding,
}
