"""The real Christmas trees: cut, pot-grown, tabletop and delivered with a stand (gen#1197).

A tree is built bough by bough (:func:`_conifer`), each bough a spray of needles over the dark of
the tree's middle, in the habit of its variety (:data:`HABITS`). It stands on what it is sold with
(:data:`DRAWINGS`): the pale fresh-cut foot of its trunk, the nursery pot it grew in, a pot wrapped
in jute, a stand, or a small clay-colored pot. None is decorated, because none is sold decorated.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math
import random
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_festive_parts import (
    JUTE,
    light,
    pot,
    ribbon_bow,
    turned,
    twine,
    washed,
)

BARK = "#6d5138"


class Habit(NamedTuple):
    """How a variety grows: its ``tiers`` of boughs, how far a bough's tip ``droop``s below its
    root (or rises, below 0) as a share of its length, how deep a bough is as a share of its
    length, the color its young tips turn ``toward`` and by how much."""

    tiers: int
    droop: float
    depth: float
    toward: str
    turn: float


HABITS = {
    "Nordmann Fir": Habit(10, 0.24, 0.3, "#8fbf6a", 0.3),
    "Fraser Fir": Habit(11, 0.02, 0.27, "#bcd3bd", 0.42),
    "Norway Spruce": Habit(13, 0.44, 0.24, "#9cc05a", 0.34),
    "Noble Fir": Habit(8, 0.06, 0.3, "#9fc3c0", 0.4),
    "Blue Spruce": Habit(11, 0.16, 0.28, "#b9d6dc", 0.55),
}


def _bough(x: float, y: float, tip_x: float, tip_y: float, deep: float, teeth: int) -> str:
    """A bough's outline: a spray from its root to its tip, its edges cut into needles."""
    dx, dy = tip_x - x, tip_y - y
    far = math.hypot(dx, dy) or 1
    nx, ny = -dy / far, dx / far
    sides: tuple[list[str], list[str]] = ([], [])
    for i in range(1, teeth + 1):
        t = i / (teeth + 1)
        half = deep / 2 * (1 - t) ** 0.6 * min(1, 0.45 + t * 2.4)
        for k, side in ((-1, sides[0]), (1, sides[1])):
            # a needle's point leans on toward the tip, and its foot sits back at the twig
            for at, w in ((t + 0.07, 1.0), (t + 0.045, 0.66)):
                side.append(f"{x + dx * at + nx * k * half * w:.0f},{y + dy * at + ny * k * half * w:.0f}")
    return f"M{x:.1f},{y:.1f} L{' L'.join(sides[0])} L{tip_x:.1f},{tip_y:.1f} L{' L'.join(reversed(sides[1]))} Z"


@functools.cache
def _conifer(cx: float, top: float, foot: float, half: float, base: str, variety: str) -> str:
    """A tree from its leader at ``top`` to its lowest boughs at ``foot``, ``half`` across there."""
    habit = HABITS[variety]
    rng = random.Random(f"{variety} {foot}")
    tall = foot - top
    tips = _mix(base, habit.toward, habit.turn)

    def reach(t: float) -> float:
        return half * (0.05 + 0.95 * math.pow(t, 0.7))

    left = [(cx - reach(i / 24) * (0.9 if i % 2 else 0.78), top + 12 + (tall - 26) * i / 24) for i in range(25)]
    dark = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in [*left, *[(2 * cx - x, y) for x, y in reversed(left)]]) + " Z"
    out = [_path(dark, base, 2.4), f'<path d="{dark}" fill="#0d1a12" fill-opacity=".5"/>']
    for tier in range(habit.tiers, 0, -1):
        t = tier / habit.tiers
        wide = reach(t)
        y = max(top + 14, top + tall * t - tall / habit.tiers * 0.75)
        boughs = 5 + round(4 * t)
        # the outer boughs first, so that those growing toward the eye lie over them
        order = sorted(range(boughs), key=lambda i: -abs(i - (boughs - 1) / 2))
        for i in order:
            u = -1 + 2 * i / (boughs - 1)
            length = wide * (0.86 + 0.14 * rng.random())
            root = (cx + u * wide * 0.16, y - tall * 0.02)
            fall = habit.droop * abs(u) * wide * 0.7 + (1 - abs(u)) * tall / habit.tiers * 1.25
            tip = (cx + u * length, min(foot, y + fall + 6 * rng.random()))
            deep = tall / habit.tiers * 1.12 * (0.8 + habit.depth) * min(1, 0.4 + 1.6 * t)
            lit = 0.5 - 0.5 * u - 0.25 * t
            tone = _tint(tips, 0.16) if lit > 0.55 else tips if lit > 0.28 else base if lit > -0.02 else _shade(base, 0.2)
            d = _bough(*root, *tip, deep, 4 + round(length / 22))
            out.append(_path(d, tone, 1.1, "", _shade(base, 0.6)))
            twig = f"M{root[0]:.1f},{root[1]:.1f} L{root[0] + (tip[0] - root[0]) * 0.88:.1f},{root[1] + (tip[1] - root[1]) * 0.88:.1f}"
            out.append(_line(twig, 1.3, ' stroke-opacity=".6"', _shade(base, 0.5) if lit > 0.28 else tips))
    leader = f"M{cx - 5:g},{top + 26:g} L{cx - 9:g},{top + 15:g} L{cx - 3:g},{top + 17:g} L{cx:g},{top:g} L{cx + 3:g},{top + 17:g} L{cx + 9:g},{top + 15:g} L{cx + 5:g},{top + 26:g} Z"
    return "".join([*out, _path(leader, tips, 1.4), washed(dark, "tree-light")])


def _tree(cx: float, top: float, foot: float, half: float, fill: Fill, variety: str) -> list[str]:
    return [light("tree-light", 0.16, 0.34), _conifer(cx, top, foot, half, fill.base, variety)]


def _trunk(cx: float, top: float, foot: float, half: float) -> list[str]:
    d = f"M{cx - half:g},{top:g} L{cx + half:g},{top:g} L{cx + half + 3:g},{foot:g} L{cx - half - 3:g},{foot:g} Z"
    bark = " ".join(f"M{cx + dx:g},{top + 4:g} l{1 if dx > 0 else -1},{foot - top - 10:g}" for dx in (-half * 0.6, -half * 0.1, half * 0.45))
    return [turned("bark-light"), _path(d, BARK), washed(d, "bark-light"), _line(bark, 1.6, ' stroke-opacity=".6"', _shade(BARK, 0.5))]


def cut_tree(paint: str, fill: Fill, label: str | None, variety: str = "Nordmann Fir") -> list[str]:
    """A full-height tree, freshly cut: the pale sawn foot of its trunk shows its rings."""
    return [
        _shadow(200, 378, 116),
        *_trunk(200, 318, 366, 17),
        f'<ellipse cx="200" cy="367" rx="20" ry="8" fill="#ecd3a4" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        '<ellipse cx="200" cy="367" rx="13" ry="5" fill="none" stroke="#a67c48" stroke-width="1.2"/>'
        '<ellipse cx="200" cy="367" rx="6" ry="2.2" fill="none" stroke="#a67c48" stroke-width="1.2"/>',
        *_tree(200, 10, 348, 184, fill, variety),
    ]  # fmt: skip


def stand_tree(paint: str, fill: Fill, label: str | None, variety: str = "Noble Fir") -> list[str]:
    """A tree delivered with its stand fitted: a water bowl on splayed feet, bolted to the trunk."""
    steel = "#a3262b"
    bowl = "M146,344 L254,344 L244,372 Q200,380 156,372 Z"
    return [
        _shadow(200, 382, 104),
        *_trunk(200, 304, 352, 15),
        *_tree(200, 10, 334, 184, fill, variety),
        turned("stand-light"),
        _path("M158,362 L104,376 L104,384 L166,378 Z", _shade(steel, 0.25), LW_DETAIL),
        _path("M242,362 L296,376 L296,384 L234,378 Z", _shade(steel, 0.35), LW_DETAIL),
        _path(bowl, steel),
        washed(bowl, "stand-light"),
        f'<ellipse cx="200" cy="344" rx="54" ry="8" fill="{_shade(steel, 0.3)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _path("M186,322 L214,322 L216,347 Q200,351 184,347 Z", BARK, LW_DETAIL),
        # the bolts that hold it upright
        _line("M150,336 L184,334 M250,336 L216,334", 5),
        _line("M150,336 L184,334 M250,336 L216,334", 2.6, "", "#c9ced4"),
        _path("M142,328 L152,328 L152,344 L142,344 Z M248,328 L258,328 L258,344 L248,344 Z", "#c9ced4", 1.4),
        _highlight("M164,354 L172,370", 4, 0.5),
    ]  # fmt: skip


def grown_tree(paint: str, fill: Fill, label: str | None, variety: str = "Fraser Fir") -> list[str]:
    """A tree in the black nursery pot it was grown in, its roots and all."""
    black = "#33383d"
    return [
        _shadow(200, 378, 92),
        *pot(200, 300, 384, 84, 66, black, 15),
        _line("M130,340 Q200,350 270,340 M134,354 Q200,364 266,354", 1.6, ' stroke-opacity=".5"', "#8b939a"),
        # the lifting handles of the rim
        *[_path(f"M{x},304 q{k * 17},2 {k * 15},17 l{-k * 7},0 q{k * 1},-9 {-k * 8},-9 Z", _shade(black, 0.1), LW_DETAIL) for x, k in ((117, -1), (283, 1))],
        *_trunk(200, 282, 306, 8),
        *_tree(200, 10, 304, 184, fill, variety),
    ]  # fmt: skip


def mini_tree(paint: str, fill: Fill, label: str | None, variety: str = "Norway Spruce") -> list[str]:
    """A tabletop tree in a pot wrapped in jute and tied with a bow of the same."""
    cloth = "M106,276 Q116,264 130,274 Q150,262 170,274 Q200,264 230,274 Q250,262 270,274 Q284,264 294,276 L282,296 L268,376 Q200,390 132,376 L118,296 Z"
    weft = " ".join(f"M{118 + (y - 296) * 0.17:.0f},{y} Q200,{y + 12} {282 - (y - 296) * 0.17:.0f},{y}" for y in range(302, 378, 7))
    warp = " ".join(f"M{x},284 L{200 + (x - 200) * 0.84:.0f},380" for x in range(122, 284, 8))
    return [
        _shadow(200, 380, 84),
        turned("jute-light"),
        _path(cloth, JUTE),
        _line(warp, 1.2, ' stroke-opacity=".45"', _shade(JUTE, 0.45)),
        _line(weft, 1.6, ' stroke-opacity=".4"', _tint(JUTE, 0.5)),
        washed(cloth, "jute-light"),
        *twine("M119,304 Q200,320 281,304", 5, "#e9ddc2"),
        *ribbon_bow(200, 318, "#e3d3b0", 0.72),
        *_trunk(200, 258, 280, 7),
        *_tree(200, 10, 288, 182, fill, variety),
    ]  # fmt: skip


def potted_tree(paint: str, fill: Fill, label: str | None, variety: str = "Blue Spruce") -> list[str]:
    """A small living tree in a three-liter clay-colored pot."""
    clay = "#b8643c"
    return [
        _shadow(200, 380, 88),
        *pot(200, 284, 386, 92, 64, clay, 24),
        _highlight("M128,322 L138,366", 6, 0.35),
        *_trunk(200, 264, 290, 8),
        *_tree(200, 10, 288, 178, fill, variety),
    ]


DRAWINGS = {
    "cut tree": cut_tree,
    "tree in a stand": stand_tree,
    "pot-grown tree": grown_tree,
    "mini tree": mini_tree,
    "potted tree": potted_tree,
}
