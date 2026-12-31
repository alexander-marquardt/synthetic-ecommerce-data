"""The biscuits, bars, cereals and frozen potatoes of the food boxes (gen#1195).

Each piece is drawn about the origin, about 50 units from its middle to its edge, for
:func:`kit_foodbox_parts.put` to set down: on a pack's front, or before it. :func:`bowl` is the
bowl a cereal box shows.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit_foodbox_fruit as fruit
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc
from synthetic_ecommerce_data.domains.retail.kit_foodbox_parts import (
    crowd,
    dots,
    inside,
    lit,
    poly,
    put,
    rough,
    seeded,
    slab,
)

#: A drawing of one piece about the origin.
Piece = Callable[[], list[str]]
GOLD, COCOA = "#dba75c", "#5a3018"


# --------------------------------------------------------------------------
# Biscuits
# --------------------------------------------------------------------------


def _cracks(rng: random.Random, n: int, color: str) -> str:
    out = []
    for _ in range(n):
        a, r = rng.uniform(0, math.tau), rng.uniform(6, 34)
        x, y = math.cos(a) * r, math.sin(a) * r
        out.append(f"M{x:.1f},{y:.1f} l{rng.uniform(-9, 9):.1f},{rng.uniform(-9, 9):.1f} l{rng.uniform(-8, 8):.1f},{rng.uniform(-8, 8):.1f}")
    return _line(" ".join(out), 1.8, ' stroke-opacity=".6"', color)


def _strewn(rng: random.Random, n: int, rx: float, ry: float, size: float) -> list[tuple[float, float, float, float]]:
    """``n`` places scattered over an oval, each turned its own way."""
    out = []
    for _ in range(n):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random())
        out.append((math.cos(a) * r * rx, math.sin(a) * r * ry, size, rng.uniform(0, 180)))
    return out


def _studs(places: tuple[tuple[float, float], ...], color: str, r: float = 7) -> list[str]:
    """Chunks baked into a biscuit's top."""
    out = []
    for i, (x, y) in enumerate(places):
        out += put(x, y, 1, lit(rough(seeded("stud", str(i)), r, r * 0.82, 7, 0.2), color, width=1), i * 47)
    return out


CHUNKS = ((-24, -20), (4, -30), (26, -12), (-8, -4), (-30, 10), (14, 12), (-12, 28), (30, 22), (8, 34))


def chocolate_chip() -> list[str]:
    rng = seeded("cookie")
    return [*lit(rough(rng, 50, 49, 13, 0.05), GOLD, _cracks(rng, 9, "#9a642a")), *_studs(CHUNKS, "#3e2010")]


def chocolate_orange() -> list[str]:
    """A dark cookie studded with candied orange and chocolate."""
    rng = seeded("orange cookie")
    return [
        *lit(rough(rng, 50, 49, 13, 0.05), "#6b3f22", _cracks(rng, 9, "#3a1e0c")),
        *_studs(CHUNKS[::2], "#f08a1c"),
        *_studs(CHUNKS[1::2], "#2e1608", 8),
    ]


def ginger_snap() -> list[str]:
    """A thin ginger biscuit, crazed all over."""
    rng = seeded("ginger")
    web = []
    for i in range(9):
        a = math.tau * i / 9
        web.append(f"M{math.cos(a) * 8:.1f},{math.sin(a) * 8:.1f} L{math.cos(a + 0.2) * 24:.1f},{math.sin(a + 0.2) * 24:.1f} L{math.cos(a - 0.1) * 43:.1f},{math.sin(a - 0.1) * 43:.1f}")
        web.append(f"M{math.cos(a + 0.2) * 24:.1f},{math.sin(a + 0.2) * 24:.1f} L{math.cos(a + 0.8) * 27:.1f},{math.sin(a + 0.8) * 27:.1f}")
    return lit(_disc(0, 0, 50, 49), "#b86e2c", _line(" ".join(web), 2.6, ' stroke-opacity=".75"', "#74400f"), dots(rng, 24, 42, 40, 1.8, "#f0c890"))


def shortbread() -> list[str]:
    """A finger of shortbread, pricked in two rows."""
    holes = " ".join(f"M{x},{y} l.1,.1" for x in range(-46, 50, 13) for y in (-9, 9))
    return [*lit(slab(-60, -24, 120, 48, 5), "#edcf94", _line(slab(-55, -19, 110, 38, 4), 1.4, ' stroke-opacity=".5"', "#c4954a"), dots(seeded("sugar"), 40, 54, 20, 1.6, "#ffffff")), _line(holes, 5, "", "#a87634")]


def petticoat() -> list[str]:
    """A round of orange shortbread: a fluted edge, pricked wedges and flecks of peel."""
    n = 18
    edge = " ".join(
        f"Q{math.cos(a) * 56:.1f},{math.sin(a) * 56:.1f} {math.cos(b) * 48:.1f},{math.sin(b) * 48:.1f}"
        for a, b in ((math.tau * (i + 0.5) / n, math.tau * (i + 1) / n) for i in range(n))
    )
    wedge = " ".join(f"M0,0 L{math.cos(math.tau * i / 6) * 40:.1f},{math.sin(math.tau * i / 6) * 40:.1f}" for i in range(6))
    return lit(f"M48,0 {edge} Z", "#f0d094", _line(wedge, 1.8, ' stroke-opacity=".6"', "#b8863c"), dots(seeded("peel flecks"), 22, 38, 38, 3.4, "#ee7f14", 0.95), dots(seeded("sugar"), 24, 44, 44, 1.6, "#ffffff"))


def oat_coconut() -> list[str]:
    """A rough oat biscuit with shreds of coconut."""
    rng = seeded("oat biscuit")
    return [
        *lit(rough(rng, 50, 48, 15, 0.09), "#c8924c"),
        *crowd("oats", [_oat_flake()], _strewn(rng, 22, 40, 40, 0.16)),
        *crowd("shreds", [fruit.flake()], _strewn(rng, 12, 38, 38, 0.2)),
    ]


def lemon_puff() -> list[str]:
    """Two oblongs of glazed puff pastry with lemon cream between."""
    holes = " ".join(f"M{x},{y} l.1,.1" for x in (-34, -12, 10, 32) for y in (-16, 2))
    flaky = "M-52,-24 Q-20,-30 0,-25 T50,-26 M-54,12 Q-20,8 0,12 T52,10"
    return [
        *lit(slab(-58, -14, 116, 46, 10), "#c98a3c"),
        *lit(slab(-61, -18, 122, 42, 11), "#f7e05a"),
        *lit(slab(-58, -32, 116, 48, 10), "#e2ab58", _line(flaky, 2, ' stroke-opacity=".5"', "#fbe6b4"), dots(seeded("glaze"), 30, 50, 18, 1.8, "#ffffff")),
        _line(holes, 5, "", "#9a6224"),
    ]


def chocolate_digestive() -> list[str]:
    """A digestive in milk chocolate, its wheat rim showing."""
    waves = " ".join(f"M{-math.sqrt(1700 - y * y):.0f},{y} q7,-7 14,0 t14,0 t14,0 t14,0" for y in (-26, -13, 0, 13, 26) if y * y < 1700)
    coat = _disc(0, -1, 44, 43)
    return [
        *lit(_disc(0, 0, 50, 49), "#cf9a55", dots(seeded("wheat"), 30, 49, 48, 2, "#8a5a24")),
        *lit(coat, "#7a4524", *inside("coat", coat, [_line(waves, 3, ' stroke-opacity=".55"', "#4e2810"), _line(waves, 1.6, ' stroke-opacity=".4" transform="translate(0 -3)"', "#e8b890")])),
        _highlight("M-32,-16 Q-24,-32 -6,-36", 4, 0.5),
    ]


def orange_sandwich() -> list[str]:
    """Two round biscuits with orange cream between, the top one stamped."""
    beads = " ".join(f"M{math.cos(math.tau * i / 20) * 39:.1f},{-8 + math.sin(math.tau * i / 20) * 33:.1f} l.1,.1" for i in range(20))
    return [
        *lit(_disc(2, 10, 50, 42), "#c08a44"),
        *lit(_disc(1, 2, 51, 42), "#f6a23a"),
        *lit(_disc(0, -8, 50, 42), "#e4b468", _line(beads, 4.4, "", "#a87030"), _line(_disc(0, -8, 27, 22), 2.2, ' stroke-opacity=".7"', "#a87030"), dots(seeded("sandwich"), 12, 18, 12, 2, "#a87030")),
        *put(0, -8, 0.26, fruit.cut_citrus("#c98a3c", "#d9a050")),
    ]


# --------------------------------------------------------------------------
# Traybakes and bars
# --------------------------------------------------------------------------


def _block(top: str, side: str, marks: list[str], w: float = 52, deep: float = 24) -> list[str]:
    """A cut square of cake seen from above and in front: its ``top`` and its cut ``side``."""
    face = poly((-w, -10), (-w * 0.62, -40), (w, -40), (w * 0.72, -10))
    front = poly((-w, -10), (w * 0.72, -10), (w * 0.72, deep), (-w, deep))
    end = poly((w * 0.72, -10), (w, -40), (w, deep - 32), (w * 0.72, deep))
    return [*lit(front, side), *lit(end, _shade(side, 0.22)), *lit(face, top), *marks]


def brownie() -> list[str]:
    """A square of chocolate brownie: a crackled top and a dense, fudgy cut side."""
    crackle = "M-40,-20 L-24,-28 L-10,-18 L8,-30 L24,-20 L38,-32 M-24,-28 L-18,-38 M8,-30 L10,-39 M-10,-18 L-14,-12 M24,-20 L22,-12"
    studs = []
    for x, y in ((-36, 4), (-12, 12), (14, 2), (26, 16), (-28, 18)):
        studs += put(x, y, 0.16, fruit.chip())
    return _block("#6b3c20", "#3e1f0f", [_line(crackle, 2.2, ' stroke-opacity=".8"', "#a87850"), *studs])


def lemon_slice() -> list[str]:
    """A square of lemon slice: set lemon curd dusted with sugar on a crumbly base."""
    base = poly((-52, 6), (37.4, 6), (52, -24), (52, -8), (37.4, 24), (-52, 24))
    return _block("#f9dc4a", "#f4cf30", [*lit(base, "#d9a860", dots(seeded("crumb"), 20, 40, 5, 2, "#a8743a")), _line("M-30,-30 l.1,.1 M-10,-20 l.1,.1 M10,-32 l.1,.1 M26,-18 l.1,.1 M34,-34 l.1,.1 M-36,-16 l.1,.1 M-4,-34 l.1,.1 M14,-22 l.1,.1", 4, ' stroke-opacity=".9"', "#ffffff")])


def oat_cookie() -> list[str]:
    """A chunky oat cookie, all flakes."""
    rng = seeded("oat cookie")
    return [
        *lit(rough(rng, 50, 48, 13, 0.07), "#cd9a52", _cracks(rng, 6, "#94602a")),
        *crowd("oats", [_oat_flake()], _strewn(rng, 30, 42, 42, 0.18)),
    ]


def _oat_flake() -> list[str]:
    return [_path(_disc(0, 0, 46, 34), "#f0d9a4", 6, stroke="#b88a48"), _line("M-34,0 L34,0", 6, ' stroke-opacity=".6"', "#b88a48")]


def _fleck(color: str, r: float = 40) -> Piece:
    return lambda: lit(rough(seeded(color), r, r * 0.8, 7, 0.16), color, width=3)


#: What each bar shows baked into its oats, and the color of its binding.
BARS: dict[str, tuple[str, tuple[Piece, ...]]] = {
    "oat and honey": ("#d29a44", (_fleck("#f0b63c"),)),
    "chocolate chip": ("#c08a48", (fruit.chip, fruit.chip, _fleck("#3e2010"))),
    "peanut butter": ("#c4863a", (_fleck("#e8c890"), _fleck("#d8a45a"))),
    "apple and cinnamon": ("#b87838", (_fleck("#f4e6b8"), _fleck("#c8402e"))),
    "coconut and cashew": ("#d8ac6a", (fruit.flake, fruit.cashew, fruit.flake)),
    "lemon and poppy": ("#e0b458", (fruit.poppy, _fleck("#f8e060"))),
    "honey": ("#d9922a", (_fleck("#f6c04a"),)),
    "strawberry": ("#cc9450", (_fleck("#cc2a40"), _fleck("#e8566a"))),
    "banana": ("#d0a054", (fruit.banana_slice, _fleck("#f6e08a"))),
    "oat": ("#cc9850", (_fleck("#e8c484"),)),
}


def oat_bar(kind: str) -> list[str]:
    """A baked oat bar, 150 units long, its flakes and what else its flavor holds on top."""
    color, bits = BARS[kind]
    rng = seeded("bar", kind)
    oats, held = [], []
    for i in range(44):
        x, y = -66 + (i % 11) * 13.2 + rng.uniform(-4, 4), -17 + (i // 11) * 10.4 + rng.uniform(-3, 3)
        if i % 3 == 1:
            held.append((x, y, 0.17, rng.uniform(-40, 40)))
        else:
            oats.append((x, y, 0.14, rng.uniform(0, 180)))
    return [
        *lit(slab(-75, 2, 150, 28, 7), _shade(color, 0.22)),
        *lit(slab(-75, -24, 150, 44, 8), color),
        *crowd("oats", [_oat_flake()], oats),
        *crowd("held", [bit() for bit in bits], held),
        _highlight("M-68,-21 L52,-21", 2, 0.5),
    ]


# --------------------------------------------------------------------------
# Cereal
# --------------------------------------------------------------------------


def _curled(color: str) -> Piece:
    """A toasted flake: curled, blistered and browner at its rim."""

    def draw() -> list[str]:
        d = "M-46,4 C-44,-26 -14,-34 10,-28 C36,-30 52,-10 44,10 C40,30 8,34 -12,28 C-34,30 -46,20 -46,4 Z"
        fold = "M-30,8 C-16,-16 14,-18 34,-4 C16,-4 0,4 -8,18 Z"
        return lit(d, color, _path(fold, _tint(color, 0.45), 0, ' fill-opacity=".7"', "none"), _line("M-18,-16 l4,3 M6,-20 l5,2 M22,12 l4,-3 M-2,22 l5,0", 5, ' stroke-opacity=".6"', _shade(color, 0.35)), width=3)

    return draw


def hoop() -> list[str]:
    """A ring of chocolate cereal."""
    d = f"{_disc(0, 0, 44, 40)} {_disc(0, -2, 16, 13)}"
    return [
        _path(d, "#6b3a1e", 3, ' fill-rule="evenodd"', "#2c1408"),
        _highlight("M-30,-14 Q-16,-32 8,-31", 7, 0.45),
        _line("M-28,14 l3,3 M-6,28 l4,1 M24,16 l3,-3 M28,-12 l2,2", 5, ' stroke-opacity=".6"', "#c08a5a"),
    ]


def _cluster(color: str, *bits: Piece) -> Piece:
    """A baked cluster of oats with ``bits`` in it."""

    def draw() -> list[str]:
        rng = seeded("cluster", color)
        at = [(float(x), float(y), 0.3, rng.uniform(0, 180)) for x, y in ((-24, -12), (0, -22), (22, -10), (-14, 10), (12, 8), (-30, 8), (28, 12), (0, 24))]
        tag = f"cluster-{color[1:]}"
        return [
            *lit(rough(rng, 47, 40, 9, 0.14), color, width=3),
            *crowd(f"{tag}-oat", [_oat_flake()], at[: 8 - 2 * len(bits)]),
            *(crowd(f"{tag}-bit", [bit() for bit in bits], at[8 - 2 * len(bits) :]) if bits else []),
        ]

    return draw


#: What lies in each cereal's bowl, and how large one piece is.
CEREALS: dict[str, tuple[float, tuple[Piece, ...]]] = {
    "corn flakes": (0.36, (_curled("#f0b030"), _curled("#e8a024"), _curled("#f6c04a"))),
    "bran flakes": (0.34, (_curled("#a8662c"), _curled("#94561e"), _curled("#b8783a"))),
    "chocolate hoops": (0.29, (hoop,)),
    "honey oat crunch": (0.34, (_cluster("#dfa040"), _cluster("#e8b04a"), _cluster("#d08e2e"))),
    "coconut granola": (0.34, (_cluster("#cf9c56", fruit.flake, fruit.flake), fruit.flake, _cluster("#d8a868", fruit.flake))),
    "muesli": (0.29, (_oat_flake, fruit.raisin, _curled("#c48a44"), _oat_flake, fruit.almond, _oat_flake)),
    "raspberry almond granola": (0.33, (_cluster("#cf9450"), fruit.raspberry, _cluster("#d8a25c"), fruit.almond)),
    "granola": (0.34, (_cluster("#cf9450"), _cluster("#d8a25c"))),
}


def bowl(color: str, top: list[str], spoon: bool = True) -> list[str]:
    """A bowl 210 wide seen from a little above, banded in ``color``, with ``top`` in it. ``top``
    is drawn about the middle of the opening, an oval 90 by 33."""
    body = "M-105,-18 C-104,38 -62,66 0,66 C62,66 104,38 105,-18 Z"
    out = [_path(_disc(0, 68, 44, 7), "#d8d4c8", LW_DETAIL)]
    if spoon:
        out += [_line("M58,-34 L112,-66", 11, "", "#6a7078"), _line("M58,-34 L112,-66", 8, "", "#d9dee2"), _line("M60,-37 L110,-67", 2, "", "#ffffff")]
    stripe = "M-104,-2 C-60,26 60,26 104,-2 L101,10 C60,40 -60,40 -101,10 Z"
    return [
        *out,
        *lit(body, "#fbfaf6", _path(stripe, color, 0, "", "none"), width=2),
        _path(_disc(0, -18, 105, 40), "#ffffff", 2),
        _path(_disc(0, -16, 96, 34), "#fffdf4", 1.2, stroke="#b8b0a0"),
        f'<g transform="translate(0 -18)">{"".join(top)}</g>',
        _highlight("M-88,14 Q-76,42 -46,54", 5, 0.8),
    ]


def cereal(kind: str) -> list[str]:
    """A heap of ``kind`` standing out of the milk."""
    size, pieces = CEREALS[kind]
    rng = seeded("bowl", kind)
    places = []
    for y, half in ((-24, 44), (-14, 66), (-3, 78), (8, 74), (18, 54)):
        n = round(half / (34 * size) * 0.62)
        for k in range(-n, n + 1):
            at = half * k / max(n, 1) + rng.uniform(-3, 3)
            places.append((at, y - 6 * (1 - (at / 80) ** 2), size, rng.uniform(-50, 50)))
    return crowd("cereal", [piece() for piece in pieces], places)


def _porridge(*top: tuple[float, float, float, float, Piece]) -> Piece:
    """Creamy oats with each of ``top`` (x, y, size, turn, piece) on them."""

    def draw() -> list[str]:
        rng = seeded("porridge")
        out = [
            _path(_disc(0, 2, 92, 31), "#f0e2bf", 1.4, stroke="#b89a60"),
            _path("M-84,4 C-70,-24 -34,-14 -10,-22 C20,-30 70,-22 84,2 C60,-8 30,-6 0,-8 C-30,-10 -60,-4 -84,4 Z", "#fbf3dc", 0, "", "none"),
        ]
        out += crowd("oats", [_oat_flake()], _strewn(rng, 26, 80, 24, 0.11))
        for x, y, size, turn, piece in top:
            out += put(x, y, size, piece(), turn)
        return out

    return draw


PORRIDGES: dict[str, Piece] = {
    "golden syrup": _porridge((0, -2, 1.15, 0, fruit.syrup)),
    "apple and blueberry": _porridge((-44, -8, 0.42, -12, fruit.cut_apple), (-12, 4, 0.42, 12, fruit.cut_apple), (22, -8, 0.3, 0, fruit.blueberry), (44, 2, 0.3, 20, fruit.blueberry), (24, 12, 0.3, -20, fruit.blueberry), (60, -10, 0.26, 0, fruit.blueberry)),
    "apple and cinnamon": _porridge((-44, -8, 0.42, -12, fruit.cut_apple), (-12, 4, 0.42, 12, fruit.cut_apple), (38, -4, 0.52, -18, fruit.cinnamon)),
    "original": _porridge(),
}


def steam() -> list[str]:
    """Steam curling off something hot."""
    d = "M-34,40 C-48,20 -20,8 -34,-14 M0,40 C-14,16 16,4 0,-24 M34,40 C20,20 48,8 34,-14"
    return [_line(d, 6, ' stroke-opacity=".5"', "#ffffff"), _line(d, 1.4, ' stroke-opacity=".45"', "#8a8f96")]


# --------------------------------------------------------------------------
# Frozen potatoes
# --------------------------------------------------------------------------


def baton(color: str, thick: float, *marks: str, skin: str = "") -> list[str]:
    """A chip 100 long and ``thick`` across, its cut end toward the viewer."""
    w = thick / 2
    top = poly((-50, -w), (-50 + w, -w * 1.9), (50 + w * 0.6, -w * 1.9), (50, -w))
    end = poly((50, -w), (50 + w * 0.6, -w * 1.9), (50 + w * 0.6, w * 0.3), (50, w))
    ends = [*lit(top, _tint(color, 0.35)), *lit(end, skin or _tint(color, 0.55))]
    toast = _line(f"M-44,{w * 0.5:.1f} L-20,{w * 0.7:.1f} M10,{w * 0.6:.1f} L40,{w * 0.4:.1f}", 2.4, ' stroke-opacity=".5"', "#a8601c")
    return [*ends, *lit(slab(-50, -w, 100, thick, 2), color, toast, *marks)]


def _crinkle() -> list[str]:
    """A chip cut with a wavy blade."""
    up = " ".join(f"q3.2,{-5 if i % 2 else 5} 6.4,0" for i in range(16))
    down = " ".join(f"q-3.2,{-5 if i % 2 else 5} -6.4,0" for i in range(16))
    ribs = " ".join(f"M{-46 + i * 6.4:.1f},-9 L{-46 + i * 6.4:.1f},10" for i in range(15))
    return lit(f"M-51,-11 {up} L51,11 {down} Z", "#eab54a", _line(ribs, 2, ' stroke-opacity=".5"', "#b87820"), _highlight("M-46,-7 L44,-7", 3, 0.4))


def _wedge() -> list[str]:
    """A potato wedge: two cut faces to a ridge, the skin along its back, red with paprika."""
    back = "M-54,10 C-40,40 40,40 56,8 C40,18 -36,20 -54,10 Z"
    face = "M-54,10 C-30,-26 34,-30 56,8 C40,20 -36,22 -54,10 Z"
    return [*lit(back, "#8a5424"), *lit(face, "#dc9636", _line("M-48,8 C-20,-6 28,-8 50,6", 2, ' stroke-opacity=".5"', "#a8601c"), dots(seeded("paprika"), 26, 40, 12, 2.6, "#b03a14"), dots(seeded("herb"), 8, 36, 10, 2.4, "#4f7a2a"))]


def _hash_brown() -> list[str]:
    """An oval of grated potato, fried in shreds."""
    return lit(rough(seeded("hash"), 56, 33, 15, 0.06), "#dc9a34", *_shreds("hash", 50, 27))


def _shreds(seed: str, rx: float, ry: float) -> list[str]:
    rng = seeded("shreds", seed)
    out: dict[str, list[str]] = {"#f8dc94": [], "#a8641c": []}
    for i in range(34):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random())
        out["#a8641c" if i % 3 == 0 else "#f8dc94"].append(f"M{math.cos(a) * r * rx * 0.86:.1f},{math.sin(a) * r * ry * 0.86:.1f} q{rng.uniform(-6, 6):.1f},{rng.uniform(-6, 6):.1f} {rng.uniform(-11, 11):.1f},{rng.uniform(-7, 7):.1f}")
    return [_line(" ".join(d), 2.4, ' stroke-opacity=".75"', color) for color, d in out.items()]


def _rosti() -> list[str]:
    """A small round rosti with strands of onion."""
    rng = seeded("onion")
    onion = " ".join(f"M{rng.uniform(-28, 20):.1f},{rng.uniform(-24, 20):.1f} q8,-6 14,2" for _ in range(6))
    return lit(rough(seeded("rosti"), 46, 40, 14, 0.07), "#cf8a2c", *_shreds("rosti", 42, 36), _line(onion, 3, "", "#fff6dc"))


def _roast_potato() -> list[str]:
    """A roast potato: a rough-cut chunk, flat pale faces between crisp brown edges."""
    d = "M-48,4 L-34,-30 L4,-40 L42,-24 L50,8 L28,36 L-16,38 Z"
    face, side = "M-34,-26 L4,-35 L16,-4 L-22,4 Z", "M20,-4 L6,-34 L40,-20 L46,8 Z"
    return lit(d, "#c67a24", _path(face, "#f2cc72", 4, stroke="#d8963a"), _path(side, "#e8b450", 4, stroke="#c8822c"), dots(seeded("roast"), 20, 38, 28, 3, "#8a4a10"))


def _waffle() -> list[str]:
    """A potato waffle: an oblong grid with square holes through it."""
    holes = " ".join(slab(x, y, 17, 14, 3) for x in (-46, -21, 4, 29) for y in (-29, -7, 15))
    d = f"{slab(-54, -37, 108, 74, 9)} {holes}"
    return [_path(d, "#8a5014", 1.6, ' fill-rule="evenodd" transform="translate(2.5 3)"', "#6e3c0c"), _path(d, "#e8b04a", 1.6, ' fill-rule="evenodd"', "#7a4610"), _highlight("M-50,-33 L46,-33 M-50,-11 L46,-11 M-50,11 L46,11", 2.4, 0.55)]


def _croquette() -> list[str]:
    """A breadcrumbed roll of mashed potato."""
    return [*lit(slab(-52, -21, 104, 42, 20), "#dc9c3c", dots(seeded("crumbs"), 60, 46, 17, 3, "#f8d890"), dots(seeded("toast"), 24, 46, 17, 3, "#a86018")), _highlight("M-38,-12 L30,-13", 4, 0.35)]


def _bite() -> list[str]:
    """A cube of potato in garlic and herbs."""
    top, side = poly((-34, -14), (-16, -36), (38, -34), (24, -12)), poly((24, -12), (38, -34), (38, 14), (24, 36))
    return [*lit(top, "#f2cd74"), *lit(side, "#c08a30"), *lit(slab(-34, -13, 58, 48, 4), "#e0ac48"), dots(seeded("herbs"), 16, 30, 28, 4.4, "#4a7a28", 1), dots(seeded("bits"), 8, 28, 26, 4, "#fff6dc", 1)]


def _battered() -> list[str]:
    """A thick chip in a blistered beer batter."""
    d = rough(seeded("batter"), 56, 19, 17, 0.12)
    return lit(d, "#dc9428", dots(seeded("blister"), 20, 46, 13, 6, "#f6cc6a", 0.7), dots(seeded("dark"), 10, 46, 13, 4, "#a05c10", 0.7))


def _of(color: str, thick: float, *marks: str, skin: str = "") -> Piece:
    return lambda: baton(color, thick, *marks, skin=skin)


#: What each box of frozen potatoes shows, and how large one piece is.
POTATOES: dict[str, tuple[float, Piece]] = {
    "battered": (0.82, _battered),
    "straight": (0.74, _of("#ecc05a", 15)),
    "crinkle": (0.76, _crinkle),
    "skinny": (0.76, _of("#f0c860", 9)),
    "thick": (0.86, _of("#e8b850", 26, _line("M-50,11 L50,11", 6, "", "#8a5a2a"), skin="#f4d890")),
    "sweet potato": (0.76, _of("#e8762a", 14, dots(seeded("crisp"), 10, 44, 5, 2.4, "#a84410"))),
    "wedges": (0.8, _wedge),
    "hash browns": (0.8, _hash_brown),
    "roast": (0.72, _roast_potato),
    "waffles": (0.84, _waffle),
    "salt and pepper": (0.74, _of("#ecc05a", 12, dots(seeded("pepper"), 12, 46, 5, 2.4, "#2a2420", 1), dots(seeded("salt"), 10, 46, 5, 2.4, "#ffffff", 1))),
    "triple cooked": (0.84, _of("#d08a2c", 24, _line("M-46,-8 L-30,-9 M-10,-8 L20,-9 M-40,8 L-8,9 M16,8 L44,7", 5, ' stroke-opacity=".6"', "#8a4a10"))),
    "rosti": (0.74, _rosti),
    "croquettes": (0.76, _croquette),
    "bites": (0.62, _bite),
}


def heap(kind: str) -> list[str]:
    """A heap of ``kind``, about 220 wide and 120 high, its foot at y = 60."""
    size, piece = POTATOES[kind]
    rng = seeded("heap", kind)
    long = kind in {"battered", "straight", "crinkle", "skinny", "thick", "sweet potato", "salt and pepper", "triple cooked"}
    broad = 0.62 if long else 0.9
    places = []
    for y, half in ((-38, 34), (-18, 58), (4, 74), (26, 80), (42, 70)):
        n = max(1, round(half / (50 * size * broad)))
        for k in range(-n, n + 1):
            turn = rng.choice((-1, 1)) * rng.uniform(12, 52) if long else rng.uniform(-24, 24)
            places.append((half * k / n + rng.uniform(-4, 4), y + rng.uniform(-3, 3), size, turn))
    return crowd("potato", [piece()], places)
