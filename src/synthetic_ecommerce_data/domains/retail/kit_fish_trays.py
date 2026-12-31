"""Trays of fish, each its own (gen#1195): salmon fillets, cod loins, smoked mackerel, haddock in
lemon and pepper, and baked cod fillets. :mod:`tray_looks` says which product gets which."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random
from collections.abc import Sequence

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _lit
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    Point,
    at,
    curve,
    lump,
    over,
    packed,
    pebble,
    specks,
)

TRAY = "#2d4a63"
ICE = "#c9dbe4"
SKIN = "#5b6670"
Spot = tuple[float, float, float, float]


def _bend(pts: Sequence[Point], spot: Spot) -> str:
    (ax, ay), (bx, by), (cx, cy) = at(pts, *spot)
    return f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}"


#: A salmon fillet portion about (0, 0): thick at the top, thin at the belly.
PORTION = [(-62, -66), (0, -76), (58, -68), (70, -20), (66, 40), (54, 76), (-4, 84), (-58, 74), (-70, 26), (-72, -30)]


def salmon(paint: str, fill: Fill, label: str | None, trim: str = TRAY) -> list[str]:
    """Salmon fillets: two coral portions, the white lines of fat in chevrons, the skin at one edge."""
    food = []
    for spot in ((126, 168, 1.06, -4), (274, 168, 1.06, 5)):
        x, y, scale, turn = spot
        d = curve(at(PORTION, *spot))
        fat = " ".join(_bend([(-58, t + 14), (0, t - 16), (60, t + 12)], spot) for t in range(-42, 64, 17))
        food += [
            f'<g transform="translate(0 9)">{_path(d, SKIN, 1.8, stroke=_shade(SKIN, 0.5))}</g>',
            *lump(d, paint, 2, 5),
            _line(fat, 4.6, ' stroke-opacity=".8"', _mix(fill.base, "#fff2e6", 0.72)),
            _line(_bend([(0, -72), (5, 0), (0, 80)], spot), 2.2, ' stroke-opacity=".5"', _shade(fill.base, 0.35)),
            _lit(curve(at(PORTION, x - 12, y - 16, scale * 0.5, turn)), 0.18),
            _highlight(_bend([(-46, -56), (0, -68), (44, -58)], spot), 5, 0.6),
        ]
    return packed(TRAY, ICE, food, label, trim)


#: A cod loin about (0, 0): a thick, square-cut block from the back of the fish.
LOIN = [(-122, -34), (-60, -48), (30, -46), (116, -34), (128, 0), (118, 36), (40, 46), (-50, 44), (-120, 34), (-130, 0)]


def _flakes(spot: Spot, wide: float, n: int, color: str) -> list[str]:
    """The curved lines between the flakes of white fish."""
    step = 2 * wide / (n - 1)
    d = " ".join(_bend([(-wide + i * step - 10, -30), (-wide + i * step + 12, 0), (-wide + i * step - 8, 28)], spot) for i in range(n))
    return [_line(d, 2.4, ' stroke-opacity=".5"', _shade(color, 0.3)), f'<g transform="translate(3 0)">{_highlight(d, 2, 0.7)}</g>']


def loins(paint: str, fill: Fill, label: str | None, trim: str = TRAY) -> list[str]:
    """Cod loins: two thick white blocks of large flakes, their cut sides showing."""
    food = []
    for spot in ((198, 116, 1.02, -3), (202, 212, 1.02, 3)):
        x, y, scale, turn = spot
        d = curve(at(LOIN, *spot))
        side = curve(at(LOIN, x, y + 15, scale, turn))
        food += [*lump(side, _shade(fill.base, 0.2), 2, 6), _path(d, paint, 1.8, stroke=_shade(fill.base, 0.36)), over(d, "lump"), *_flakes(spot, 88, 7, fill.base), _highlight(_bend([(-96, -32), (-30, -42), (50, -39)], spot), 4.5, 0.9)]
    return packed(TRAY, "#7f9db0", food, label, trim)


#: A mackerel fillet about (0, 0): long, pointed at the tail (the right).
MACKEREL = [(-136, -14), (-116, -38), (-50, -46), (30, -36), (96, -16), (138, -6), (140, 8), (96, 16), (30, 34), (-50, 44), (-116, 36), (-136, 14)]


def mackerel(paint: str, fill: Fill, label: str | None, trim: str = TRAY) -> list[str]:
    """Smoked mackerel: two whole fillets, skin up, barred blue-black along the back over a smoked
    golden belly."""
    food = []
    back = _mix(fill.base, "#27323c", 0.8)
    for spot in ((198, 116, 1.0, 5), (202, 208, 1.0, 175)):
        x, y, scale, turn = spot
        d = curve(at(MACKEREL, *spot))
        ridge = curve(at([(-126, -14), (-112, -33), (-50, -41), (30, -32), (96, -13), (128, -4), (90, -2), (30, -4), (-50, -6), (-112, -2)], *spot))
        bars = " ".join(_bend([(t, -36 + abs(t) * 0.14), (t + 9, -22), (t - 3, 2)], spot) for t in range(-108, 90, 15))
        food += [
            *lump(d, paint, 2, 6),
            _path(ridge, back, 0.8, ' fill-opacity=".72"', _shade(back, 0.3)),
            _line(bars, 5, ' stroke-opacity=".85"', "#1b242c"),
            _line(_bend([(-122, 6), (0, 4), (124, 2)], spot), 2, ' stroke-opacity=".6"', _shade(fill.base, 0.4)),
            _line(" ".join(_bend([(t, 10), (t + 6, 18), (t, 26 - abs(t) * 0.1)], spot) for t in range(-104, 60, 17)), 1.8, ' stroke-opacity=".45"', _shade(fill.base, 0.35)),
            _highlight(_bend([(-104, 16), (-20, 26), (70, 14)], spot), 4, 0.5),
            _highlight(_bend([(-104, -26), (-30, -35), (40, -25)], spot), 3, 0.45),
        ]
    return packed("#c9b27a", "#9a7f45", food, label, trim)


#: A white fish fillet about (0, 0): broad at the shoulder, thin at the tail.
FILLET = [(-124, -24), (-96, -46), (-30, -52), (40, -40), (104, -24), (130, -8), (128, 14), (80, 26), (10, 40), (-60, 48), (-114, 36), (-132, 6)]


def _zest(rng: random.Random, spot: Spot, n: int) -> str:
    """Curls of lemon zest on a fillet."""
    d = []
    for _ in range(n):
        x, y = rng.uniform(-92, 84), rng.uniform(-24, 22)
        d.append(_bend([(x - 7, y), (x, y - rng.uniform(4, 9)), (x + 7, y + 2)], spot))
    return _line(" ".join(d), 3.2, stroke="#e8b81c")


def haddock(paint: str, fill: Fill, label: str | None, trim: str = TRAY) -> list[str]:
    """Haddock in lemon and pepper: two fillets glazed yellow, with cracked pepper and zest."""
    flesh = _mix(fill.base, "#fdf8ee", 0.76)
    food = []
    for i, spot in enumerate(((198, 118, 1.02, -4), (200, 212, 1.02, 176))):
        x, y, _, _ = spot
        d = curve(at(FILLET, *spot))
        food += [
            *lump(d, flesh, 2, 6),
            _path(curve(at(FILLET, x, y, 0.8, spot[3])), paint, 0, ' fill-opacity=".3"'),
            *_flakes(spot, 82, 6, flesh),
            specks(random.Random(i), 70, (x - 104, y - 28, x + 104, y + 28), "#2f2a24", 3.4),
            specks(random.Random(i + 3), 34, (x - 104, y - 28, x + 104, y + 28), "#7a6a50", 2.6),
            _zest(random.Random(i + 7), spot, 12),
        ]
    return packed(TRAY, ICE, food, label, trim)


def baked_cod(paint: str, fill: Fill, label: str | None, trim: str = TRAY) -> list[str]:
    """Baked cod fillets: white flakes, browned here and there, with parsley and lemon zest."""
    flesh, brown = _mix(fill.base, "#f0dcb4", 0.5), "#c98a3c"
    food = []
    for i, spot in enumerate(((198, 126, 1.06, -4), (200, 234, 1.06, 176))):
        x, y, _, turn = spot
        rng = random.Random(i)
        food += [
            *lump(curve(at(FILLET, *spot)), flesh, 2, 6),
            _path(curve(at(FILLET, x, y - 3, 0.86, turn)), paint, 0, ' fill-opacity=".6"'),
            *_flakes(spot, 90, 9, "#e8d3ac"),
        ]
        for px, py in ((-104, -16), (-76, 30), (-34, -40), (6, 30), (44, -28), (92, -14), (78, 14), (-10, -8)):
            (qx, qy), = at([(px, py)], *spot)
            food.append(_path(pebble(rng, qx, qy, 15, 6, turn + rng.uniform(-20, 20), 0.25), brown, 0, ' fill-opacity=".42"'))
        food += [specks(rng, 34, (x - 100, y - 30, x + 100, y + 30), "#4f8a34", 4.4), _zest(random.Random(i + 7), spot, 10)]
    return packed("#cfd3d6", "#8d959a", food, label, trim)


DRAWINGS = {
    "salmon": salmon,
    "cod loins": loins,
    "mackerel": mackerel,
    "haddock": haddock,
    "baked cod": baked_cod,
}
