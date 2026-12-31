"""Mushroom growing kits as they are sold (gen#1197): a box opened at the front, a boxed block, a
grow bag, a block of substrate, a seeded log and fifty spawn dowels, each with the variety its
record names. See :mod:`treat_tool_looks`.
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
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

KRAFT = "#c69b66"
SUBSTRATE = "#a9824f"
FILM = "#e4ebee"
BEECH = "#dcb57c"

# --------------------------------------------------------------------------
# The mushrooms, by variety
# --------------------------------------------------------------------------


def _shelf(cap: str, stem: str) -> list[str]:
    """An oyster mushroom: a broad fan of a cap, its gills running down to a short side stem."""
    under = "M-46,-46 Q0,-20 46,-46 Q30,-14 10,-6 L7,8 L-7,8 L-10,-6 Q-30,-14 -46,-46 Z"
    top = "M-48,-44 C-54,-72 -26,-88 2,-86 C34,-85 54,-68 47,-43 C36,-30 22,-36 8,-32 C-8,-28 -34,-28 -48,-44 Z"
    gills = " ".join(
        f"M{4 * t:.1f},-4 Q{15 * t:.1f},-16 {24 * t:.1f},-34"
        for t in (-1.6, -1.1, -0.6, -0.2, 0.2, 0.6, 1.1, 1.6)
    )
    return [
        *parts.shaded(under, stem, 1.8),
        _line(gills, 1.2, ' stroke-opacity=".5"'),
        *parts.rounded(top, cap, 2.0),
        _highlight("M-36,-62 Q-24,-77 -4,-78", 4, 0.55),
    ]


def _dome(cap: str, stem: str, wide: float, flat: float, spots: str = "") -> list[str]:
    """A capped mushroom on an upright stem, its foot at the origin, about 86 tall."""
    stalk = "M-11,-52 Q-8,-24 -12,2 Q0,8 12,2 Q8,-24 11,-52 Z"
    y = -88 + flat
    top = f"M{-wide:g},-48 C{-wide:g},{y + 10:g} {-wide * 0.55:g},{y:g} 0,{y:g} C{wide * 0.55:g},{y:g} {wide:g},{y + 10:g} {wide:g},-48 Q0,-34 {-wide:g},-48 Z"
    out = [
        *parts.shaded(stalk, stem, 1.8),
        _dim("M-11,-46 Q0,-36 11,-46 L10,-32 Q0,-26 -10,-32 Z", 0.24),
        *parts.rounded(top, cap, 2.0),
    ]
    if spots:
        out.append(
            _line(
                f"M{-wide * 0.8:g},-56 l5,-3 M{-wide * 0.5:g},{y + 13:g} l6,-3 M-2,{y + 10:g} l7,0 M{wide * 0.46:g},{y + 14:g} l6,3 M{wide * 0.74:g},-57 l4,3 M-6,-54 l7,1 M{-wide * 0.42:g},-55 l6,1 M{wide * 0.36:g},-55 l6,-1",
                3,
                ' stroke-opacity=".85"',
                spots,
            )
        )
    return [
        *out,
        _highlight(
            f"M{-wide * 0.66:.1f},-58 Q{-wide * 0.5:.1f},{y + 10:.1f} {-wide * 0.1:.1f},{y + 6:.1f}",
            3.4,
            0.5,
        ),
    ]


def _king(cap: str, stem: str) -> list[str]:
    """A king oyster: a thick pale stem as wide as its small flat brown cap."""
    stalk = "M-17,-72 Q-20,-36 -24,-12 Q-22,6 0,6 Q22,6 24,-12 Q20,-36 17,-72 Z"
    top = "M-32,-70 C-34,-88 -16,-96 0,-96 C16,-96 34,-88 32,-70 Q0,-58 -32,-70 Z"
    return [
        *parts.shaded(stalk, stem, 2.0),
        _line(
            "M-10,-62 Q-13,-30 -14,-8 M0,-60 L0,-6 M10,-62 Q12,-30 13,-10",
            1.2,
            ' stroke-opacity=".3"',
        ),
        *parts.rounded(top, cap, 2.0),
        _highlight("M-22,-80 Q-14,-89 0,-90", 3.4, 0.5),
    ]


def _mane(cap: str, stem: str) -> list[str]:
    """A lion's mane: one shaggy white ball of hanging spines, its foot at the origin."""
    rim = []
    for i in range(33):
        a = math.pi * 2 * i / 33
        r = 1.0 if i % 2 else 0.9
        rim.append(
            (
                62 * r * math.cos(a),
                -56 + 56 * r * math.sin(a) + (9 if i % 2 and math.sin(a) > 0 else 0),
            )
        )
    spines = " ".join(
        f"M{x + 3 * (row % 2):.0f},{y:.0f} q{x * 0.06:.1f},7 {x * 0.05:.1f},15"
        for row, y in enumerate(range(-96, -14, 11))
        for x in range(-52, 53, 9)
        if (x / 56) ** 2 + ((y + 50) / 48) ** 2 < 0.94
    )
    return [
        *parts.rounded(parts.poly(rim), cap, 2.0),
        _line(spines, 1.8, ' stroke-opacity=".55"', _shade(stem, 0.42)),
        _highlight("M-40,-78 Q-28,-100 -6,-103", 5, 0.8),
    ]


def mushroom(variety: str, stem: str) -> list[str]:
    """One mushroom of ``variety``, its foot at the origin; a plain oyster for one not listed."""
    pale = _tint(stem, 0.35)
    drawn = {
        "Pearl Oyster": lambda: _shelf("#b9b4ad", pale),
        "Shiitake": lambda: _dome("#7d5433", pale, 40, 6, "#ecd9b8"),
        "Chestnut": lambda: _dome("#a55a2a", pale, 32, 10),
        "King Oyster": lambda: _king("#96704c", pale),
        "Lion's Mane": lambda: _mane("#fbf7ee", stem),
    }
    return drawn[variety]() if variety in drawn else _shelf(_tint(stem, 0.3), pale)


#: Where a flush's mushrooms stand about its middle, back ones first: x, y, scale and lean.
FLUSH = (
    (-58, -34, 0.92, -26), (58, -34, 0.92, 26), (0, -52, 1.0, 0), (-84, 6, 0.86, -40), (84, 6, 0.86, 40),
    (-34, 2, 1.04, -12), (36, 2, 1.04, 13), (-62, 34, 0.84, -30), (62, 34, 0.84, 30), (0, 34, 1.08, 2),
)  # fmt: skip
MANE_FLUSH = ((-52, -2, 0.98, -8), (54, -4, 0.94, 8), (0, 48, 1.16, 0))


def flush(x: float, y: float, scale: float, variety: str, stem: str) -> str:
    """A flush of ``variety`` bursting out at (x, y)."""
    one = mushroom(variety, stem)
    laid = MANE_FLUSH if variety == "Lion's Mane" else FLUSH
    return parts.at(x, y, scale, 0, [parts.at(*spot, one, "mushroom") for spot in laid], "flush")


def _crumbs(d: str, step: float) -> list[str]:
    """The straw and sawdust of a block, over ``d``."""
    return [
        _line(
            pouch.hatch(d, 24, step),
            2.2,
            ' stroke-dasharray="7 13" stroke-opacity=".5"',
            _tint(SUBSTRATE, 0.6),
        ),
        _line(
            pouch.hatch(d, -38, step * 1.2),
            2.2,
            ' stroke-dasharray="6 16" stroke-opacity=".45"',
            _shade(SUBSTRATE, 0.5),
        ),
        _line(
            pouch.hatch(d, 80, step * 1.6),
            3.6,
            ' stroke-dasharray="4 22" stroke-opacity=".7"',
            "#f3ecdc",
        ),
    ]


# --------------------------------------------------------------------------
# What is sold
# --------------------------------------------------------------------------


def mushroom_box(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A ready-seeded card box, its front opened, the mushrooms growing out of it."""
    front = "M44,96 L318,96 L318,358 L44,358 Z"
    side = "M318,96 L362,72 L362,330 L318,358 Z"
    top = "M44,96 L88,72 L362,72 L318,96 Z"
    hole = pouch.box(74, 142, 288, 304, 10)
    flap = "M82,304 L280,304 L292,344 L70,344 Z"
    return [
        *parts.stage(358, 160),
        *pouch.cloth(front, KRAFT, 3.0),
        _path(side, _shade(KRAFT, 0.26), 3.0),
        _path(top, _tint(KRAFT, 0.28), 3.0),
        _line("M66,84 L340,84", 7, ' stroke-opacity=".5"', _tint(KRAFT, 0.6)),
        _path(hole, _shade(SUBSTRATE, 0.12), 2.4),
        *_crumbs(hole, 12),
        _dim("M74,152 Q74,142 84,142 L278,142 Q288,142 288,152 L288,166 L74,166 Z", 0.36),
        *pouch.patch(flap, _tint(KRAFT, 0.2), 5),
        _line("M90,310 L272,310", 1.6, ' stroke-dasharray="5 4"'),
        flush(186, 238, 1.06, variety, paint),
    ]


def mushroom_starter(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A boxed block: the wrapped block stands up out of its open box, a cross cut in the bag and
    the mushrooms coming through it."""
    block = "M72,78 Q74,56 98,52 L302,52 Q326,56 328,78 L332,300 L68,300 Z"
    box = "M40,262 L360,262 L350,358 L50,358 Z"
    neck = "M164,56 Q170,44 158,34 L242,34 Q230,44 236,56 Z"
    cross = "M120,104 L280,236 M280,104 L120,236"
    return [
        *parts.stage(358, 158),
        _path("M40,262 L72,236 L328,236 L360,262 Z", _shade(KRAFT, 0.4), 2.4),
        _path(neck, FILM, 2.0),
        _path(block, _tint(SUBSTRATE, 0.12), 2.6),
        *_crumbs(block, 13),
        _path(block, FILM, 2.6, ' fill-opacity=".34"'),
        pouch.over(block, "side"),
        _highlight("M88,84 Q92,70 106,66 M90,104 L92,226", 5, 0.75),
        _highlight("M312,92 L316,220", 3, 0.5),
        _line(cross, 7),
        _line(cross, 3.4, "", _shade(SUBSTRATE, 0.4)),
        flush(200, 182, 1.0, variety, paint),
        *pouch.cloth(box, KRAFT, 3.0),
        _highlight("M44,266 L356,266", 2.4, 0.6),
        _line("M200,268 L200,352", 1.6, ' stroke-opacity=".35"'),
    ]


def mushroom_bag(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A tall clear grow bag of seeded substrate, folded over at the top, cropping from a slit."""
    bag = "M66,84 Q60,220 58,334 Q60,358 84,358 L316,358 Q340,358 342,334 Q340,220 334,84 Z"
    fill_line = "M64,140 Q130,124 200,136 Q270,126 336,140 L342,334 Q340,358 316,358 L84,358 Q60,358 58,334 Z"
    fold = "M66,84 L78,34 L322,34 L334,84 Z"
    patch = pouch.box(162, 92, 238, 124, 5)
    return [
        *parts.stage(358, 150),
        _path(bag, FILM, 2.6),
        _path(fill_line, SUBSTRATE, 1.6),
        *_crumbs(fill_line, 13),
        _path(bag, FILM, 2.6, ' fill-opacity=".26"'),
        pouch.over(bag, "side"),
        *pouch.cloth(fold, _shade(FILM, 0.06), 2.4),
        _line("M76,46 L324,46 M70,76 L330,76", 1.8, ' stroke-dasharray="7 4" stroke-opacity=".7"'),
        _path(patch, "#ffffff", 1.6),
        _line(pouch.hatch(patch, 45, 6), 1, ' stroke-opacity=".4"'),
        _highlight("M80,104 Q76,220 76,330", 6, 0.7),
        _highlight("M322,110 Q326,220 326,320", 3.4, 0.5),
        _line("M112,262 Q200,274 288,262", 6),
        flush(200, 246, 1.12, variety, paint),
    ]


def mushroom_block(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A bare block of pre-seeded substrate, mushrooms growing from its top and its face."""
    face = "M40,190 Q42,180 52,180 L294,180 Q304,180 304,190 L304,346 Q304,358 292,358 L52,358 Q40,358 40,346 Z"
    side = "M304,184 L362,150 L362,320 L304,356 Z"
    top = "M44,182 L104,148 L362,148 L302,182 Z"
    return [
        *parts.stage(358, 165),
        _path(side, _shade(SUBSTRATE, 0.3), 2.8),
        *_crumbs(side, 12),
        _path(top, _tint(SUBSTRATE, 0.3), 2.8),
        *_crumbs(top, 10),
        *pouch.cloth(face, SUBSTRATE, 2.8),
        *_crumbs(face, 12),
        flush(214, 146, 0.74, variety, paint),
        flush(166, 282, 0.86, variety, paint),
    ]


def mushroom_log(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """A seeded hardwood log on its side, mushrooms along its back and its face."""
    bark = fill.accent
    body = "M74,164 Q180,150 318,158 L318,344 Q190,360 74,350 Q30,340 30,256 Q30,174 74,164 Z"
    end = parts.ellipse(318, 251, 50, 93)
    grain = (
        "M52,196 Q120,186 180,196 T282,192 M40,226 Q100,218 150,228 T270,222 M36,256 Q110,250 170,258 T266,254 "
        "M40,288 Q96,282 160,290 T270,284 M52,316 Q120,310 190,320 T280,314 M84,338 Q150,334 210,342 T290,336"
    )
    spots: tuple[tuple[float, float, float, float], ...] = (
        (86, 184, 0.92, -14),
        (150, 172, 1.08, -4),
        (216, 172, 1.0, 6),
        (280, 176, 0.9, 12),
        (118, 258, 0.96, -8),
        (222, 268, 1.02, 6),
        (172, 330, 0.86, 0),
        (74, 330, 0.78, -10),
    )
    one = mushroom(variety, paint)
    if variety == "Lion's Mane":
        spots = tuple((x, y, s * 0.72, lean) for x, y, s, lean in spots)
    return [
        *parts.stage(356, 165),
        _path(body, bark, 3.0),
        _line(grain, 5, ' stroke-opacity=".4"', _shade(bark, 0.6)),
        _line(
            grain.replace("M", "M", 1),
            1.8,
            ' stroke-dasharray="18 9" stroke-opacity=".8"',
            _tint(bark, 0.45),
        ),
        _dim("M36,290 Q180,306 318,300 L318,344 Q190,360 74,350 Q44,342 36,290 Z", 0.28),
        _lit("M62,176 Q180,160 318,168 L318,190 Q180,180 44,200 Z", 0.2),
        *parts.rounded(end, "#dcbb8a", 3.0),
        *[
            _line(parts.ellipse(318, 251, 50 * t, 93 * t), 1.8, ' stroke-opacity=".55"', "#8a6234")
            for t in (0.84, 0.66, 0.48, 0.3, 0.12)
        ],
        _line("M318,251 L342,196 M318,251 L296,318", 1.8, ' stroke-opacity=".6"', "#6b4a26"),
        *[parts.at(*spot, one, "mushroom") for spot in spots],
    ]


#: The dowels' grid: columns, rows, and the corner the variety's picture card takes from it.
ACROSS, DEEP, CARD_COLUMNS, CARD_ROWS = 5, 12, 2, 5


def spawn_dowels(paint: str, fill: Fill, label: str | None, variety: str = "") -> list[str]:
    """Fifty grooved beech dowels grown through with white spawn, and a card with their mushroom."""
    peg = pouch.box(-33, -11, 33, 11, 5)
    grooves = " ".join(f"M{x},-10 L{x + 9},10" for x in range(-26, 20, 9))
    dowel = [
        _dim(pouch.box(-31, -7, 36, 15, 5), 0.2),
        *pouch.cloth(peg, BEECH, 1.8),
        _line(grooves, 2.2, ' stroke-opacity=".6"', _shade(BEECH, 0.45)),
        _line(
            "M-27,-3 q5,-4 9,1 t10,0 M4,5 q6,-5 11,-1 t9,-2", 3.6, ' stroke-opacity=".9"', "#fdfbf4"
        ),
        _highlight("M-28,-7 L26,-7", 2.2, 0.6),
    ]
    pegs = parts.Stamp(dowel)
    out = [*parts.stage(360, 160), pegs.defs]
    for row in range(DEEP):
        for column in range(ACROSS):
            if row < CARD_ROWS and column < CARD_COLUMNS:
                continue
            turn = (47 * (5 * row + column)) % 17 - 8
            out.append(pegs.at(63 + 68.5 * column, 44 + 27.6 * row, 1.0, turn, "dowel"))
    one = mushroom(variety, paint)
    pair = [parts.at(74, 148, 0.92, -8, one), parts.at(118, 152, 1.0, 8, one)]
    return [
        *out,
        parts.tag(
            30,
            32,
            130,
            134,
            pair if variety != "Lion's Mane" else [parts.at(95, 156, 0.92, 0, one)],
        ),
    ]


DRAWINGS = {
    "mushroom bag": mushroom_bag,
    "mushroom block": mushroom_block,
    "mushroom box": mushroom_box,
    "mushroom log": mushroom_log,
    "mushroom starter": mushroom_starter,
    "spawn dowels": spawn_dowels,
}
