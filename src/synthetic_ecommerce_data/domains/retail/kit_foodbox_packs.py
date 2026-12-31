"""The packs of the food boxes, each as it is sold (gen#1195).

A roll of biscuits with some of them before it, a cereal bar's wrapper, a gable-top juice carton,
and cartons of cereal, porridge, free from bakes, pasta, frozen potatoes and snack bars. Each is
printed with its own food (:mod:`foodbox_looks` reads which from the record), in the record's
color, with the brand's mark and a band in the brand's color. ``one`` draws one item of a
multipack: a bare roll, a sachet of porridge, a wrapped slice.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_foodbox_foods as foods
from synthetic_ecommerce_data.domains.retail import kit_foodbox_fruit as fruit
from synthetic_ecommerce_data.domains.retail import kit_foodbox_pasta as pasta
from synthetic_ecommerce_data.domains.retail.foodbox_looks import LONG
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
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc
from synthetic_ecommerce_data.domains.retail.kit_foodbox_foods import Piece
from synthetic_ecommerce_data.domains.retail.kit_foodbox_parts import (
    CREAM,
    GREY,
    carton,
    crimped,
    crowd,
    edges,
    house,
    ink_on,
    inside,
    lit,
    names,
    poly,
    put,
    say,
    seal,
    side_print,
    slab,
    stage,
    weight,
)

#: One thing printed on a pack: x, y, size, turn and the piece.
Placed = tuple[float, float, float, float, Piece]


def _soft(color: str) -> str:
    """The small lettering on ``color``."""
    return "#f1ece0" if ink_on(color) != INK else GREY


def _lay(x: float, y: float, k: float, things: tuple[Placed, ...]) -> list[str]:
    """``things``, placed about their own middle, set down at (x, y) at ``k`` of their size."""
    return [part for dx, dy, size, turn, piece in things for part in put(x + dx * k, y + dy * k, size * k, piece(), turn)]


def _print(d: str, color: str, opacity: float = 1) -> str:
    """A printed shape with no outline."""
    return f'<path d="{d}" fill="{color}" fill-opacity="{opacity:g}"/>'


# --------------------------------------------------------------------------
# Biscuits
# --------------------------------------------------------------------------

#: Each biscuit, its flavor's color, and whether it is an oblong.
BISCUITS: dict[str, tuple[Piece, str, bool]] = {
    "chocolate chip": (foods.chocolate_chip, "#7a4a2a", False),
    "chocolate orange": (foods.chocolate_orange, "#e8791a", False),
    "ginger snap": (foods.ginger_snap, "#b5561c", False),
    "shortbread": (foods.shortbread, "#b0243a", True),
    "orange shortbread": (foods.petticoat, "#ee8f1c", False),
    "oat coconut": (foods.oat_coconut, "#3c8a7a", False),
    "lemon puff": (foods.lemon_puff, "#d8b400", True),
    "chocolate digestive": (foods.chocolate_digestive, "#4a2a86", False),
    "orange sandwich": (foods.orange_sandwich, "#f08a1c", False),
}


def _biscuits(food: str, places: list[tuple[float, float, float, float]]) -> list[str]:
    """The biscuit at each of ``places``, the first of them on the wrapper."""
    return crowd("biscuit", [BISCUITS[food][0]()], places)


def _roll(y: float, base: str, name: str, label: str | None, food: str, size: str, brand: str, *loose: tuple[float, float, float, float]) -> list[str]:
    """A flow-wrapped roll lying on its side, its middle at ``y``: the biscuits show as ridges
    under the film, and the wrapper is sealed flat at both ends. ``loose`` are the places of the
    biscuits before it."""
    _, tone, oblong = BISCUITS[food]
    h = 62.0
    body = (
        f"M52,{y - 40} Q58,{y - h} 76,{y - h} L324,{y - h} Q342,{y - h} 348,{y - 40} "
        f"L348,{y + 40} Q342,{y + h} 324,{y + h} L76,{y + h} Q58,{y + h} 52,{y + 40} Z"
    )
    ridges = " ".join(f"M{x},{y - h + 2} Q{x - 9},{y} {x},{y + h - 2}" for x in range(78, 330, 14))
    gathers = " ".join(f"M52,{y + d} Q66,{y + d * 1.1:.1f} 78,{y + d * 1.4:.1f} M348,{y + d} Q334,{y + d * 1.1:.1f} 322,{y + d * 1.4:.1f}" for d in (-28, -14, 0, 14, 28))
    window = _disc(284, y - 2, 48, 46)
    show = (284, y - 2, 0.66 if oblong else 0.8, -24 if oblong else 0)
    ink = ink_on(base)
    return [
        *crimped(53, y - 42, y + 42, -25, base),
        *crimped(347, y - 42, y + 42, 25, base),
        _path(body, base),
        _print(f"M55,{y + 38} L345,{y + 38} Q340,{y + 53} 332,{y + 56} L68,{y + 56} Q60,{y + 53} 55,{y + 38} Z", tone),
        _line(ridges, 5, ' stroke-opacity=".1"', "#000000"),
        _line(ridges, 1.6, ' stroke-opacity=".22" transform="translate(-4 0)"', "#ffffff"),
        _path(window, CREAM, LW_DETAIL),
        *_biscuits(food, [show, *loose]),
        *seal(brand, 94, y - 8, 42),
        f'<path d="{body}" fill="url(#foodbox-roll)"/>',
        _line(gathers, 1.4, ' stroke-opacity=".35"', "#000000"),
        _highlight(f"M84,{y - 54} L316,{y - 54}", 5, 0.4),
        *say(names(name, label, 27, ink, 12, _soft(base)), 118, y - 48, 114, 84),
        *([_word(size, 200, y + 47, 60, 15, ink_on(tone))] if size else []),
    ]


def biscuit_roll(
    paint: str, fill: Fill, label: str | None, food: str = "chocolate chip", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A roll of biscuits, some of them lying before it; of a multipack, one bare roll."""
    y, ahead = 200.0, []
    if not one and BISCUITS[food][2]:
        y, ahead = 116.0, [(114, 226, 1.36, -6), (288, 230, 1.36, 5), (112, 304, 1.36, 4), (287, 306, 1.36, -4)]
    elif not one:
        y, ahead = 122.0, [(86, 266, 1.18, -8), (314, 266, 1.18, 14), (200, 272, 1.18, 0)]
    drop = 38 if BISCUITS[food][2] else 60
    shadows = [part for x, foot, _, _ in ahead for part in stage(foot + drop, 60, x)[1:]]
    return [*stage(y + 65, 160), *shadows, *_roll(y, fill.base, name, label, food, size, brand, *ahead)]


# --------------------------------------------------------------------------
# Cereal bars
# --------------------------------------------------------------------------

#: Each bar's flavor color, and what lies about the bar on its wrapper.
BAR_FLAVORS: dict[str, tuple[str, tuple[Placed, ...]]] = {
    "oat and honey": ("#e0941a", ((34, -12, 0.5, 0, fruit.honey), (-44, 14, 0.4, 20, fruit.oat_ear))),
    "honey": ("#e0941a", ((36, -12, 0.52, 0, fruit.honey),)),
    "chocolate chip": ("#5a3018", ((-34, 20, 0.3, -20, fruit.chip), (30, -22, 0.36, 14, fruit.chip), (50, 14, 0.28, 40, fruit.chip))),
    "peanut butter": ("#c4722a", ((30, -20, 0.44, -14, fruit.peanut), (-36, 20, 0.4, 24, fruit.peanut))),
    "apple and cinnamon": ("#a8302a", ((32, -16, 0.44, 0, fruit.apple), (-34, 20, 0.42, -14, fruit.cinnamon))),
    "coconut and cashew": ("#3c8a7a", ((34, -16, 0.46, 0, fruit.coconut), (-38, 18, 0.32, 0, fruit.cashew), (46, 20, 0.28, 60, fruit.cashew))),
    "lemon and poppy": ("#c9a500", ((32, -16, 0.42, -14, fruit.lemon), (-34, 18, 0.44, 0, fruit.poppy))),
    "banana": ("#d8a800", ((30, -20, 0.5, -10, fruit.banana), (-38, 18, 0.32, 0, fruit.banana_slice))),
    "strawberry": ("#c8283a", ((36, -14, 0.44, 12, fruit.strawberry), (-38, 18, 0.32, -14, fruit.strawberry))),
    "oat": ("#a8782a", ((-40, 10, 0.44, 20, fruit.oat_ear), (40, -10, 0.44, -20, fruit.oat_ear))),
}  # fmt: skip


def _bar_picture(food: str, x: float, y: float, k: float) -> list[str]:
    """The baked bar with its flavor about it."""
    return [*put(x, y, 0.72 * k, foods.oat_bar(food), -16), *_lay(x, y, k, BAR_FLAVORS[food][1])]


def bar_wrapper(
    paint: str, fill: Fill, label: str | None, food: str = "oat", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """One cereal bar in its flow wrapper, crimped at both ends."""
    base, tone = fill.base, BAR_FLAVORS[food][0]
    body = "M46,157 Q200,152 354,157 L354,243 Q200,248 46,243 Z"
    ink = ink_on(base)
    return [
        stage(246, 160)[0],
        *crimped(47, 157, 243, -21, base),
        *crimped(353, 157, 243, 21, base),
        _path(body, base),
        _print("M238,154 C218,182 262,212 234,246 L354,243 L354,157 Z", _tint(base, 0.72)),
        _line("M238,154 C218,182 262,212 234,246", 5, "", tone),
        *_bar_picture(food, 297, 200, 0.94),
        *seal(brand, 73, 187, 36),
        f'<path d="{body}" fill="url(#foodbox-roll)" fill-opacity=".7"/>',
        _highlight("M54,164 Q200,159 346,164", 3, 0.5),
        *([_word(size, 73, 222, 40, 15, ink)] if size else []),
        *say(names(name, label, 24, ink, 12, _soft(base)), 94, 165, 134, 72),
    ]


# --------------------------------------------------------------------------
# Juice
# --------------------------------------------------------------------------

_citrus = lambda rind, flesh, bits=False: lambda: fruit.cut_citrus(rind, flesh, bits)  # noqa: E731
_GREEN, _RUSSET = "#8ab832", "#c89a2c"

#: Each juice's color and the fruit on its carton, within about 70 of its middle.
JUICES: dict[str, tuple[str, tuple[Placed, ...]]] = {
    "orange": ("#f59a1c", ((-24, -8, 0.82, 0, fruit.orange), (28, 14, 0.76, 0, _citrus("#f08a1c", "#f7a823")))),
    "orange with bits": ("#ee8412", ((-22, 2, 0.98, 0, _citrus("#ee7f14", "#f59a1c", True)), (38, 14, 0.6, 30, _citrus("#ee7f14", "#f59a1c", True)), (30, -34, 0.24, 0, fruit.drop))),
    "blood orange": ("#c02a2c", ((-24, -8, 0.82, 0, lambda: fruit.orange("#d8571c")), (28, 14, 0.76, 0, _citrus("#d8571c", "#b3202c")))),
    "apple": ("#d8a62a", ((-24, -6, 0.82, -6, fruit.apple), (30, 12, 0.74, 8, fruit.cut_apple))),
    "cloudy apple": ("#d9bd62", ((-26, -6, 0.82, -6, lambda: fruit.apple(_GREEN, "#d8d05a")), (30, 12, 0.74, 8, lambda: fruit.cut_apple(_GREEN)))),
    "pineapple": ("#f2c022", ((-22, 8, 0.82, -8, fruit.pineapple), (30, 20, 0.66, 0, fruit.pineapple_ring))),
    "coconut water": ("#cfe4ea", ((-8, 2, 1.06, -6, fruit.coconut), (48, -26, 0.36, 0, fruit.drop), (58, 14, 0.24, 0, fruit.drop))),
    "red grape": ("#6a1a3a", ((0, 0, 1.06, 0, lambda: fruit.grapes("#6a1a3a")),)),
    "white grape": ("#d9d27a", ((0, 0, 1.06, 0, lambda: fruit.grapes("#c3cf5c")),)),
    "strawberry and banana": ("#e8707e", ((8, -22, 1.0, -8, fruit.banana), (-28, 14, 0.74, -10, fruit.strawberry), (30, 22, 0.6, 12, fruit.strawberry))),
    "plain": ("#f0b03a", ((0, 0, 0.8, 0, fruit.drop),)),
}  # fmt: skip


def juice_carton(
    paint: str, fill: Fill, label: str | None, food: str = "plain", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A gable-top carton with a screw cap on its roof, printed with its fruit over its juice."""
    base = fill.base
    juice, fruits = JUICES[food]
    trim = house(brand, base)
    x, y, w, foot, dx, dy = 82.0, 124.0, 166.0, 362.0, 70.0, 26.0
    r = x + w
    front = slab(x, y, w, foot - y)
    right = poly((r, y), (r + dx, y - dy), (r + dx, foot - dy), (r, foot))
    roof = poly((x, y), (x + dx / 2, 66), (r + dx / 2, 66), (r, y))
    gable = poly((r, y), (r + dx / 2, 66), (r + dx, y - dy))
    fin = poly((x + dx / 2, 66), (x + dx / 2, 38), (r + dx / 2, 38), (r + dx / 2, 66))
    wave = f"M{x},316 C{x + 40},296 {x + 80},334 {r - 40},312 Q{r - 16},302 {r},308 L{r},{foot} L{x},{foot} Z"
    wave_side = poly((r, 308), (r + dx, 308 - dy), (r + dx, foot - dy), (r, foot))
    ink = ink_on(base)
    cap = [
        _path("M146,92 L146,76 A20,9 0 0 1 186,76 L186,92 A20,9 0 0 1 146,92 Z", _shade(trim, 0.12), LW_DETAIL),
        _path(_disc(166, 76, 20, 9), _tint(trim, 0.2), LW_DETAIL),
        _line("M151,82 L151,97 M157,85 L157,100 M166,86 L166,101 M175,85 L175,100 M181,82 L181,97", 1.4, ' stroke-opacity=".4"', "#000000"),
        _highlight("M152,75 Q160,70 172,71", 2.4, 0.8),
    ]
    return [
        *stage(foot, 122, 206),
        _path(right, _shade(base, 0.26)),
        _path(wave_side, _shade(juice, 0.26), LW_DETAIL),
        *side_print(r, y, dx, dy, foot - y - 40, _shade(base, 0.5)),
        f'<path d="{right}" fill="url(#foodbox-face)"/>',
        _path(gable, _shade(base, 0.36)),
        _line(f"M{r + dx / 2},66 L{r + dx * 0.42:.1f},{y - dy * 0.42:.1f}", 1.4, ' stroke-opacity=".5"'),
        _path(front, paint),
        _path(wave, juice, LW_DETAIL),
        _highlight(f"M{x + 6},318 C{x + 42},300 {x + 82},338 {r - 38},316", 3, 0.6),
        *_lay(x + w / 2 - 2, 260, 0.92, fruits),
        *say(names(name, label, 32, ink, 10, _soft(base)), x + 6, y + 4, w - 12, 72),
        *weight(size, x + w / 2, foot - 18, 62, CREAM),
        f'<path d="{front}" fill="url(#foodbox-face)"/>',
        _path(roof, _tint(base, 0.24)),
        f'<path d="{roof}" fill="url(#foodbox-face)"/>',
        _path(fin, trim),
        _line(f"M{x + dx / 2 + 4},46 L{r + dx / 2 - 4},46 M{x + dx / 2 + 4},58 L{r + dx / 2 - 4},58", 1.2, ' stroke-opacity=".5"', "#ffffff"),
        *seal(brand, 232, 94, 40),
        *cap,
        *edges(x, y, w, foot - y),
    ]


# --------------------------------------------------------------------------
# Breakfast
# --------------------------------------------------------------------------


def cereal_box(
    paint: str, fill: Fill, label: str | None, food: str = "granola", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A tall cereal box: the brand's header, the name, and a bowl of that cereal with milk."""
    base, trim = fill.base, house(brand, fill.base)
    x, y, w, h, dx, dy = 70.0, 58.0, 214.0, 300.0, 46.0, 26.0
    ink = ink_on(base)
    header = f"M{x},{y} L{x + w},{y} L{x + w},{y + 40} Q{x + w * 0.75},{y + 26} {x + w / 2},{y + 40} T{x},{y + 40} Z"
    return [
        *stage(y + h, 140),
        *carton(x, y, w, h, dx, dy, paint, base),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        _path(header, trim, LW_DETAIL),
        *say(names(name, label, 40, ink, 9, _soft(base)), x + 8, y + 58, w - 16, 104),
        _print(_disc(x + w / 2, y + 226, 98, 66), _tint(base, 0.5), 0.75),
        *put(x + w / 2 - 2, y + 224, 0.88, foods.bowl(trim, foods.cereal(food))),
        *seal(brand, x + w / 2, y + 34, 48),
        *weight(size, x + w - 40, y + h - 16, 62, CREAM),
        *edges(x, y, w, h),
    ]


def _sachet(base: str, label: str | None, food: str, name: str, size: str, brand: str) -> list[str]:
    """A paper sachet of porridge, sealed at its top and foot."""
    trim = house(brand, base)
    body = "M132,88 L268,88 Q264,200 268,312 L132,312 Q136,200 132,88 Z"
    seams = [slab(130, 84, 140, 18, 2), slab(130, 298, 140, 18, 2)]
    ribs = " ".join(f"M{px},{py} l0,12" for px in range(137, 268, 7) for py in (87, 301))
    ink = ink_on(base)
    return [
        *stage(316, 72),
        _path(body, base),
        _print("M134,222 Q200,200 266,222 L267.5,300 L132.5,300 Z", trim),
        *[_path(d, _tint(base, 0.2), 2) for d in seams],
        _line(ribs, 1.3, ' stroke-opacity=".35"', "#000000"),
        *seal(brand, 200, 124, 34),
        *put(200, 244, 0.54, foods.bowl(_tint(trim, 0.3), foods.PORRIDGES[food](), spoon=False)),
        f'<path d="{body}" fill="url(#foodbox-face)"/>',
        *say(names(name, label, 25, ink, 11, _soft(base)), 140, 143, 120, 64),
        *([_word(size, 200, 289, 40, 15, ink_on(trim))] if size else []),
        _highlight("M141,108 Q144,200 141,294", 4, 0.45),
    ]


def porridge_box(
    paint: str, fill: Fill, label: str | None, food: str = "original", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A squat box of oats: ears of oats about its name, and a steaming bowl of its porridge; of a
    multipack, one sachet."""
    base, trim = fill.base, house(brand, fill.base)
    if one:
        return _sachet(base, label, food, name, size, brand)
    x, y, w, h, dx, dy = 58.0, 82.0, 232.0, 274.0, 52.0, 28.0
    panel = f"M{x + 34},{y + 116} L{x + 34},{y + 56} Q{x + w / 2},{y - 8} {x + w - 34},{y + 56} L{x + w - 34},{y + 116} Q{x + w / 2},{y + 134} {x + 34},{y + 116} Z"
    table = f"M{x},{y + 184} Q{x + w / 2},{y + 160} {x + w},{y + 184} L{x + w},{y + h} L{x},{y + h} Z"
    return [
        *stage(y + h, 146),
        *carton(x, y, w, h, dx, dy, paint, base),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        *put(x + 31, y + 62, 0.7, fruit.oat_ear(), -14),
        *put(x + w - 31, y + 62, 0.7, fruit.oat_ear(), 14),
        _path(panel, CREAM, LW_DETAIL),
        *say(names(name, label, 32, INK, 11), x + 40, y + 42, w - 80, 78),
        _path(table, trim, LW_DETAIL),
        *put(x + w / 2, y + 148, 0.72, foods.steam()),
        *put(x + w / 2, y + 200, 0.86, foods.bowl(_tint(trim, 0.35), foods.PORRIDGES[food]())),
        *seal(brand, x + w / 2, y + 26, 40),
        *weight(size, x + w - 42, y + h - 18, 64, CREAM),
        *edges(x, y, w, h),
    ]


# --------------------------------------------------------------------------
# Free from bakes
# --------------------------------------------------------------------------

BAKES: dict[str, Piece] = {
    "brownie": foods.brownie,
    "lemon slice": foods.lemon_slice,
    "orange shortbread": foods.petticoat,
    "oat cookie": foods.oat_cookie,
}
#: What is told of a bake's flavor beside it.
BAKE_FLAVORS: dict[str, tuple[Placed, ...]] = {
    "brownie": ((-44, 40, 0.3, -16, fruit.chip), (52, 40, 0.24, 20, fruit.chip)),
    "lemon slice": ((44, -40, 0.42, 0, _citrus("#f4d02f", "#f9e27a")),),
    "orange shortbread": ((46, -34, 0.44, 0, _citrus("#f08a1c", "#f7a823")),),
    "oat cookie": ((50, -26, 0.56, 24, fruit.oat_ear),),
}


def _portion(base: str, label: str | None, food: str, name: str, size: str, brand: str) -> list[str]:
    """One bake in its own small wrapper."""
    trim = house(brand, base)
    body = "M104,92 Q200,84 296,92 L296,308 Q200,316 104,308 Z"
    ink = ink_on(base)
    return [
        *stage(314, 110),
        *crimped(105, 92, 308, -22, base),
        *crimped(295, 92, 308, 22, base),
        _path(body, base),
        _print("M104,92 Q200,84 296,92 L296,126 Q200,118 104,126 Z", trim),
        _path(_disc(200, 246, 74, 50), CREAM, LW_DETAIL),
        *put(200, 246, 0.84, BAKES[food]()),
        f'<path d="{body}" fill="url(#foodbox-face)"/>',
        _highlight("M112,98 Q200,91 288,98", 3, 0.55),
        _word("FREE FROM", 214, 108, 140, 18, ink_on(trim)),
        *seal(brand, 128, 116, 38),
        *say(names(name, label, 28, ink, 14, _soft(base)), 116, 130, 168, 60),
        *([_word(size, 272, 296, 40, 16, ink)] if size else []),
    ]


def free_from_box(
    paint: str, fill: Fill, label: str | None, food: str = "oat cookie", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A wide bakery carton with three of its bakes pictured; of a multipack, one wrapped bake."""
    base, trim = fill.base, house(brand, fill.base)
    if one:
        return _portion(base, label, food, name, size, brand)
    x, y, w, h, dx, dy = 32.0, 122.0, 290.0, 208.0, 46.0, 36.0
    ink = ink_on(base)
    three = [(-24.0, -24.0, 0.84, -8.0), (28.0, 0.0, 0.84, 6.0), (-20.0, 28.0, 0.88, 0.0)]
    return [
        *stage(y + h, 164, 196),
        *carton(x, y, w, h, dx, dy, paint, base),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        _path(slab(x, y, w, 42), trim, LW_DETAIL),
        _word("FREE FROM", x + 156, y + 21, 170, 25, ink_on(trim)),
        _path(f"M{x + w},{y + 42} L{x + w},{y + h} L{x + 122},{y + h} C{x + 160},{y + 160} {x + 96},{y + 104} {x + 138},{y + 42} Z", _tint(base, 0.78), LW_DETAIL),
        *crowd("bake", [BAKES[food]()], [(x + 214 + u, y + 126 + v, k, turn) for u, v, k, turn in three]),
        *_lay(x + 214, y + 126, 1.12, BAKE_FLAVORS[food]),
        *seal(brand, x + 32, y + 40, 50),
        *say(names(name, label, 32, ink, 10, _soft(base)), x + 8, y + 68, 116, 100),
        *weight(size, x + 44, y + h - 20, 64, CREAM),
        *edges(x, y, w, h),
    ]


# --------------------------------------------------------------------------
# Pasta
# --------------------------------------------------------------------------


def _pasta_name(name: str) -> str:
    """The shape's name before what it is made of: "Penne Durum Wheat Pasta" is Penne."""
    for word in (" Durum", " Organic", " Pasta"):
        name = name.split(word)[0]
    return name


def _pasta_words(name: str, label: str | None, size: float, ink: str, soft: str) -> list[tuple[str, float, str]]:
    shape = _pasta_name(name)
    made = name.removeprefix(shape).strip() or (label or "")
    long = max(len(word) for word in shape.split() or [""]) > 9
    rows = names(shape, None, size * (0.86 if long else 1), ink, 10)
    return rows + ([(made, size * 0.44, soft)] if made else [])


def pasta_box(
    paint: str, fill: Fill, label: str | None, food: str = "penne", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A pasta carton with a window on its shape. A 1kg one is as tall as the 500g and deeper. Long
    pasta comes in a slim box, laid on its side with some of its strands before it."""
    base, trim = fill.base, house(brand, fill.base)
    color = pasta.INKED if "Black" in name else pasta.DURUM
    ink, soft = ink_on(base), _soft(base)
    if food in LONG:
        x, y, w, h, dx, dy = 30.0, 80.0, 308.0, 120.0, 34.0, 32.0
        window = slab(x + 144, y + 20, 150, 80, 10)
        return [
            *stage(y + h, 160, 194),
            *carton(x, y, w, h, dx, dy, paint, base),
            _path(slab(x, y, 12, h), trim, LW_DETAIL),
            *inside("long-window", window, [_print(window, _shade(color, 0.6)), *pasta.strands(food, color, x + 130, x + 312, y + 16, y + 104)]),
            _line(window, 2.4),
            _highlight(f"M{x + 156},{y + 28} L{x + 260},{y + 28}", 5, 0.4),
            *seal(brand, x + 38, y + 26, 36),
            *say(_pasta_words(name, label, 28, ink, soft), x + 18, y + 42, 122, 62),
            *weight(size, x + 104, y + 24, 56, CREAM),
            *edges(x, y, w, h),
            *stage(322, 168)[1:],
            *pasta.strands(food, color, 28, 372, 226, 318, "loose"),
        ]
    kilo = size == "1kg"
    w, h, dx, dy = 216.0, 292.0, 76.0 if kilo else 44.0, 36.0 if kilo else 26.0
    x, y = 200 - (w + dx) / 2, 358 - h
    window = slab(x + 20, y + 142, w - 40, 112, 14)
    return [
        *stage(y + h, 142),
        *carton(x, y, w, h, dx, dy, paint, base),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        _path(slab(x, y, w, 16), trim, LW_DETAIL),
        *seal(brand, x + w / 2, y + 32, 48),
        *say(_pasta_words(name, label, 40, ink, soft), x + 10, y + 58, w - 20, 76),
        *inside("window", window, [_print(window, _shade(color, 0.5)), *pasta.heap(food, color, x + 20, y + 142, w - 40, 112)]),
        _line(window, 2.6),
        _highlight(f"M{x + 32},{y + 240} L{x + 32},{y + 160} Q{x + 33},{y + 153} {x + 42},{y + 153}", 5, 0.5),
        *weight(size, x + w / 2, y + h - 19, 66, CREAM),
        *edges(x, y, w, h),
    ]


# --------------------------------------------------------------------------
# Frozen potatoes
# --------------------------------------------------------------------------


def chips_box(
    paint: str, fill: Fill, label: str | None, food: str = "straight", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A broad carton of frozen potatoes, a heap of its own cut on a plate across the front."""
    base, trim = fill.base, house(brand, fill.base)
    x, y, w, h, dx, dy = 44.0, 88.0, 266.0, 258.0, 46.0, 30.0
    plate = _disc(x + w / 2, y + 206, 118, 34)
    top = f"M{x},{y} L{x + w},{y} L{x + w},{y + 92} Q{x + w / 2},{y + 118} {x},{y + 92} Z"
    flavor: tuple[Placed, ...] = {
        "bites": ((-104, 42, 0.42, 0, fruit.garlic), (100, 40, 0.42, -20, fruit.sprig)),
        "wedges": ((102, 44, 0.4, -20, fruit.sprig),),
    }.get(food, ())
    return [
        *stage(y + h, 156),
        *carton(x, y, w, h, dx, dy, paint, base),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        _path(top, trim, LW_DETAIL),
        *seal(brand, x + 36, y + 42, 50),
        *say(names(name, label, 34, ink_on(trim), 14, _soft(trim)), x + 64, y + 6, w - 74, 82),
        _path(plate, "#f4f1ea", 2),
        _path(_disc(x + w / 2, y + 204, 98, 25), "#ffffff", 1.2, stroke="#b8b0a0"),
        *put(x + w / 2, y + 164, 0.98, foods.heap(food)),
        *_lay(x + w / 2, y + 180, 1, flavor),
        *weight(size, x + w - 42, y + h - 17, 62, CREAM),
        *edges(x, y, w, h),
    ]


# --------------------------------------------------------------------------
# Snack bars
# --------------------------------------------------------------------------


def _standing(x: float, y: float, w: float, h: float, base: str, tone: str) -> list[str]:
    """A wrapped bar standing in its box, its top end sealed and its flavor's color round it."""
    d = slab(x, y + 14, w, h - 14, 4)
    teeth = " ".join(f"L{x + 3 + (w - 6) * i / 8:.1f},{y + (4 if i % 2 else 0):.1f}" for i in range(9))
    return [
        _path(f"M{x + 3},{y + 16} {teeth} L{x + w - 3},{y + 16} Z", _tint(base, 0.25), 1.8),
        *lit(d, base, _print(slab(x + 1, y + 26, w - 2, 9), tone), width=2.4),
        _highlight(f"M{x + 7},{y + 22} L{x + 7},{y + h - 6}", 3, 0.5),
    ]


def snack_bar_box(
    paint: str, fill: Fill, label: str | None, food: str = "oat", name: str = "", size: str = "",
    brand: str = "", one: str = "", holds: str = "",
) -> list[str]:  # fmt: skip
    """A box of oat bars. Where the record says how many it holds, its lid is off and that many
    wrapped bars stand in it; else it is closed, and pictures its bar."""
    base, trim = fill.base, house(brand, fill.base)
    tone = BAR_FLAVORS[food][0]
    ink = ink_on(base)
    x, w, dx = 36.0, 280.0, 48.0
    if not holds:
        y, h, dy = 118.0, 212.0, 36.0
        return [
            *stage(y + h, 162, 196),
            *carton(x, y, w, h, dx, dy, paint, base),
            *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
            _path(slab(x, y, w, 14), trim, LW_DETAIL),
            _path(f"M{x},{y + 104} Q{x + w / 2},{y + 84} {x + w},{y + 104} L{x + w},{y + h} L{x},{y + h} Z", _tint(base, 0.6), LW_DETAIL),
            *_bar_picture(food, x + w / 2, y + 152, 1.62),
            *seal(brand, x + 36, y + 46, 48),
            *say(names(name, label, 34, ink, 12, _soft(base)), x + 64, y + 18, w - 72, 68),
            *edges(x, y, w, h),
        ]
    y, h, dy, count = 176.0, 176.0, 34.0, int(holds)
    pitch = (w + 4) / count
    tops = [(x + 14 + pitch * i, y - 124 - (i % 2) * 6) for i in range(count)]
    bars = [part for u, v in tops for part in _standing(u, v, pitch - 6, 150, _mix(base, "#ffffff", 0.35), tone)]
    flavor = crowd("flavor", [BAR_FLAVORS[food][1][0][4]()], [(u + (pitch - 6) / 2, v + 62, 0.42, 0) for u, v in tops])
    hollow = poly((x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y))
    front = f"M{x},{y} L{x + w * 0.2},{y} Q{x + w / 2},{y + 40} {x + w * 0.8},{y} L{x + w},{y} L{x + w},{y + h} L{x},{y + h} Z"
    right = poly((x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h))
    return [
        *stage(y + h, 162, 196),
        _path(hollow, _shade(base, 0.5)),
        *bars,
        *flavor,
        _path(right, _shade(base, 0.3)),
        *side_print(x + w, y, dx, dy, h, _shade(base, 0.5)),
        _path(front, paint),
        _print(f"M{x + 1.5},{y + h - 34} L{x + w - 1.5},{y + h - 34} L{x + w - 1.5},{y + h - 1.5} L{x + 1.5},{y + h - 1.5} Z", trim),
        _word(f"{count} BARS", x + w / 2, y + h - 18, 120, 20, ink_on(trim)),
        *_bar_picture(food, x + w - 66, y + 88, 1.0),
        *seal(brand, x + 32, y + 30, 46),
        *say(names(name, label, 30, ink, 11, _soft(base)), x + 8, y + 54, 142, 82),
        f'<path d="{front}" fill="url(#foodbox-face)"/>',
        f'<path d="{right}" fill="url(#foodbox-face)"/>',
        *edges(x, y + 6, w, h - 6)[1:],
    ]


#: look (:data:`foodbox_looks.LOOKS`) -> its drawing.
DRAWINGS = {
    "biscuit roll": biscuit_roll,
    "bar wrapper": bar_wrapper,
    "juice carton": juice_carton,
    "cereal box": cereal_box,
    "porridge box": porridge_box,
    "free from box": free_from_box,
    "pasta box": pasta_box,
    "chips box": chips_box,
    "snack bar box": snack_bar_box,
}
