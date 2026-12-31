"""Chilled ready meals in their tray, each showing its own dish (gen#1195).

A meal that carries a label is in a card sleeve, in the color of its record, that leaves the dish
in view above it; one with no label shows the whole dish. A dish holds only what its record's
ingredients name, so no curry lies on rice."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math
import random
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    BLACK,
    WELL,
    at,
    box,
    card,
    curve,
    film,
    lump,
    over,
    pebble,
    scatter,
    specks,
    stage,
    sunk,
    tray,
)

#: Where the middle of a piece of food may lie, clear of the well's sides.
BED = (76.0, 90.0, 324.0, 274.0)


def _sauce(rng: random.Random, color: str) -> list[str]:
    """A pool of sauce to the sides of the well: lighter ripples, darker hollows."""
    out = [_path(box(*WELL, 20), color, 0), over(box(*WELL, 20), "fall")]
    for x, y in scatter(rng, 16, BED, 44):
        d = pebble(rng, x, y, rng.uniform(16, 26), rng.uniform(8, 13), rng.uniform(-30, 30))
        out.append(_lit(d, 0.16) if rng.random() < 0.6 else _dim(d, 0.12))
    return out


def _chunks(rng: random.Random, n: int, color: str, size: float, gap: float) -> list[str]:
    """Chunks of cooked meat, each half under the sauce."""
    out = []
    for x, y in scatter(rng, n, (WELL[0] + 34, WELL[1] + 28, WELL[2] - 34, WELL[3] - 28), gap):
        d = pebble(rng, x, y, size * rng.uniform(0.95, 1.25), size * rng.uniform(0.7, 0.9), rng.uniform(-50, 50), 0.2)
        out += [*lump(d, color, 1.6, 5), _highlight(f"M{x - size * 0.5:.1f},{y - size * 0.2:.1f} Q{x - size * 0.2:.1f},{y - size * 0.55:.1f} {x + size * 0.3:.1f},{y - size * 0.45:.1f}", 3, 0.5)]
    return out


def _curls(rng: random.Random, n: int, color: str, width: float, reach: float, bow: float, gap: float) -> list[str]:
    """Strips of vegetable, bean pods or tubes of pasta: ``n`` short bent strokes with an edge."""
    d = []
    for x, y in scatter(rng, n, BED, gap):
        a, b = rng.uniform(0, math.pi), rng.choice((-1, 1)) * bow
        (ax, ay), (bx, by), (cx, cy) = at([(-reach, 0), (0, b), (reach, 0)], x, y, 1, math.degrees(a))
        d.append(f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}")
    run = " ".join(d)
    return [_line(run, width + 2.8, stroke=_shade(color, 0.45)), _line(run, width, stroke=color), f'<g transform="translate(-1 -1.6)">{_highlight(run, width * 0.26, 0.55)}</g>']


def _bits(rng: random.Random, n: int, color: str, rx: float, ry: float, gap: float) -> list[str]:
    """Beans, peas, corn: ``n`` small ovals of one color."""
    out = []
    for x, y in scatter(rng, n, BED, gap):
        d = pebble(rng, x, y, rx, ry, rng.uniform(-80, 80), 0.06)
        out += [_path(d, color, 1.2, stroke=_shade(color, 0.42)), over(d, "lump")]
    return out


def _tikka(rng: random.Random, color: str) -> list[str]:
    cream = "M96,132 Q150,84 212,122 Q270,156 306,112 M110,226 Q176,186 236,222 Q276,246 316,214"
    return [*_sauce(rng, color), *_chunks(rng, 13, _mix(color, "#b5562a", 0.5), 23, 50), _line(cream, 7, ' stroke-opacity=".85"', "#fbeedb"), specks(rng, 40, WELL, "#a03a1c", 3)]


def _lasagne(rng: random.Random, color: str) -> list[str]:
    """The baked top: a crust of cheese, browned in patches, in waves over the sheets of pasta,
    with the meat sauce showing at the edges."""
    out = [_path(box(*WELL, 20), color, 0), *_bits(rng, 26, _shade(color, 0.25), 9, 7, 22)]
    crust = [(66, 84), (140, 76), (214, 84), (300, 76), (336, 92), (330, 150), (338, 214), (330, 280), (250, 288), (160, 280), (72, 288), (62, 220), (70, 150)]
    top = curve([(float(x), float(y)) for x, y in crust])
    out += [*lump(top, "#f0c368", 2, 5), over(top, "side")]
    for i in range(3):
        row = 116 + i * 58
        ridge = f"M72,{row} Q104,{row - 14} 136,{row} T200,{row} T264,{row} T328,{row}"
        out += [_line(ridge, 7, ' stroke-opacity=".5"', "#c98a2e"), f'<g transform="translate(0 -6)">{_highlight(ridge, 5, 0.5)}</g>']
    for x, y in scatter(rng, 26, BED, 30):
        r = rng.uniform(7, 16)
        d = pebble(rng, x, y, r, r * 0.66, rng.uniform(-40, 40), 0.25)
        out.append(_path(d, rng.choice(("#a85a1e", "#c47a2a", "#8a4216")), 0, ' fill-opacity=".62"'))
    return [*out, *_bits(rng, 7, color, 8, 6, 60), specks(rng, 34, (84, 90, 318, 270), "#4f6a2a", 4)]


def _macaroni(rng: random.Random, color: str) -> list[str]:
    out = _sauce(rng, _mix(color, "#fff1c4", 0.35))
    for tone in (_shade(color, 0.08), _mix(color, "#fff1c4", 0.4), _mix(color, "#fff1c4", 0.62)):
        out += _curls(rng, 44, tone, 12, 13, 17, 21)
    return [*out, specks(rng, 46, WELL, "#c47a2a", 5)]


def _green_curry(rng: random.Random, color: str, vegetables: bool = True) -> list[str]:
    out = [*_sauce(rng, _mix(color, "#f2f0c8", 0.3)), *_chunks(rng, 11, "#f0dcb8", 23, 54)]
    if vegetables:
        out += [*_curls(rng, 12, "#3f7d2c", 8, 24, 6, 40), *_curls(rng, 9, "#efe0a4", 9, 15, 3, 48)]
    for x, y, turn in ((112, 116, -30), (262, 108, 24), (196, 190, -12), (300, 206, 40)):
        leaf = curve(at([(-26, 0), (-10, -12), (10, -11), (28, 0), (10, 11), (-10, 12)], x, y, 1.15, turn))
        (ax, ay), (bx, by) = at([(-22, 0), (24, 0)], x, y, 1.15, turn)
        out += [*lump(leaf, "#2f6b2e", 1.6), _highlight(f"M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}", 1.6, 0.5)]
    cream = "M92,166 Q140,140 186,160 M226,236 Q270,216 312,244"
    return [*out, _line(cream, 5, ' stroke-opacity=".8"', "#fdfbea")]


def _plain_green_curry(rng: random.Random, color: str) -> list[str]:
    """The curry whose record names chicken, coconut milk and lime leaf, and no vegetables."""
    return _green_curry(rng, _mix(color, "#a9c46a", 0.45), vegetables=False)


def _lemon_chicken(rng: random.Random, color: str) -> list[str]:
    glaze = _mix(color, "#e0a01c", 0.35)
    out = [*_sauce(rng, glaze), *_chunks(rng, 14, "#d99a45", 25, 48)]
    return [*out, *_curls(rng, 26, "#fbe04a", 3.2, 9, 8, 26), _highlight("M84,206 Q130,186 176,204 M222,120 Q270,100 318,126", 5, 0.45)]


def _chilli(rng: random.Random, color: str) -> list[str]:
    return [
        *_sauce(rng, _shade(color, 0.12)),
        *_curls(rng, 16, "#e2452c", 8, 14, 6, 38),
        *_bits(rng, 40, "#6b1f1c", 14, 8.5, 26),
        *_bits(rng, 38, "#f2c230", 6.5, 5, 22),
        *_curls(rng, 12, "#f3dcc0", 3.6, 9, 8, 40),
    ]  # fmt: skip


def _casserole(rng: random.Random, color: str) -> list[str]:
    out = [*_sauce(rng, _mix(color, "#4a1c14", 0.72)), *_chunks(rng, 12, "#7a4128", 25, 52)]
    for x, y in scatter(rng, 9, BED, 62):
        ring = pebble(rng, x, y, 14, 12, 0, 0.03)
        out += [*lump(ring, "#e8812a", 1.4), _line(pebble(rng, x, y, 7, 6, 0, 0.03), 1.4, ' stroke-opacity=".6"', "#b85a14")]
    return [*out, *_bits(rng, 10, "#e9c9b4", 12, 10, 54), specks(rng, 30, WELL, "#2a0f0a", 3)]


def _dhal(rng: random.Random, color: str) -> list[str]:
    base = _mix(color, "#d9962a", 0.3)
    out = [*_sauce(rng, base), *_bits(rng, 90, _mix(base, "#b8701c", 0.35), 5.5, 4.5, 14)]
    swirl = "M110,190 Q130,120 200,130 Q276,142 262,196 Q246,240 196,226 Q160,212 182,182 Q202,166 220,184"
    return [*out, *_bits(rng, 26, "#f0d49a", 11, 10, 36), _line(swirl, 7, ' stroke-opacity=".85"', "#fdf8ea")]


def _sleeve(color: str, label: str, trim: str) -> list[str]:
    """The card sleeve round the foot of the tray, with the label on it."""
    d = box(30, 206, 370, 338, 8)
    return [
        _dim(box(34, 198, 366, 214, 6), 0.34),
        _path(d, color),
        over(d, "side"),
        over(d, "fall"),
        _highlight("M40,212 L360,212", 2.4, 0.7),
        _line("M36,322 L364,322", 1.4, ' stroke-opacity=".5"'),
        *card(74, 236, 252, 76, label, 44, trim),
    ]


def meal(paint: str, fill: Fill, label: str | None, trim: str = BLACK, *, dish: Callable[[random.Random, str], list[str]]) -> list[str]:
    """One ready meal: its dish in a black tray under film, in a sleeve where it has a label."""
    return [
        *stage(338, 154),
        *tray(BLACK, BLACK),
        *dish(random.Random(dish.__name__), fill.base),
        sunk(),
        *film(),
        *(_sleeve(paint, label, trim) if label else []),
    ]


Dish = Callable[[random.Random, str], list[str]]
DISHES: dict[str, Dish] = {
    "tikka": _tikka,
    "lasagne": _lasagne,
    "macaroni": _macaroni,
    "green curry": _green_curry,
    "plain green curry": _plain_green_curry,
    "lemon chicken": _lemon_chicken,
    "chilli": _chilli,
    "casserole": _casserole,
    "dhal": _dhal,
}
DRAWINGS = {name: functools.partial(meal, dish=dish) for name, dish in DISHES.items()}
