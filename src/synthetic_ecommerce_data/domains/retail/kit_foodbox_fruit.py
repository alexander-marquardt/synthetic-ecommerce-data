"""The fruit, nuts and seasonings printed on the food boxes (gen#1195).

Each is drawn about the origin, about 50 units from its middle to its edge, for
:func:`kit_foodbox_parts.put` to set down.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc
from synthetic_ecommerce_data.domains.retail.kit_foodbox_parts import (
    dots,
    inside,
    leaf,
    lit,
    poly,
    put,
    seeded,
    slab,
    smooth,
)

RED = "#c8312e"
ORANGE = "#f08a1c"


def shine(x: float, y: float, r: float, opacity: float = 0.7) -> str:
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r:g}" ry="{r * 0.6:g}" fill="#ffffff" fill-opacity="{opacity:g}" transform="rotate(-35 {x:g} {y:g})"/>'


def orange(color: str = ORANGE) -> list[str]:
    """A whole orange with its dimpled skin, a leaf at the stalk."""
    return [
        *lit(_disc(0, 0, 50, 48), color, dots(seeded("peel"), 40, 44, 42, 1.8, _shade(color, 0.22))),
        shine(-18, -20, 11, 0.6),
        *leaf(2, -44, 40, -14),
        _path(_disc(2, -44, 5, 3), "#6b7a30", 1),
    ]


def cut_citrus(rind: str, flesh: str, bits: bool = False) -> list[str]:
    """A citrus fruit cut across: rind, white pith and ten segments; ``bits`` shows its pulp."""
    out = [_path(_disc(0, 0, 50, 50), rind, 1.4, stroke=_shade(rind, 0.45)), _path(_disc(0, 0, 45, 45), "#fdf3dc", 0.6, stroke=_shade(rind, 0.2))]
    n = 10
    for i in range(n):
        a, b = math.tau * (i + 0.07) / n, math.tau * (i + 0.93) / n
        m = (a + b) / 2
        d = (
            f"M{math.cos(m) * 6:.1f},{math.sin(m) * 6:.1f} L{math.cos(a) * 38:.1f},{math.sin(a) * 38:.1f} "
            f"Q{math.cos(m) * 45:.1f},{math.sin(m) * 45:.1f} {math.cos(b) * 38:.1f},{math.sin(b) * 38:.1f} Z"
        )
        out.append(_path(d, flesh, 0.8, stroke=_shade(flesh, 0.25)))
        grain = " ".join(
            f"M{math.cos(m + s) * 20:.1f},{math.sin(m + s) * 20:.1f} L{math.cos(m + s) * 35:.1f},{math.sin(m + s) * 35:.1f}"
            for s in (-0.12, 0.12)
        )
        out.append(_line(grain, 2.4 if bits else 1.2, ' stroke-opacity=".6"', _tint(flesh, 0.5)))
    return [*out, _highlight("M-36,-24 Q-24,-40 -4,-43", 4, 0.5)]


def lemon() -> list[str]:
    """A whole lemon, a point at each end."""
    d = "M-58,2 C-50,-6 -46,-36 0,-37 C42,-37 46,-10 56,-4 Q61,2 55,6 C46,12 40,38 0,38 C-44,38 -50,10 -58,8 Z"
    return [*lit(d, "#f4d02f", dots(seeded("lemon"), 30, 40, 30, 1.8, "#cfa512")), shine(-18, -18, 11, 0.7)]


def apple(color: str = RED, blush: str = "#e8b23a") -> list[str]:
    """An apple with its stalk in the dimple and one leaf."""
    d = "M0,-32 C14,-48 52,-44 52,-6 C52,28 28,52 10,50 Q0,46 -10,50 C-28,52 -52,28 -52,-6 C-52,-44 -14,-48 0,-32 Z"
    side = "M10,-34 C34,-40 46,-22 44,0 C42,22 30,38 18,42 C30,18 28,-12 10,-34 Z"
    return [
        *lit(d, color, _path(side, blush, 0, ' fill-opacity=".4"', "none"), dots(seeded("apple"), 22, 40, 34, 1.6, _tint(color, 0.6), 0.6)),
        _line("M0,-30 Q0,-46 8,-56", 4, "", "#6b4a2a"),
        *leaf(3, -44, -34, -14),
        shine(-26, -18, 11),
    ]


def cut_apple(skin: str = RED) -> list[str]:
    """An apple cut in half: its pale flesh, core and two pips."""
    d = "M0,-32 C14,-48 50,-42 50,-4 C50,28 26,50 0,47 C-26,50 -50,28 -50,-4 C-50,-42 -14,-48 0,-32 Z"
    core = "M0,-20 C16,-14 18,14 0,26 C-18,14 -16,-14 0,-20 Z"
    return [
        *lit(d, "#f8edc4", _line(d, 5, "", skin), _path(core, "#efdfa4", 1.2, stroke="#c4a860")),
        _path(_disc(-6, 2, 3.4, 7), "#5a3418", 0.8),
        _path(_disc(6, 2, 3.4, 7), "#5a3418", 0.8),
        _line("M0,-32 Q0,-44 6,-52", 4, "", "#6b4a2a"),
    ]


def pineapple() -> list[str]:
    """A pineapple standing up: its scaled skin under a tuft of leaves."""
    out = []
    for dx, dy in ((-34, -22), (34, -22), (-22, -38), (22, -38), (0, -46), (-10, -30), (12, -30)):
        out += lit(poly((dx * 0.12 - 8, -26), (dx, -34 + dy), (dx * 0.12 + 8, -26)), "#4f8a34")
    body = _disc(0, 18, 32, 42)
    across = " ".join(f"M{-34},{y} L34,{y + 30} M34,{y} L-34,{y + 30}" for y in range(-34, 60, 13))
    eyes = " ".join(f"M{x + (6 if j % 2 else 0)},{y} l.1,.1" for j, y in enumerate(range(-14, 56, 11)) for x in range(-22, 24, 12))
    skin = inside("pineapple", body, [_line(across, 1.6, "", "#a86a14"), _line(eyes, 3, "", "#8a5210")])
    return [*out, *lit(body, "#e8a92a", *skin), shine(-13, 0, 8, 0.5)]


def pineapple_ring() -> list[str]:
    """A slice of pineapple with its core cut out."""
    d = f"{_disc(0, 0, 44, 44)} {_disc(0, 0, 13, 13)}"
    rays = " ".join(f"M{math.cos(a) * 19:.1f},{math.sin(a) * 19:.1f} L{math.cos(a) * 38:.1f},{math.sin(a) * 38:.1f}" for a in (math.tau * i / 16 for i in range(16)))
    return [
        _path(d, "#f6d23c", 1.6, ' fill-rule="evenodd"', "#a87a14"),
        _line(rays, 1.8, ' stroke-opacity=".55"', "#c8961c"),
        _highlight("M-32,-20 Q-20,-36 0,-38", 4, 0.6),
    ]


def coconut() -> list[str]:
    """Half a coconut: its brown husk, thick white flesh and the water in it."""
    hairs = " ".join(f"M{x},{20 + abs(x) * -0.2:.0f} q3,10 {-x * 0.1:.0f},18" for x in range(-40, 44, 9))
    return [
        *lit("M-52,-4 C-52,40 -24,50 0,50 C24,50 52,40 52,-4 Z", "#7a4f2c", _line(hairs, 1.6, "", "#4e3018")),
        _path(_disc(0, -6, 52, 27), "#6b4322", 1.6),
        _path(_disc(0, -6, 47, 23.5), "#fffdf6", 1.2, stroke="#b8a888"),
        _path(_disc(0, -3, 33, 14.5), "#dcebea", 1.2, stroke="#a9bcbc"),
        _highlight("M-22,-6 Q-12,-13 4,-13", 3, 0.95),
        _highlight("M-40,14 Q-34,32 -18,40", 3, 0.25),
    ]


def drop(color: str = "#cfe4ea") -> list[str]:
    """One drop of water or juice."""
    return [*lit("M0,-46 C10,-20 32,0 30,20 C28,42 10,50 0,50 C-10,50 -28,42 -30,20 C-32,0 -10,-20 0,-46 Z", color), shine(-12, 14, 8, 0.9)]


def grapes(color: str) -> list[str]:
    """A bunch of grapes under its stalk and a leaf."""
    out = [_line("M0,-34 Q2,-46 10,-54", 4, "", "#6b5a2a")]
    for y, row in ((-24, (-34, -12, 11, 33)), (-5, (-24, -1, 23)), (12, (-34, 34)), (13, (-13, 11)), (30, (-3, 19, -22)), (46, (-1,))):
        for x in row:
            out += [*lit(_disc(x, y, 14, 14), color), shine(x - 5, y - 6, 4, 0.75)]
    return [*out, *leaf(4, -40, 40, -8), *leaf(0, -40, -34, -12)]


def strawberry() -> list[str]:
    """A strawberry with its seeds and its green cap."""
    d = "M0,50 C-26,40 -44,4 -38,-16 C-32,-34 -10,-30 0,-28 C10,-30 32,-34 38,-16 C44,4 26,40 0,50 Z"
    seeds = " ".join(f"M{x},{y} l0,3" for x, y in ((-24, -10), (-8, -14), (10, -14), (26, -8), (-26, 6), (-10, 4), (8, 4), (24, 8), (-16, 20), (2, 20), (16, 22), (-4, 34), (8, 36)))
    cap = poly((0, -40), (6, -30), (28, -36), (16, -22), (24, -10), (4, -18), (-4, -8), (-10, -20), (-28, -12), (-18, -24), (-30, -34), (-8, -30))
    return [*lit(d, "#d8283a", _line(seeds, 2.6, "", "#f8dc7a")), shine(-20, -4, 7, 0.6), *lit(cap, "#4f8a34")]


def raspberry() -> list[str]:
    """A raspberry: a heap of small drupelets."""
    out = lit("M0,44 C-30,38 -36,0 -30,-20 C-20,-36 20,-36 30,-20 C36,0 30,38 0,44 Z", "#b0184a")
    for y, row in ((-20, (-20, 0, 20)), (-6, (-28, -10, 10, 28)), (8, (-20, 0, 20)), (22, (-12, 10)), (34, (0,))):
        for x in row:
            out += lit(_disc(x, y, 10.5, 9.5), "#d8345f", width=0.9)
    return [*out, *lit(poly((0, -42), (6, -30), (22, -32), (8, -24), (0, -18), (-8, -24), (-22, -32), (-6, -30)), "#5a9a3a")]


def blueberry() -> list[str]:
    """A blueberry with its star-shaped crown and bloom."""
    star = poly(*((math.cos(a) * r, -14 + math.sin(a) * r * 0.7) for i in range(10) for a, r in ((math.tau * i / 10 - 1.57, 17 if i % 2 else 9),)))
    return [*lit(_disc(0, 0, 46, 44), "#465a9a"), _path(star, "#28345f", 1.4, stroke="#1c2444"), shine(-22, -8, 9, 0.5)]


def banana() -> list[str]:
    """A banana lying on its side."""
    d = "M-56,-22 C-40,14 14,30 54,-10 L60,-20 L52,-26 C24,2 -20,-2 -44,-32 L-54,-34 Z"
    return [
        *lit(d, "#f6d23c", _line("M-48,-26 C-26,10 20,14 54,-18", 1.6, ' stroke-opacity=".7"', "#b88a14")),
        _path(poly((52, -26), (60, -20), (66, -27), (59, -33)), "#6b4a2a", 1),
        _path(poly((-56, -22), (-54, -34), (-60, -33), (-61, -26)), "#4a3420", 1),
    ]


def banana_slice() -> list[str]:
    seeds = " ".join(f"M{math.cos(a) * 9:.1f},{math.sin(a) * 9:.1f} l{math.cos(a) * 4:.1f},{math.sin(a) * 4:.1f}" for a in (0.4, 2.5, 4.6))
    return [*lit(_disc(0, 0, 40, 36), "#fbeeb8", _line(_disc(0, 0, 19, 17), 1.6, ' stroke-opacity=".6"', "#d8b85a")), _line(seeds, 3, "", "#7a5a2a")]


def almond() -> list[str]:
    d = "M-52,0 C-34,-32 14,-32 50,0 C14,30 -34,30 -52,0 Z"
    grain = "M-40,0 Q0,-18 40,0 M-38,4 Q0,12 40,2 M-34,-6 Q0,-28 34,-6"
    return lit(d, "#b8743a", _line(grain, 1.8, ' stroke-opacity=".6"', "#7a4418"))


def cashew() -> list[str]:
    """A cashew: a fat curl."""
    d = "M-46,-14 C-44,-44 0,-50 28,-34 C56,-18 56,22 34,34 C20,40 8,28 16,16 C24,2 12,-12 -8,-6 C-22,-2 -46,6 -46,-14 Z"
    return [*lit(d, "#ecd2a0", _line("M-32,-18 C-14,-34 22,-32 34,-8", 2, ' stroke-opacity=".5"', "#b88a4a"))]


def peanut() -> list[str]:
    """A peanut in its shell, the net of ridges on it."""
    d = "M-56,4 C-60,-26 -26,-36 -6,-20 C14,-34 52,-30 56,-2 C60,28 24,38 2,20 C-20,36 -54,32 -56,4 Z"
    net = "M-50,-8 Q-28,-16 -4,-10 Q24,-20 50,-10 M-52,8 Q-26,2 0,6 Q26,-2 54,4 M-44,22 Q-24,16 0,16 Q26,12 46,18 M-38,-22 L-34,26 M-20,-24 L-18,26 M14,-24 L16,24 M34,-26 L36,24"
    return lit(d, "#d8a866", _line(net, 1.6, ' stroke-opacity=".6"', "#94622a"))


def cinnamon() -> list[str]:
    """Two quills of rolled bark."""
    out = []
    for y, tone in ((-12, "#9a5428"), (12, "#a8602e")):
        out += lit(slab(-56, y - 11, 106, 22, 5), tone, _line(f"M-50,{y - 3} L46,{y - 3} M-50,{y + 4} L46,{y + 4}", 1.2, ' stroke-opacity=".5"', "#5a2c10"))
        out += [
            _path(_disc(50, y, 6, 11), "#6e3614", 1.2),
            _line(f"M50,{y - 7} q5,2 3,8 q-3,4 -5,0 M50,{y - 2} q-4,2 -2,6", 1.4, "", "#d89a62"),
        ]
    return out


def honey() -> list[str]:
    """A dipper with honey running off it into a pool."""
    amber = "#e89a18"
    pool = "M-54,42 C-50,28 -30,30 -14,32 C10,26 48,30 54,42 C50,54 -46,56 -54,42 Z"
    run = "M-22,-2 C-26,14 -18,24 -20,36 L4,36 C2,22 8,12 2,0 Z"
    out = [*lit(pool, amber), *lit(run, amber), _line("M6,-22 L50,-58", 8, "", "#7a4c22"), _line("M6,-22 L50,-58", 5, "", "#c48a4a")]
    ribs = []
    for t in range(5):
        ribs += put(8 - t * 8, -20 + t * 6.5, 1, lit(_disc(0, 0, 7, 19), "#c4803a" if t % 2 else amber), 40)
    return [*out, *ribs, _highlight("M-15,8 L-15,30", 3, 0.7), _highlight("M-36,38 Q-20,34 -8,36", 3, 0.7)]


def oat_ear() -> list[str]:
    """A spray of oats: grains hung either side of a bending stalk."""
    out = [_line("M-6,58 C0,20 2,-10 0,-46", 3, "", "#a8782a")]
    for i, y in enumerate((-46, -34, -20, -6, 8, 22)):
        for side in (-1, 1):
            if y == -46 and side < 0:
                continue
            x = side * (12 + i * 3.2)
            out.append(_line(f"M0,{y + 12} Q{x * 0.6:.1f},{y} {x:.1f},{y + 4}", 1.6, "", "#a8782a"))
            out += put(x + side * 3, y + 12, 0.24, lit("M0,-46 C26,-20 22,30 0,48 C-22,30 -26,-20 0,-46 Z", "#e2b45a", width=5), side * -22)
    return out


def raisin() -> list[str]:
    creases = "M-24,-8 Q-6,4 18,-10 M-20,10 Q0,0 24,10"
    return lit(smooth([(-44, -10), (-20, -32), (16, -28), (44, -12), (40, 20), (8, 32), (-30, 26)]), "#4a2434", _line(creases, 4, ' stroke-opacity=".6"', "#7a5064"))


def chip() -> list[str]:
    """A chocolate chip: a drop with a curled tip."""
    return [*lit("M-44,30 C-40,2 -14,-6 -8,-40 C16,-28 40,0 44,30 C30,46 -30,46 -44,30 Z", "#4a2816"), shine(-14, 6, 10, 0.5)]


def flake() -> list[str]:
    """A shaving of coconut."""
    return lit("M-46,8 C-30,-20 20,-26 46,-10 C38,-6 40,4 44,8 C10,0 -20,10 -38,22 Z", "#fdfaf0", width=2.4)


def poppy() -> list[str]:
    """A scatter of poppy seeds."""
    rng = seeded("poppy")
    return [dots(rng, 34, 50, 34, 5, "#39404e", 1)]


def sprig() -> list[str]:
    """A sprig of green herb."""
    out = [_line("M-46,20 Q0,8 46,-18", 3, "", "#4a7a2e")]
    for x, y in ((-28, 15), (-8, 9), (12, 1), (30, -8)):
        out += [*leaf(x, y, 6, -24), *leaf(x, y, 14, 18)]
    return [*out, *leaf(44, -17, 16, -12)]


def garlic() -> list[str]:
    """A bulb of garlic, its cloves showing through the skin."""
    d = "M-6,-52 L6,-52 C6,-30 44,-26 46,10 C46,38 22,46 0,46 C-22,46 -46,38 -46,10 C-44,-26 -6,-30 -6,-52 Z"
    return lit(d, "#f6f0e6", _line("M-2,-34 C-22,-8 -22,26 -8,44 M2,-34 C22,-8 22,26 8,44 M-4,-32 C-40,-8 -38,20 -30,36 M4,-32 C40,-8 38,20 30,36", 1.6, ' stroke-opacity=".6"', "#a898a8"))


def syrup(color: str = "#d98a14") -> list[str]:
    """A ribbon of golden syrup, folded over itself."""
    d = "M-50,-18 C-20,-40 10,0 34,-22 C54,-34 56,-6 36,2 C6,14 -20,-8 -40,14 C-50,30 0,30 30,24"
    return [_line(d, 13, "", _shade(color, 0.4)), _line(d, 10, "", color), _line(d, 3, ' stroke-opacity=".6" transform="translate(-1 -2)"', "#ffffff")]
