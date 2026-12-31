"""Potatoes, each kind its own, and the cup holder of a car (gen#1195)."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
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
    box,
    card,
    lump,
    over,
    pebble,
    specks,
    stage,
    sunk,
    tray,
)

#: Look -> its potatoes, back to front (x, y, half-length, half-width, turn), and how far the skin
#: is from the record's color to an earthy tan. Four jacket potatoes are the count of the record.
POTATOES: dict[str, tuple[tuple[tuple[float, float, float, float, float], ...], float]] = {
    "jacket potatoes": (
        ((126, 124, 68, 46, -8), (274, 122, 70, 46, 10), (124, 224, 70, 48, 6), (272, 224, 70, 48, -8)), 0.46),
    "baking potatoes": (
        ((200, 116, 92, 46, 3), (134, 214, 78, 52, 62), (262, 214, 84, 50, -24)), 0.6),
    "new potatoes": (
        tuple((80 + (i % 7) * 40 + (i // 7 % 2) * 6, 92 + i // 7 * 36, 21 + i * 5 % 4, 17 + i * 3 % 3, i * 47 % 90 - 45) for i in range(42)), 0.12),
    "maris pipers": (
        ((92, 104, 38, 29, 20), (168, 100, 42, 30, -10), (246, 102, 40, 29, 12), (314, 108, 33, 27, -60),
         (112, 164, 42, 31, -14), (196, 162, 41, 31, 16), (282, 166, 43, 31, -8),
         (92, 232, 38, 32, 30), (170, 232, 42, 32, -6), (250, 234, 41, 31, 12), (314, 232, 32, 30, 50)), 0.74),
}  # fmt: skip


def potatoes(paint: str, fill: Fill, label: str | None, trim: str = BLACK, *, kind: str) -> list[str]:
    """Potatoes of one ``kind`` in an open tray, with eyes and earth on their skins."""
    spots, tan = POTATOES[kind]
    rng = random.Random(kind)
    skin = _mix(fill.base, "#d3a763", tan)
    food = []
    for x, y, rx, ry, turn in spots:
        d = pebble(rng, x, y, rx, ry, turn, 0.07)
        food += [*lump(d, _mix(skin, "#8a6236", rng.uniform(0, 0.16)), 1.8, 6)]
        reach = min(rx, ry) * 0.62
        area = (x - reach, y - reach, x + reach, y + reach)
        food += [specks(rng, int(rx / 9), area, _shade(skin, 0.45), 3.2), specks(rng, int(rx / 4), area, _shade(skin, 0.22), 2), _highlight(f"M{x - reach:.1f},{y - ry * 0.35:.1f} Q{x - reach * 0.4:.1f},{y - ry * 0.72:.1f} {x + reach * 0.3:.1f},{y - ry * 0.7:.1f}", 3.6, 0.4)]
    return [*stage(336, 150), *tray(BLACK, "#24262a"), *food, sunk(), *card(138, 250, 206, 62, label, 40, trim)]


def _oval(x: float, y: float, rx: float, ry: float) -> str:
    return f"M{x - rx:g},{y:g} A{rx:g},{ry:g} 0 1 1 {x + rx:g},{y:g} A{rx:g},{ry:g} 0 1 1 {x - rx:g},{y:g} Z"


def _bucket(x: float, paint: str, color: str) -> list[str]:
    """The round bucket a cup stands in, below the plate: tapered, ribbed, on a rubber foot."""
    d = f"M{x - 70:g},190 L{x + 70:g},190 L{x + 56:g},322 A56,15 0 0 1 {x - 56:g},322 Z"
    foot = f"M{x - 57:g},312 A57,15 0 0 0 {x + 57:g},312 L{x + 55:g},326 A55,14 0 0 1 {x - 55:g},326 Z"
    ribs = " ".join(f"M{x + t:g},{246 - abs(t) * 0.1:g} L{x + t * 0.86:g},{312 - abs(t) * 0.1:g}" for t in (-46, -24, 0, 24, 46))
    return [
        _path(d, paint), over(d, "side"), over(d, "fall"),
        _line(ribs, 4, ' stroke-opacity=".4"', _shade(color, 0.5)),
        f'<g transform="translate(2.6 0)">{_highlight(ribs, 1.8, 0.4)}</g>',
        _path(foot, "#24262a", 2),
    ]  # fmt: skip


def _cup_well(x: float, y: float, color: str) -> list[str]:
    """The mouth of a bucket: its raised lip, the far wall inside it, its floor, and the rubber
    fins that grip a cup."""
    lip, hole, floor = _oval(x, y, 78, 50), _oval(x, y + 3, 66, 40), _oval(x, y + 20, 48, 20)
    fins = [
        _path(f"M{x + dx - 8:g},{y + dy:g} L{x + dx + 8:g},{y + dy:g} L{x + dx * 0.7 + 4:g},{y + dy * 0.62 + 12:g} L{x + dx * 0.7 - 4:g},{y + dy * 0.62 + 12:g} Z", "#4a4f57", 1.2)
        for dx, dy in ((-46, -19), (0, -33), (46, -19))
    ]
    return [
        _path(lip, _tint(color, 0.16), 2.6), over(lip, "side"),
        _path(hole, _shade(color, 0.5), 2.2), over(hole, "side"),
        _path(floor, "#1d1f22", 1.6),
        *fins,
        _highlight(f"M{x - 67:g},{y - 14:g} Q{x - 48:g},{y - 42:g} {x - 4:g},{y - 45:g}", 3.6, 0.65),
    ]  # fmt: skip


def cup_holder(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An insert for a car's console: two round buckets for cups under one plate, and a pocket that
    stands behind them for a phone."""
    plate = "M34,172 Q34,112 92,108 L308,108 Q366,112 366,172 Q366,234 308,236 L92,236 Q34,234 34,172 Z"
    edge = "M34,172 L34,186 Q36,246 92,250 L308,250 Q364,246 366,186 L366,172 Q366,234 308,236 L92,236 Q34,234 34,172 Z"
    pocket = "M146,132 L138,52 Q137,40 150,40 L250,40 Q263,40 262,52 L254,132 Z"
    return [
        *stage(338, 142),
        _path(pocket, paint), over(pocket, "side"),
        _path(box(150, 47, 250, 66, 6), "#1b1d20", 1.8),
        _highlight("M151,76 L157,122", 3, 0.5),
        *_bucket(118, paint, fill.base), *_bucket(282, paint, fill.base),
        _path(edge, _shade(fill.base, 0.24)),
        _path(plate, paint), over(plate, "side"), over(plate, "fall"),
        _dim("M146,112 L254,112 L250,132 L150,132 Z", 0.16),
        *_cup_well(118, 172, fill.base), *_cup_well(282, 172, fill.base),
    ]  # fmt: skip


DRAWINGS = {kind: functools.partial(potatoes, kind=kind) for kind in POTATOES} | {"cup holder": cup_holder}
