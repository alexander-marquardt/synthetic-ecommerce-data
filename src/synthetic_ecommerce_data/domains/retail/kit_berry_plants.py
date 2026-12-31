"""Strawberry plants as a nursery sells them (gen#1197): young plants in pots, plug plants in their
tray, bare-root runners tied in a bundle, a planted hanging basket and a planted tower. Each plant
its record counts is one ``class="plant"`` group. See :mod:`treat_tool_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail import kit_treat_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

POT = "#b5623c"
TRAY = "#3d4247"
ROOT = "#9a7048"
TWINE = "#cda868"
COIR = "#8f6b45"
CHAIN = "#aeb4ba"
#: The plants of a pack whose title states no count.
UNCOUNTED = "4"


def _hung(x: float, y: float, scale: float, color: str, turn: float = 0) -> list[str]:
    """A berry hanging at (x, y) from its stalk."""
    return [
        _line(
            f"M{x * 0.3:.1f},{y - 44:.1f} Q{x * 0.9:.1f},{y - 52:.1f} {x:.1f},{y - 40 * scale:.1f}",
            2.6,
            "",
            _shade(parts.LEAF, 0.2),
        ),
        parts.at(x, y, scale, turn, parts.berry(color)),
    ]


def _potted(color: str) -> list[str]:
    """A young plant in its 9 cm pot, standing on the origin: about 135 wide, 155 tall."""
    pot = "M-40,-62 L40,-62 L30,-3 Q29,0 26,0 L-26,0 Q-29,0 -30,-3 Z"
    rim = pouch.box(-44, -74, 44, -58, 4)
    return [
        *parts.shaded(pot, POT, 2.2),
        _dim("M-40,-58 L40,-58 L38,-50 L-38,-50 Z", 0.26),
        *parts.shaded(rim, _tint(POT, 0.12), 2.2),
        _path(parts.ellipse(0, -73, 38, 7), parts.SOIL, 1.6),
        parts.at(0, -72, 1.0, 0, parts.crown(74, 7)),
        *_hung(-24, -54, 0.46, color, 8),
        *_hung(20, -48, 0.5, color, -6),
        parts.at(4, -92, 0.8, 0, parts.flower()),
    ]


def _named(variety: str, y: float) -> list[str]:
    """The grower's label with the plants' variety on it, its top at ``y``; nothing for a plant
    whose variety is not stated."""
    if not variety:
        return []
    return [parts.tag(118, y, 164, 28, [_word(variety, 200, y + 14, 150, 17)])]


def _picture_card(color: str, variety: str) -> str:
    """The grower's card at the front of plants sold without fruit: the berry in the record's own
    red, over the name of the variety."""
    ripe = parts.berry(color)
    printed = [
        parts.at(172, 308, 0.5, -12, ripe),
        parts.at(228, 308, 0.5, 12, ripe),
        parts.at(200, 312, 0.5, 0, ripe),
    ]
    if variety:
        printed.append(_word(variety, 200, 346, 136, 16))
    return parts.tag(126, 280, 148, 78, printed)


def _rows(n: int) -> list[int]:
    """How many plants stand in each row, back row first: two rows, or three from nine up. The
    rows nearest the front hold the plants left over."""
    deep = 3 if n >= 9 else 2
    return [n // deep + (1 if row >= deep - n % deep else 0) for row in range(deep)]


def berry_pots(
    paint: str, fill: Fill, label: str | None, count: str = UNCOUNTED, variety: str = ""
) -> list[str]:
    """A pack of young plants in pots, in rows, the nearer ones in front."""
    rows = _rows(int(count))
    size = min(344 / (1 + 0.66 * (max(rows) - 1)) / 136, 1.06)
    rise = min((326 - 156 * size) / (len(rows) - 1), 158 * size)
    foot = 358 - (326 - 156 * size - rise * (len(rows) - 1)) / 2
    potted = parts.Stamp(_potted(paint))
    out = [*parts.stage(foot, 165), potted.defs]
    for row, across in enumerate(rows):
        y = foot - rise * (len(rows) - 1 - row)
        pitch = min((344 - 136 * size) / max(1, across - 1), 164)
        out += [
            potted.at(200 + pitch * (i - (across - 1) / 2), y, size, cls="plant")
            for i in range(across)
        ]
    return [*out, *_named(variety, foot - 27)]


def berry_plugs(
    paint: str, fill: Fill, label: str | None, count: str = "9", variety: str = ""
) -> list[str]:
    """Plug plants, each a few leaves on a plug of compost, in the cells of a nursery tray."""
    rows = _rows(int(count))
    across, deep = max(rows), len(rows)
    out = [
        *parts.stage(360, 168),
        _path("M58,92 L342,92 L370,318 L30,318 Z", TRAY, 2.6),
        pouch.over("M58,92 L342,92 L370,318 L30,318 Z", "side"),
    ]
    plug = [
        _path(parts.ellipse(0, 0, 41, 19), "#23272b", 2),
        _path(parts.ellipse(0, -1, 34, 14), parts.SOIL, 1.4),
        _line(
            "M-22,-2 l.1,0 M-9,6 l.1,0 M8,-7 l.1,0 M20,3 l.1,0", 3.4, "", _tint(parts.SOIL, 0.45)
        ),
        parts.at(0, -2, 1.0, 0, parts.crown(70, 6)),
    ]
    stamp = parts.Stamp(plug)
    out.append(stamp.defs)
    for row, here in enumerate(rows):
        near = row / (deep - 1)
        y, half, size = 124 + 160 * near, 94 + 20 * near, (0.84 + 0.12 * near) * 3 / across
        out += [
            stamp.at(200 + half * (2 * i / (across - 1) - 1), y, size, cls="plant")
            for i in range(here)
        ]
    front = "M30,318 L370,318 L364,356 Q363,360 358,360 L42,360 Q37,360 36,356 Z"
    out += [
        *pouch.cloth(front, TRAY, 2.6),
        _highlight("M36,322 L364,322", 2.4, 0.5),
        _line("M112,328 L114,356 M288,328 L286,356", 2, ' stroke-opacity=".7"', "#000000"),
        _picture_card(paint, variety),
    ]
    return out


def _runner(i: int) -> list[str]:
    """A bare-root runner: leaves cut back above its crown at the origin, and its bared roots."""
    mop = (
        "M-9,6 C-14,34 -27,58 -25,84 L-15,96 L-8,88 L-1,102 L7,90 L15,98 L25,82 C26,58 14,34 9,6 Z"
    )
    out = [_path(mop, _shade(ROOT, 0.34), 1.6)]
    for k in range(9):
        x = -20 + 5 * k
        sway = 4 * math.sin(1.7 * k + i)
        long = 86 + 14 * math.cos(2.1 * k + i)
        d = f"M{x * 0.35:.1f},8 C{x + sway:.1f},34 {x * 1.3 - sway:.1f},58 {x * 1.25 + sway:.1f},{long:.1f}"
        out += [_line(d, 5.4), _line(d, 3.4, "", _tint(ROOT, 0.1 * (k % 3)))]
    knot = "M-12,-8 Q-17,8 -8,20 Q0,26 8,20 Q17,8 12,-8 Z"
    return [
        *out,
        *parts.rounded(knot, _shade(ROOT, 0.2), 1.8),
        parts.at(0, -6, 1.0, 0, parts.crown(30, 3, 1.1, 0.62)),
    ]


def berry_runners(
    paint: str, fill: Fill, label: str | None, count: str = "12", variety: str = ""
) -> list[str]:
    """Bare-root runners laid out in two rows, each row tied with twine, with the grower's card."""
    n = int(count)
    back = n // 2
    runners = [parts.Stamp(_runner(i)) for i in range(3)]
    out = [*parts.stage(360, 160), *[runner.defs for runner in runners]]
    for foot, here in ((110, back), (254, n - back)):
        pitch = 256 / max(1, here - 1)
        out += [
            runners[i % 3].at(72 + pitch * i, foot, 1.0, (i - (here - 1) / 2) * 1.6, "plant")
            for i in range(here)
        ]
        tie = f"M42,{foot + 34} Q200,{foot + 44} 358,{foot + 34}"
        out += [
            _line(tie, 11),
            _line(tie, 7.6, "", TWINE),
            _line(tie, 7.6, ' stroke-dasharray="2 5" stroke-opacity=".4"', "#5a3f1c"),
            _highlight(tie, 1.6, 0.5),
        ]
    return [*out, _picture_card(paint, variety)]


def _tuft(color: str, turn: float, berries: tuple[tuple[float, float], ...]) -> list[str]:
    """A plant of a basket or a tower: its crown leaning ``turn``, with berries hanging below it."""
    return [
        parts.at(0, 0, 1.0, turn, parts.crown(84, 8, 1.1, 0.8)),
        *[p for x, y in berries for p in _hung(x, y, 0.6, color, -x * 0.3)],
        parts.at(-6, -26, 0.95, 0, parts.flower()),
    ]


def berry_basket(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A 30 cm hanging basket on its chain, lined with coir, with five plants in it."""
    chains = ("M200,30 L46,226", "M200,30 L354,226", "M200,30 L200,170")
    bowl = "M44,226 L356,226 C352,312 280,352 200,352 C120,352 48,312 44,226 Z"
    wires = "M92,234 Q112,316 176,350 M146,236 Q158,316 190,351 M254,236 Q242,316 210,351 M308,234 Q288,316 224,350 M54,264 Q200,292 346,264 M78,304 Q200,330 322,304"
    out = [*parts.stage(356, 90)]
    for d in chains:
        out += [_line(d, 6.5), _line(d, 4, ' stroke-dasharray="7 4"', CHAIN)]
    out += [
        _line("M200,34 L200,14 Q200,0 188,3", 7),
        _line("M200,34 L200,14 Q200,0 188,3", 4, "", CHAIN),
        *parts.rounded(bowl, COIR, 2.8),
        _line(pouch.hatch(bowl, 62, 11), 2, ' stroke-opacity=".3"', _tint(COIR, 0.5)),
        _line(pouch.hatch(bowl, -50, 15), 2, ' stroke-opacity=".3"', "#000000"),
        _line(wires, 3.6),
        _line(wires, 1.8, "", CHAIN),
        _path(parts.ellipse(200, 214, 146, 26), _shade(parts.LEAF, 0.55), 1.6),
        _line("M40,226 L360,226", 9),
        _line("M40,226 L360,226", 5.6, "", _shade(CHAIN, 0.3)),
    ]
    plants = (
        (134, 170, 1.2, -14, ((-26, 40),)),
        (266, 170, 1.2, 14, ((26, 40),)),
        (98, 218, 1.12, -24, ((-20, 46), (22, 56))),
        (302, 218, 1.12, 24, ((20, 46), (-22, 56))),
        (200, 214, 1.4, 0, ((-34, 44), (4, 60), (38, 42))),
    )
    for x, y, scale, turn, berries in plants:
        out.append(parts.at(x, y, scale, 0, _tuft(paint, turn, berries), "plant"))
    return [*parts.fit(out, 0.94), *_named(variety, 326)]


def berry_tower(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """Three planters stacked into a tower, each narrower than the one below, three plants in each."""
    tiers = ((356, 160, 128, 84), (252, 132, 104, 76), (152, 104, 80, 70))
    out = parts.stage(360, 140)
    spots = [
        (-0.74, parts.Stamp(_tuft(paint, -34, ((-14, 42),)))),
        (0.74, parts.Stamp(_tuft(paint, 34, ((14, 42),)))),
        (0.0, parts.Stamp(_tuft(paint, 0, ((-16, 40), (18, 46))))),
    ]
    out += [tuft.defs for _, tuft in spots]
    bodies, tufts = [], []
    for tier, (foot, rim, base, tall) in enumerate(tiers):
        top = foot - tall
        wall = f"M{200 - rim},{top} L{200 + rim},{top} Q{200 + rim - 4},{foot - 22} {200 + base},{foot} L{200 - base},{foot} Q{200 - rim + 4},{foot - 22} {200 - rim},{top} Z"
        lobes = " ".join(
            f"M{200 + rim * t:.0f},{top + 16} Q{200 + rim * t * 0.96:.0f},{foot - 24} {200 + base * t:.0f},{foot - 3}"
            for t in (-0.36, 0.36)
        )
        bodies.append(
            "".join(
                [
                    _path(parts.ellipse(200, top - 6, rim - 12, 24), _shade(parts.LEAF, 0.55), 1.6),
                    *parts.shaded(wall, POT, 2.6),
                    _dim(
                        f"M{200 - rim},{top + 12} L{200 + rim},{top + 12} L{200 + rim - 2},{top + 24} L{200 - rim + 2},{top + 24} Z",
                        0.24,
                    ),
                    _line(lobes, 7, ' stroke-opacity=".22"', "#000000"),
                    _highlight(lobes.replace("M", "M", 1), 1.6, 0.35),
                    *parts.shaded(
                        pouch.box(200 - rim - 5, top - 4, 200 + rim + 5, top + 13, 6),
                        _tint(POT, 0.12),
                        2.4,
                    ),
                ]
            )
        )
        scale = 1.02 - 0.06 * tier
        tufts.append(
            "".join(tuft.at(200 + rim * t, top + 2, scale, cls="plant") for t, tuft in spots)
        )
    for body, plants in zip(bodies, tufts, strict=True):
        out += [body, plants]
    return [*parts.fit(out, 0.86), *_named(variety, 326)]


DRAWINGS = {
    "berry basket": berry_basket,
    "berry plugs": berry_plugs,
    "berry pots": berry_pots,
    "berry runners": berry_runners,
    "berry tower": berry_tower,
}
