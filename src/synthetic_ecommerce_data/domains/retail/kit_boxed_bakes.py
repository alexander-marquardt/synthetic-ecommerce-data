"""Boxes of biscuits, a carton of cookies, a mug cake mix and a frozen fish carton (gen#1195). See
:mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

from synthetic_ecommerce_data.domains.retail import kit_boxed_parts as parts
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

BAKED = "#dfae6b"
SHORTBREAD = "#ecc98c"
CREAM = "#fff6e4"
PINK = "#f29bac"
JAM = "#c22a3c"
LILAC = "#8a6fb8"
LEMON = "#f4cf3a"
GINGER = "#b8702c"
ORANGE = "#ee8a2a"
BATTER = "#dc9a3a"

# --------------------------------------------------------------------------
# The biscuits, each about its own middle
# --------------------------------------------------------------------------


def _docks(points: Sequence[tuple[float, float]], paint: str) -> str:
    """The holes a baker pricks."""
    return _line(" ".join(f"M{x:g},{y:g} l0,0.1" for x, y in points), 4, "", _shade(paint, 0.36))


def _sandwich(edge: Callable[[float], str], filling: list[str], top: list[str]) -> list[str]:
    """Two biscuits with ``filling`` colors between them, seen from above and in front."""
    layers = [_shade(BAKED, 0.1), *filling]
    out = [f'<g transform="translate(3 18)">{_dim(edge(0), 0.24)}</g>']
    for i, paint in enumerate(layers):
        out += [_path(edge(14 - 14 * i / len(layers)), paint, 1.6)]
    return [*out, *parts.rounded(edge(0), BAKED, 1.8), *top]


def _jam_biscuit() -> list[str]:
    """A round sandwich of strawberry cream with a window of jam."""
    ends = [(27 * math.sin(a), 21 * -math.cos(a)) for a in (math.tau * i / 8 for i in range(8))]
    return _sandwich(
        lambda down: parts.ring(0, down, 36, 18, 1.4, 0.8),
        [PINK, _tint(PINK, 0.25)],
        [
            _path(parts.oval(0, 0, 16, 12.5), JAM, 1.6),
            _highlight("M-10,-3 Q-6,-9 3,-9", 3, 0.75),
            _docks([(round(x, 1), round(y, 1)) for x, y in ends], BAKED),
        ],
    )


def _berry_biscuit() -> list[str]:
    """An oblong sandwich of white cream, flecked with dried strawberry."""
    return _sandwich(
        lambda down: pouch.box(-39, -22 + down, 39, 22 + down, 8),
        [CREAM, PINK, CREAM],
        [
            _line(pouch.box(-32, -16, 32, 16, 5), 1.6, ' stroke-opacity=".5"'),
            parts.specks("dried strawberry", 22, (0, 0, 28, 12), 4, 3.4, JAM),
            _highlight("M-30,-19 L14,-19", 2, 0.6),
        ],
    )


def _raspberry_biscuit() -> list[str]:
    """A square of shortbread, split and filled with raspberry and cream."""
    d = pouch.box(-34, -26, 34, 26, 5)
    out = [f'<g transform="translate(3 22)">{_dim(d, 0.24)}</g>']
    for down, paint in ((18, _shade(SHORTBREAD, 0.16)), (12, JAM), (7, CREAM)):
        out.append(_path(pouch.box(-34, -26 + down, 34, 26 + down, 5), paint, 1.6))
    seeds = parts.specks("seeds", 9, (0, 35, 30, 2), 2, 2.2, _tint(JAM, 0.5))
    grid = [(x, y) for x in (-20, 0, 20) for y in (-13, 0, 13)]
    return [
        *out,
        seeds,
        *parts.rounded(d, SHORTBREAD, 1.8),
        _docks(grid, SHORTBREAD),
        _highlight("M-28,-22 L16,-22", 2, 0.7),
    ]


def _finger(flecks: list[str]) -> list[str]:
    """A shortbread finger lying along the box, pricked in two rows and dusted with sugar."""
    d = pouch.box(-46, -17, 46, 17, 6)
    grid = [(x, y) for x in (-33, -16, 0, 16, 33) for y in (-7, 7)]
    top = [
        _docks(grid, SHORTBREAD),
        parts.specks("sugar", 40, (0, 0, 42, 13), 1.6, 1.6, "#ffffff"),
        *flecks,
        _highlight("M-40,-13 L26,-13", 1.8, 0.6),
    ]
    return parts.slab(d, SHORTBREAD, 11, top)


def _lavender_finger() -> list[str]:
    return _finger([parts.specks("lavender", 20, (0, 0, 40, 11), 5, 2.8, LILAC)])


def _lemon_round() -> list[str]:
    """A thick shortbread round with strands of lemon zest and pieces of stem ginger."""
    return parts.slab(
        parts.ring(0, 0, 36, 24, 1.6, 0.8),
        SHORTBREAD,
        13,
        [
            parts.specks("ginger", 11, (0, 0, 25, 18), 3, 6, GINGER),
            parts.specks("zest", 17, (0, 0, 29, 22), 9, 2.6, LEMON),
            _highlight("M-26,-12 Q-16,-24 4,-25", 2.4, 0.6),
        ],
    )


# --------------------------------------------------------------------------
# What is printed on the lid: the flavor
# --------------------------------------------------------------------------


def _strawberry() -> list[str]:
    body = "M0,34 C-18,28 -30,6 -25,-10 C-20,-24 20,-24 25,-10 C30,6 18,28 0,34 Z"
    pits = " ".join(
        f"M{x},{y} l0,2.4"
        for x, y in ((-13, -6), (0, -8), (13, -6), (-17, 5), (-6, 5), (6, 5), (17, 5), (-9, 16), (4, 17), (0, 27))
    )  # fmt: skip
    return [
        *parts.rounded(body, "#d8323c", 1.8),
        _line(pits, 2.2, "", "#f6dc7a"),
        _path("M0,-14 L-20,-9 L-14,-20 L-23,-27 L-6,-25 L0,-34 L6,-25 L23,-27 L14,-20 L20,-9 Z", "#4f8f3c", 1.4),
    ]  # fmt: skip


def _raspberry() -> list[str]:
    rows = ((-16, 3), (-6, 4), (5, 4), (15, 3), (25, 2))
    drops = [
        p
        for y, n in rows
        for i in range(n)
        for p in parts.rounded(parts.oval((i - (n - 1) / 2) * 13, y, 7.6, 7), "#cf2f55", 1.2)
    ]
    return [
        *drops,
        _path("M0,-18 L-16,-15 L-11,-24 L0,-32 L11,-24 L16,-15 Z", "#4f8f3c", 1.4),
    ]


def _lavender() -> list[str]:
    out = [_line("M0,38 Q-2,0 0,-34 M-3,22 Q-18,16 -20,2 M-2,28 Q14,22 18,8", 2.6, "", "#5f8a4a")]
    for y in range(-34, 8, 8):
        for x in (-7, 7, 0):
            out.append(_path(parts.oval(x, y + (4 if x else 0), 5.4, 6), _tint(LILAC, 0.15), 1.1))
    return out


def _slice_of(paint: str) -> list[str]:
    """A cut slice of citrus."""
    spokes = " ".join(
        f"M0,0 L{22 * math.cos(a):.1f},{22 * math.sin(a):.1f}"
        for a in (math.tau * i / 8 for i in range(8))
    )
    return [
        *parts.rounded(parts.oval(0, 0, 30, 30), paint, 1.8),
        _path(parts.oval(0, 0, 25, 25), CREAM, 1.0),
        _path(parts.oval(0, 0, 22, 22), _tint(paint, 0.22), 0.8),
        _line(spokes, 2.6, "", CREAM),
        _lit(parts.oval(-8, -9, 9, 6), 0.5),
    ]


def _lemon_and_ginger() -> list[str]:
    root = (
        "M-26,8 Q-30,-6 -14,-6 Q-12,-20 0,-18 Q8,-16 8,-6 Q24,-12 28,0 Q30,12 14,12 Q0,20 -26,8 Z"
    )
    return [
        parts.at(-8, -6, _slice_of(LEMON), 0.85),
        parts.at(
            18,
            22,
            [*parts.rounded(root, "#d3a566", 1.8), _line("M-16,-2 Q-12,4 -14,8 M4,-4 Q6,4 2,12", 1.4, ' stroke-opacity=".5"')],
            0.72,
        ),
    ]  # fmt: skip


#: Look -> its biscuit, how many lie across and down the box, how large, and the flavor printed.
BISCUITS: dict[str, tuple[Callable[[], list[str]], int, int, float, Callable[[], list[str]]]] = {
    "jam cream biscuits": (_jam_biscuit, 4, 2, 1.0, _strawberry),
    "strawberry cream biscuits": (_berry_biscuit, 4, 3, 0.92, _strawberry),
    "raspberry shortbread": (_raspberry_biscuit, 4, 2, 1.0, _raspberry),
    "lavender shortbread": (_lavender_finger, 3, 4, 1.04, _lavender),
    "lemon ginger shortbread": (_lemon_round, 4, 2, 1.0, _lemon_and_ginger),
}


def _biscuit_box(own: str) -> Callable[..., list[str]]:
    """The drawing of one kind of biscuit: rows of it in an open box, its flavor printed on the
    lid and its whole name on the front."""
    make, across, down, size, flavor = BISCUITS[own]

    def drawn(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
        behind, before = parts.open_box(116, 278, paint, _tint(paint, 0.72))
        ink = parts.print_on(paint)
        out = [
            *parts.stage(358, 160),
            *behind,
            _path(pouch.box(78, 44, 322, 110, 12), "#fffdf6", 1.6),
            *[parts.at(x, 77, flavor(), 0.88, turn) for x, turn in ((118, -14), (200, 0), (282, 14))],
        ]  # fmt: skip
        biscuit = parts.Stamp(make())
        out.append(biscuit.defs)
        for row in range(down):
            share = (row + 0.5) / down
            half = 144 + 22 * share
            y = 114 + 152 * share
            for col in range(across):
                x = 200 + half * (2 * (col + 0.5) / across - 1)
                out.append(biscuit.at(x, y, size * half / 158, 0, "biscuit"))
        return [*out, *before, *parts.words(name, 200, 284, 300, 66, ink, 2)]

    return drawn


# --------------------------------------------------------------------------
# Cookies, a mug cake and battered fish
# --------------------------------------------------------------------------


def _cookie(squash: float = 1.0) -> list[str]:
    """A chunky chocolate cookie, 100 wide: chocolate pieces, cracks and strands of orange."""
    dough = "#7d4a2b"
    d = parts.ring(0, 0, 49, 7, 1.6, squash)
    chunks = (
        (-22, -20, 9),
        (6, -28, 8),
        (26, -8, 10),
        (-4, -2, 9),
        (-30, 8, 8),
        (14, 20, 10),
        (-12, 28, 8),
    )
    out = [*parts.rounded(d, dough, 2.0)]
    out.append(
        _line(
            f"M-40,{-4 * squash:.1f} Q-26,{2 * squash:.1f} -18,{-8 * squash:.1f} M20,{34 * squash:.1f} Q14,{26 * squash:.1f} 2,{30 * squash:.1f} M34,{12 * squash:.1f} Q26,{6 * squash:.1f} 28,{-24 * squash:.1f}",
            1.8,
            "",
            _shade(dough, 0.4),
        )
    )
    for x, y, r in chunks:
        chunk = parts.poly(
            (x - r, y * squash),
            (x - r * 0.3, (y - r * 0.8) * squash),
            (x + r, (y - r * 0.3) * squash),
            (x + r * 0.5, (y + r * 0.8) * squash),
        )
        out += [
            _path(chunk, "#3a1f13", 1.4),
            _highlight(
                f"M{x - r * 0.5:.1f},{(y - r * 0.3) * squash:.1f} L{x + r * 0.3:.1f},{(y - r * 0.45) * squash:.1f}",
                1.8,
                0.5,
            ),
        ]
    return [*out, parts.specks("orange zest", 13, (0, 0, 38, 36 * squash), 9, 3, ORANGE)]  # fmt: skip


def cookie_carton(
    paint: str, fill: Fill, label: str | None, name: str = "", weight: str = ""
) -> list[str]:
    """The carton with a cookie and a slice of orange on it, and cookies stacked in front."""
    ink = parts.print_on(paint)
    stack = []
    for i in range(4):
        y = 336 - 23 * i
        x = 274 + (0, 5, -4, 2)[i]
        rim = f"M{x - 58},{y - 12} L{x - 58},{y} A58,17 0 0 0 {x + 58},{y} L{x + 58},{y - 12} Z"
        rim = rim.replace("A58,17 0 0 0", f"C{x - 50},{y + 22} {x + 50},{y + 22}")
        face = "#7d4a2b"
        stack += [
            f'<g class="cookie">{_path(rim, _shade(face, 0.2), 2.0)}',
            pouch.over(rim, "round"),
            parts.specks(f"rim{i}", 8, (x, y + 4, 46, 6), 4, 4.5, "#3a1f13"),
            parts.at(x, y - 12, _cookie(0.36), 1.18),
            "</g>",
        ]
    return [
        *parts.stage(354, 160),
        *parts.carton(38, 62, 268, 350, paint, 36, 26),
        *parts.words(name, 153, 70, 212, 92, ink),
        _path(parts.oval(140, 244, 88, 80), _tint(paint, 0.82), 1.8),
        parts.at(186, 200, _slice_of(ORANGE), 1.15),
        parts.at(128, 248, _cookie(), 1.36),
        *([_word(weight, 76, 338, 60, 16, ink)] if weight else []),
        _dim(parts.oval(262, 338, 72, 15), 0.25),
        *stack,
    ]


def mug_cake(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
    """The box of a sponge baked in a mug, the risen cake in its mug printed on the front."""
    ink = parts.print_on(paint)
    sponge = "#a5683a"
    dome = "M104,226 C98,178 130,172 142,168 C160,152 204,154 216,168 C240,172 262,182 254,226 Z"
    mug = "M104,220 L254,220 L246,318 Q244,332 228,332 L130,332 Q114,332 112,318 Z"
    handle = "M250,242 C300,232 298,308 246,302"
    return [
        *parts.stage(356, 150),
        *parts.carton(58, 58, 300, 354, paint, 44, 26),
        *parts.words(name, 179, 64, 224, 76, ink, 2),
        _path(pouch.box(72, 144, 286, 342, 14), "#f7e8cf", 1.8),
        '<g transform="translate(-12 0)">',
        *parts.rounded(dome, sponge, 2.2),
        _line("M132,190 Q150,180 162,192 Q178,178 196,190 Q214,180 230,196", 2.4, "", _shade(sponge, 0.35)),
        parts.specks("crumb", 60, (180, 196, 62, 18), 2.4, 2.2, _shade(sponge, 0.3)),
        _line(handle, 19),
        _line(handle, 14, "", "#ffffff"),
        *pouch.cloth(mug, "#fdfdfd", 2.4),
        _dim("M104,220 L254,220 L253,232 L105,232 Z", 0.12),
        _highlight("M124,240 L130,314", 6, 0.9),
        _path(parts.oval(180, 280, 34, 34), "#3f4650", 1.8),
        _word("90", 180, 272, 40, 26, "#ffffff"),
        _word("seconds", 180, 293, 46, 11, "#ffffff"),
        "</g>",
    ]  # fmt: skip


def _fillet() -> list[str]:
    """A battered fillet, 190 long: a puffed, blistered golden crust, thick at the head end."""
    d = "M-94,6 C-98,-22 -70,-38 -40,-34 C-24,-44 6,-40 22,-32 C48,-34 76,-20 96,-2 C100,8 90,14 78,14 C60,30 32,28 14,34 C-10,42 -34,34 -52,34 C-78,34 -94,24 -94,6 Z"
    blisters = (
        (-66, -8, 11),
        (-38, 12, 13),
        (-26, -18, 10),
        (2, -8, 14),
        (10, 16, 9),
        (36, -12, 10),
        (48, 8, 11),
        (72, -2, 7),
        (-68, 16, 7),
    )
    return [
        f'<g transform="translate(3 8)">{_dim(d, 0.26)}</g>',
        *parts.rounded(d, BATTER, 2.2),
        *[p for x, y, r in blisters for p in (_path(parts.oval(x, y, r, r * 0.72), _tint(BATTER, 0.16), 1.0, ' stroke-opacity=".45"'), _lit(parts.oval(x - r * 0.3, y - r * 0.25, r * 0.4, r * 0.22), 0.7))],
        parts.specks("batter", 110, (0, 0, 80, 26), 3, 2.2, _shade(BATTER, 0.26)),
        parts.specks("crisp", 60, (0, -4, 78, 22), 3, 2.2, _tint(BATTER, 0.5)),
        _highlight("M-78,-14 Q-60,-30 -36,-28", 4, 0.55),
    ]  # fmt: skip


def fish_carton(
    paint: str, fill: Fill, label: str | None, name: str = "", weight: str = ""
) -> list[str]:
    """A frozen carton lying on its long side, its two fillets printed on a dish."""
    ink = parts.print_on(paint)
    dish = parts.oval(180, 252, 140, 86)
    return [
        *parts.stage(356, 164),
        *parts.carton(30, 78, 332, 354, paint, 38, 30),
        *parts.words(name, 181, 84, 284, 76, ink, 2),
        _path(dish, "#eef4f8", 2.0),
        pouch.over(dish, "side"),
        _line(parts.oval(180, 252, 122, 72), 1.4, ' stroke-opacity=".35"'),
        *[
            parts.at(x, y, _fillet(), 1.04, -5, "fillet")
            for x, y in ((176, 222), (186, 281))
        ],
        *([_path(pouch.box(258, 322, 324, 346, 6), "#fdfaf2", 1.4), _word(weight, 291, 334, 58, 16, parts.DARK)] if weight else []),
    ]  # fmt: skip


DRAWINGS: dict[str, Callable[..., list[str]]] = {
    **{own: _biscuit_box(own) for own in BISCUITS},
    "orange cookie carton": cookie_carton,
    "mug cake box": mug_cake,
    "battered fish carton": fish_carton,
}
