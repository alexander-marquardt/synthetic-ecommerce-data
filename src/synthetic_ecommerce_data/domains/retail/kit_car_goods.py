"""Car air fresheners, microfiber towels, wash mitts and a jug of washer fluid, drawn textured
(#1206).

:mod:`car_goods_looks` says which product gets which look, and what its drawing shows of the record.

===========  =============================================  ====================================
look         draws                                          params
===========  =============================================  ====================================
car scent    a scented card on its elastic, a vent clip     style (card, vent_clip, gel_can),
             with its scent window, or a gel can under a    scent
             vented lid
microfiber   a drying towel folded in layers, or one        style (folded, stack), towel_type
             folded cloth of a pack
wash pile    a mitt of chenille noodles or of lambswool     style (chenille, lambswool)
             curls on a knitted cuff
washer jug   a handled jug, a windshield under its wiper    blend, fluid_form
             on the label
===========  =============================================  ====================================

The record's color is the scent's own, the cloth, the pile or the jug. The light is
:data:`kit_play_parts.LIGHT`, from the upper left. A pack of cloths, cards or clips is laid out by
:mod:`pack_copies`, one drawing to an item.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import Fill, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_play_parts import (
    LIGHT,
    blob,
    box,
    clip,
    drum,
    flat,
    gloss,
    ink,
    oval,
    solid,
    wash,
    within,
)

CREAM, WHITE, LEAF, STEM = "#fbf8ee", "#ffffff", "#4f8a48", "#5d6b3a"


# --------------------------------------------------------------------------
# Air fresheners
# --------------------------------------------------------------------------


def _turned(part: str, angles: list[float]) -> list[str]:
    return [f'<g transform="rotate({a:g})">{part}</g>' for a in angles]


def _vanilla() -> list[str]:
    petal = _path("M0,0 C-22,-14 -20,-44 0,-50 C20,-44 22,-14 0,0 Z", "#fff6d8", 1.8)
    pods = "M-46,40 Q-8,54 44,22 M-38,50 Q0,62 48,34"
    return [
        ink(pods, 6, 1, "#5b3a22"),
        *_turned(petal, [0, 72, 144, 216, 288]),
        _path(oval(0, 0, 10, 10), "#e5b53c", 1.8),
    ]


def _pine() -> list[str]:
    needles = " ".join(
        f"M{x},{y} l{-18 + k},{-20} M{x},{y} l{18 - k},{-20}"
        for k, (x, y) in enumerate((0, 40 - 9 * k) for k in range(9))
    )
    return [
        ink("M0,52 L0,-46", 5, 1, "#7a5230"),
        ink(needles, 4.4, 1, "#2f6b39"),
        ink(needles, 1.4, 0.8, "#7fb77a"),
    ]


def _citrus() -> list[str]:
    wedge = flat("M0,-5 L-13,-35 Q0,-43 13,-35 Z", "#ffb52e")
    return [
        _path(oval(0, 0, 50, 50), "#f29a1f", 2),
        flat(oval(0, 0, 43, 43), "#fff3cf"),
        *_turned(wedge, [45 * k for k in range(8)]),
    ]


def _cherry() -> list[str]:
    fruit = [
        part
        for cx, cy in ((-22, 24), (24, 30))
        for part in (*solid(oval(cx, cy, 23, 22), "#8c1f2e", "ball", 2),)
    ]
    return [
        ink("M-20,4 Q-14,-28 12,-48 M24,10 Q22,-26 12,-48", 3.4, 1, STEM),
        _path("M12,-48 Q40,-58 52,-32 Q26,-26 12,-48 Z", LEAF, 1.8),
        *fruit,
    ]


def _ocean() -> list[str]:
    def wave(y: float) -> str:
        return f"M-52,{y} q13,-20 26,0 t26,0 t26,0 t26,0"

    return [
        flat(oval(18, -26, 17, 17), "#f4c64e"),
        *(ink(wave(y), 7, 1, c) for y, c in ((2, "#8ccbd6"), (20, "#4d9fb8"), (38, "#2f7f9a"))),
    ]


def _lavender() -> list[str]:
    buds = []
    for lean in (-22, 0, 22):
        sprig = ink("M0,54 L0,-30", 3, 1, STEM) + "".join(
            flat(oval(side * 7, -42 + 11 * k, 7.5, 6), "#8a68b8" if side > 0 else "#a78ccb")
            for k in range(6)
            for side in (-1, 1)
        )
        buds.append(f'<g transform="rotate({lean} 0 54)">{sprig}</g>')
    return buds


def _new_car() -> list[str]:
    body = "M-54,18 L-52,0 Q-48,-6 -32,-8 L-16,-28 Q-12,-32 -4,-32 L18,-32 Q24,-32 28,-27 L40,-8 Q54,-4 55,6 L55,18 Z"
    return [
        _path(body, "#4f6e92", 2.2),
        flat("M-22,-8 L-10,-24 L2,-24 L2,-8 Z M8,-8 L8,-24 L18,-24 L29,-8 Z", "#dcebf5"),
        *(p for cx in (-30, 31) for p in (_path(oval(cx, 18, 12, 12), "#30353d", 2), flat(oval(cx, 18, 5, 5), "#cfd5da"))),
        ink("M-44,-38 l8,-8 M46,-34 l8,-8 M50,-20 l10,-3", 3, 1, "#e0a92e"),
    ]  # fmt: skip


def _airy() -> list[str]:
    lines = " ".join(f"M{x},44 q-16,-22 0,-44 t0,-44" for x in (-26, 0, 26))
    return [ink(lines, 7, 1, "#7f9db5")]


#: The record's scent -> what its label shows; :func:`_airy` for any other.
SCENTS: dict[str, Callable[[], list[str]]] = {
    "Vanilla": _vanilla,
    "Pine": _pine,
    "Citrus": _citrus,
    "Black Cherry": _cherry,
    "Ocean Breeze": _ocean,
    "Lavender": _lavender,
    "New Car": _new_car,
}


def _scent(scent: str, cx: float, cy: float, scale: float) -> str:
    art = "".join(SCENTS.get(scent, _airy)())
    return f'<g transform="translate({cx:g} {cy:g}) scale({scale:g})">{art}</g>'


_CARD = (
    "M168,66 L232,66 Q246,66 250,80 Q262,108 298,114 Q326,120 326,148 L326,330 Q326,356 300,356 "
    "L100,356 Q74,356 74,330 L74,148 Q74,120 102,114 Q138,108 150,80 Q154,66 168,66 Z"
)
_CARD_FACE = (
    "M174,78 L226,78 Q236,78 240,90 Q254,120 292,126 Q314,130 314,152 L314,326 Q314,344 296,344 "
    "L104,344 Q86,344 86,326 L86,152 Q86,130 108,126 Q146,120 160,90 Q164,78 174,78 Z"
)


def _card(paint: str, fill: Fill, scent: str) -> list[str]:
    """A scented card on its elastic: a white die-cut edge round a face in the scent's color."""
    cord = "M198,94 C162,66 172,31 200,31 C228,31 238,66 202,94"
    return [
        _path(_CARD, WHITE, 2.6),
        flat(_CARD_FACE, paint),
        flat("M86,262 Q150,232 200,256 T314,246 L314,326 Q314,344 296,344 L104,344 Q86,344 86,326 Z", _shade(fill.base, 0.24)),
        ink("M104,306 Q158,280 206,300 T300,294 M112,326 Q160,304 206,320 T292,316", 3, 0.5, WHITE),
        _path(oval(200, 212, 74, 74), CREAM, 2),
        _scent(scent, 200, 212, 1.05),
        wash(_CARD, "slab"),
        _path(oval(200, 95, 10, 9), "#30353d", 2),
        ink(cord, 7, 1),
        ink(cord, 4, 1, "#e9e3d2"),
        gloss("M96,160 L96,250", 5, 0.55),
    ]  # fmt: skip


def _vent_clip(paint: str, fill: Fill, scent: str) -> list[str]:
    """A clip for an air vent: a grilled shell round its scent window, a dial under the window, and
    below it the jaws closed on the vent's blades."""
    shell = box(64, 30, 272, 234, 70)
    dark = _shade(fill.base, 0.45)
    slots = " ".join(box(90, y, 220, 10, 5) for y in range(62, 232, 21))
    blades = [
        part
        for y in (288, 326)
        for part in solid(
            f"M38,{y} L362,{y} Q370,{y + 9} 362,{y + 19} L38,{y + 19} Q30,{y + 9} 38,{y} Z",
            "#626a75",
            "slab",
            2.4,
        )
    ]
    return [
        *blades,
        *solid("M164,252 L236,252 L244,300 Q246,352 222,357 L212,316 L188,316 L178,357 Q154,352 156,300 Z", "#3b4048", "drum", 2.6),
        ink("M166,330 l10,2 M168,342 l8,2 M234,330 l-10,2 M232,342 l-8,2", 3, 0.8, "#8b9199"),
        *solid(shell, paint, "slab", 3),
        flat(slots, dark, 0.85),
        *solid(oval(200, 140, 86, 86), paint, "ball", 2.6),
        _path(oval(200, 140, 70, 70), CREAM, 2),
        _scent(scent, 200, 140, 1),
        *solid(box(160, 234, 80, 22, 11), dark, "drum", 2),
        ink(" ".join(f"M{x},238 l0,14" for x in range(172, 232, 8)), 1.6, 0.5, WHITE),
        gloss("M84,108 Q88,60 134,48", 7, 0.6),
    ]  # fmt: skip


def _gel_can(paint: str, fill: Fill, scent: str) -> list[str]:
    """A gel can: a round tin in the scent's color, a label round it, and the twist lid whose slots
    show the gel."""
    side, label = drum(200, 120, 152, 196, 34), drum(200, 166, 152, 112, 34)
    spokes = []
    for k in range(12):
        a = math.pi * k / 6 + 0.26
        c, s = math.cos(a), math.sin(a)
        spokes.append(
            f"M{200 + 44 * c:.1f},{84 + 9 * s:.1f} L{200 + 108 * c:.1f},{84 + 21 * s:.1f}"
        )
    ridges = " ".join(
        f"M{200 + 156 * math.cos(a):.1f},{96 + 34 * math.sin(a):.1f} l0,20"
        for a in (math.pi * k / 30 for k in range(1, 30))
    )
    return [
        clip("tin", label),
        *solid(side, paint, "drum", 3),
        flat(label, CREAM),
        within("tin", flat(oval(200, 166, 152, 34), paint)),
        ink("M48,166 C48,185 116,200 200,200 C284,200 352,185 352,166 M48,278 C48,297 116,312 200,312 C284,312 352,297 352,278", 2, 0.8),
        _scent(scent, 200, 254, 0.94),
        wash(side, "drum"),
        *solid(drum(200, 92, 158, 24, 35), _shade(fill.base, 0.5), "drum", 3),
        ink(ridges, 2, 0.45, WHITE),
        *solid(oval(200, 88, 158, 36), _shade(fill.base, 0.3), "ball", 3),
        ink(" ".join(spokes), 11, 1, _shade(fill.base, 0.72)),
        ink(" ".join(spokes), 6, 1, _tint(fill.base, 0.3)),
        *solid(oval(200, 82, 32, 8), _shade(fill.base, 0.4), "ball", 2),
        gloss("M66,150 L66,296", 7, 0.5),
    ]  # fmt: skip


def car_scent(paint: str, fill: Fill, label: str | None, style: str = "card", scent: str = "") -> list[str]:  # fmt: skip
    """A car air freshener in the format its record sells, its scent on its label."""
    draw = {"vent_clip": _vent_clip, "gel_can": _gel_can}.get(style, _card)
    return [LIGHT, *draw(paint, fill, scent)]


# --------------------------------------------------------------------------
# Towels and mitts
# --------------------------------------------------------------------------


def _scatter(x0: float, y0: float, x1: float, y1: float, dx: float, dy: float) -> list[tuple[float, float]]:  # fmt: skip
    """Points over a box in rows ``dy`` apart, every second row moved half a step."""
    return [
        (x0 + dx * i + (dx / 2 if j % 2 else 0), y0 + dy * j)
        for j in range(int((y1 - y0) / dy) + 1)
        for i in range(int((x1 - x0) / dx) + 1)
    ]


def _loops(cid: str, points: list[tuple[float, float]], mark: str, color: str) -> list[str]:
    """A cloth's pile, cut to the clip ``cid``: ``mark`` at each point, in a shade and a tint."""
    dark, lit = _shade(color, 0.42), _tint(color, 0.5)
    low = " ".join(f"M{x + 1.5:g},{y + 2:g} {mark}" for x, y in points)
    high = " ".join(f"M{x:g},{y:g} {mark}" for x, y in points)
    return [within(cid, ink(low, 2.4, 0.55, dark)), within(cid, ink(high, 1.8, 0.7, lit))]


_TOWEL_TOP = "M84,78 Q200,68 316,78 Q330,80 334,92 L366,232 Q200,250 34,232 L66,92 Q70,80 84,78 Z"


def _folded(paint: str, fill: Fill) -> list[str]:
    """A drying towel folded in layers, its twisted loops and its stitched edge on top."""
    out = [clip("top", _TOWEL_TOP)]
    for k, y in reversed(list(enumerate((228, 256, 284, 312)))):
        inset = 2 * (k % 2)
        layer = (
            f"M{34 + inset},{y} Q200,{y + 18} {366 - inset},{y} Q{382 - inset},{y + 16} {366 - inset},{y + 34} "
            f"Q200,{y + 52} {34 + inset},{y + 34} Q{18 + inset},{y + 16} {34 + inset},{y} Z"
        )
        out += solid(layer, paint, "slab", 2.4)
        out.append(
            ink(
                f"M{40 + inset},{y + 24} Q200,{y + 42} {360 - inset},{y + 24}",
                1.6,
                0.5,
                _shade(fill.base, 0.5),
            )
        )
    edge = "M50,216 Q200,232 350,216"
    return [
        *out,
        _path(_TOWEL_TOP, paint, 2.6),
        *_loops("top", _scatter(30, 76, 372, 236, 17, 11), "q7,-8 11,1", fill.base),
        wash(_TOWEL_TOP, "matte"),
        ink(edge, 13, 1, _shade(fill.base, 0.24)),
        ink(edge, 2, 0.9, _tint(fill.base, 0.6)).replace("/>", ' stroke-dasharray="7 5"/>'),
        *solid(box(292, 244, 34, 50, 3), CREAM, "slab", 1.8),
        ink("M299,262 l20,0 M299,272 l20,0 M299,282 l12,0", 2.2, 0.6),
        gloss("M92,92 Q200,82 300,90", 6, 0.35),
    ]  # fmt: skip


def _cloth(paint: str, fill: Fill, towel_type: str) -> list[str]:
    """One cloth of a pack, folded in four, its open corners at the lower right: a glass cloth in a
    flat waffle weave, any other in short terry loops."""
    face = "M66,40 Q200,32 330,42 Q342,44 342,58 Q350,190 344,318 Q342,332 328,332 Q200,340 70,332 Q56,330 56,316 Q50,180 56,54 Q58,42 66,40 Z"
    under = [
        part
        for k in (2, 1)
        for part in solid(
            f'M{70 + 6 * k},{60 + 8 * k} L{340 + 7 * k},{60 + 8 * k} Q{350 + 8 * k},{200 + 8 * k} {344 + 8 * k},{330 + 9 * k} Q200,{342 + 9 * k} {70 + 6 * k},{332 + 9 * k} Z',
            paint, "slab", 2.2)
    ]  # fmt: skip
    dark = _shade(fill.base, 0.4)
    if towel_type == "Glass Cloth":
        across = " ".join(f"M40,{y} L360,{y}" for y in range(44, 340, 14))
        down = " ".join(f"M{x},30 L{x},345" for x in range(60, 350, 14))
        lit = " ".join(
            f"M{x + 3},{y + 11} l0,-8 l8,0" for x in range(60, 350, 14) for y in range(44, 330, 14)
        )
        pile = [within("cloth", ink(f"{across} {down}", 1.8, 0.5, dark)),
                within("cloth", ink(lit, 1.5, 0.6, _tint(fill.base, 0.55)))]  # fmt: skip
    else:
        pile = _loops("cloth", _scatter(52, 42, 352, 344, 13, 10), "q5,-7 8,0", fill.base)
    return [
        clip("cloth", face),
        *under,
        _path(face, paint, 2.6),
        *pile,
        wash(face, "matte"),
        ink("M60,188 Q200,180 346,190", 6, 0.32, dark),
        ink("M60,183 Q200,175 346,185", 3, 0.45, WHITE),
        gloss("M78,60 Q190,52 300,60", 6, 0.35),
    ]


def microfiber(paint: str, fill: Fill, label: str | None, style: str = "folded", towel_type: str = "") -> list[str]:  # fmt: skip
    """A folded drying towel, or one folded cloth of the pack (style ``stack``)."""
    own = _folded(paint, fill) if style == "folded" else _cloth(paint, fill, towel_type)
    return [LIGHT, *own]


_MITT = ((200, 34), (272, 48), (322, 104), (326, 190), (314, 286), (200, 300), (86, 286), (74, 190), (78, 104), (128, 48))  # fmt: skip


def _half(y: float) -> float:
    """Half the mitt's width at the height ``y``: round at the fingers, straight down the palm."""
    return 124 * math.pow(1 - math.pow(max(0.0, (150 - y) / 122), 2.4), 1 / 2.4)


def _noodles(fill: Fill) -> list[str]:
    """Rows of plump chenille noodles hanging down the mitt, each row over the one below it."""
    out = []
    for j in reversed(range(11)):
        y = 40 + 23 * j
        half = _half(y + 6) - 9
        n = round(2 * half / 18)
        xs = [200 - half + 2 * half * (i + 0.5) / n + (3 if j % 2 else -3) for i in range(n)]
        lean = [(i * 7 + j * 5) % 5 - 2 + (x - 200) * 0.05 for i, x in enumerate(xs)]
        d = " ".join(
            f"M{x:.1f},{y} q{k:.1f},10 {1.4 * k:.1f},20" for x, k in zip(xs, lean, strict=True)
        )
        high = " ".join(
            f"M{x - 3:.1f},{y} q{k:.1f},8 {1.2 * k:.1f},14" for x, k in zip(xs, lean, strict=True)
        )
        out += [
            ink(d, 19, 1, _shade(fill.base, 0.5)),
            ink(d, 15.5, 1, fill.base),
            ink(high, 4, 0.75, _tint(fill.base, 0.5)),
        ]
    return out  # fmt: skip


#: One lock of wool, curled three ways.
LOCKS = ("q3,-10 13,-7 q7,4 1,9", "q-2,-9 -12,-9 q-9,3 -4,10", "q9,-1 10,8 q-1,8 -9,5")


def wool(points: list[tuple[float, float]], color: str) -> list[str]:
    """Locks of wool at ``points``, each curled its own way: their shade, then their light."""

    def locks(dx: float, dy: float, every: int) -> str:
        return " ".join(
            f"M{x + dx + (k * 5) % 7:g},{y + dy + (k * 3) % 5:g} {LOCKS[k * k % 3]}"
            for k, (x, y) in enumerate(points)
            if k % every == 0
        )

    return [
        ink(locks(1.5, 2.5, 1), 4.6, 0.5, _shade(color, 0.34)),
        ink(locks(0, 0, 1), 3.2, 0.9, _tint(color, 0.3)),
        ink(locks(-4, -5, 2), 2.2, 0.8, _tint(color, 0.7)),
    ]


def _curls(fill: Fill) -> list[str]:
    """Lambswool: tufts standing past the mitt's edge, and locks of wool all over it."""
    edge = [
        (200 + side * (_half(y) - 7), y) for y in map(float, range(48, 290, 20)) for side in (-1, 1)
    ]
    edge += [(x, 38 + abs(x - 200) * 0.1) for x in range(150, 260, 20)]
    tufts = " ".join(oval(round(x), y, 15, 14) for x, y in edge)
    points = [(x, y) for x, y in _scatter(84, 44, 318, 290, 17, 13) if abs(x - 200) < _half(y)]
    return [ink(tufts, 3.4, 1, _shade(fill.base, 0.5)), flat(tufts, fill.base),
            flat(blob(*_MITT), fill.base), *wool(points, fill.base)]  # fmt: skip


def wash_pile(paint: str, fill: Fill, label: str | None, style: str = "chenille") -> list[str]:
    """A wash mitt: a deep pile over its palm, and a knitted elastic cuff at the wrist."""
    palm = blob(*_MITT)
    cuff = "M98,288 Q200,304 302,288 L294,346 Q200,364 106,346 Z"
    ribs = " ".join(
        f"M{x},{296 + 5 * (1 - ((x - 200) / 100) ** 2):.1f} L{200 + (x - 200) * 0.94:.1f},{342 + 9 * (1 - ((x - 200) / 100) ** 2):.1f}"
        for x in range(108, 300, 9)
    )
    return [
        LIGHT,
        *solid(cuff, _shade(fill.base, 0.3), "drum", 2.6),
        ink(ribs, 2.6, 0.5, _shade(fill.base, 0.65)),
        _path(palm, paint, 2.6, "", _shade(fill.base, 0.5)),
        *(_curls(fill) if style == "lambswool" else _noodles(fill)),
        wash(palm, "matte"),
        gloss("M108,112 Q122,70 166,56", 8, 0.28),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Washer fluid
# --------------------------------------------------------------------------

_JUG = (
    "M60,146 Q60,112 92,104 L106,98 L106,74 L176,74 L176,92 Q186,70 214,68 L292,68 Q342,70 342,122 "
    "L342,336 Q342,360 316,360 L86,360 Q60,360 60,336 Z"
)
#: The opening under the handle, drawn against the jug's outline so that it is cut out of it.
_GRIP = "M226,96 Q206,98 204,118 Q206,136 226,136 L292,136 Q310,134 310,116 Q308,98 292,96 Z"


def _flake(cx: float, cy: float, r: float, color: str) -> str:
    arm = f"M0,0 L0,{-r:g} M{-r * 0.3:g},{-r * 0.92:g} L0,{-r * 0.6:g} L{r * 0.3:g},{-r * 0.92:g}"
    arms = "".join(_turned(ink(arm, r * 0.17, 1, color), [60 * k for k in range(6)]))
    return f'<g transform="translate({cx:g} {cy:g})">{arms}</g>'


def _sun(cx: float, cy: float, r: float) -> str:
    ray = ink(f"M0,{-r * 0.72:g} L0,{-r:g}", r * 0.17, 1, "#e79a1e")
    rays = "".join(_turned(ray, [45 * k for k in range(8)]))
    return f'<g transform="translate({cx:g} {cy:g})">{rays}{flat(oval(0, 0, r * 0.52, r * 0.52), "#f4b93a")}</g>'


def _bug(cx: float, cy: float) -> str:
    legs = "M-9,-4 l-13,-8 M-10,4 l-15,0 M-9,11 l-12,9 M9,-4 l13,-8 M10,4 l15,0 M9,11 l12,9 M-4,-16 l-6,-9 M4,-16 l6,-9"
    body = flat(oval(0, 5, 11, 15) + " " + oval(0, -13, 7, 6), "#3c4a33")
    struck = ink("M-25,25 L25,-25", 5, 1, "#c8312e") + _path(
        oval(0, 0, 34, 34), "none", 5, "", "#c8312e"
    )
    return f'<g transform="translate({cx:g} {cy:g}) scale(.86)">{ink(legs, 3, 1, "#3c4a33")}{body}{struck}</g>'


def _blend(blend: str) -> list[str]:
    """The mark of what the fluid is for: frost, insects, or the year round."""
    if blend == "De-Icer":
        return [_flake(132, 306, 26, "#2f7fb5"), _flake(178, 312, 17, "#6fb0d6")]
    if blend == "Bug Remover":
        return [_bug(150, 308)]
    return [_sun(128, 307, 24), _flake(180, 307, 22, "#2f7fb5")]


def washer_jug(paint: str, fill: Fill, label: str | None, blend: str = "", fluid_form: str = "") -> list[str]:  # fmt: skip
    """A jug of washer fluid: a molded handle, a ribbed cap over the spout, a level strip, and a
    windshield under its wiper on the label. A concentrate's label has its drop and its water."""
    glass = "M112,262 L134,202 Q200,190 266,202 L288,262 Q200,250 112,262 Z"
    fan = "M200,262 L150,214 Q200,196 252,222 Z"
    ready = [
        flat("M232,286 Q248,308 248,318 Q246,331 232,332 Q218,331 216,318 Q216,308 232,286 Z", "#3f93cf"),
        gloss("M224,316 Q225,323 230,325", 3, 0.8),
    ]  # fmt: skip
    mixed = [
        *ready,
        ink("M262,305 l0,16 M254,313 l16,0", 4, 1, "#39424e"),
        flat("M285,302 Q294,314 294,320 Q293,328 285,328 Q277,328 276,320 Q276,314 285,302 Z", "#a9d3ec"),
    ]  # fmt: skip
    return [
        LIGHT,
        *solid(box(98, 30, 86, 50, 9), _shade(fill.accent, 0.1), "drum", 2.6),
        ink(" ".join(f"M{x},36 L{x},74" for x in range(108, 180, 9)), 2, 0.4, WHITE),
        *solid(f"{_JUG} {_GRIP}", paint, "drum", 3),
        ink("M196,118 Q198,146 228,148 L296,148", 5, 0.3, "#000000"),
        flat("M60,338 L342,338 Q342,360 316,360 L86,360 Q60,360 60,338 Z", "#000000", 0.16),
        flat(box(70, 158, 13, 186, 6), _tint(fill.base, 0.6)),
        ink(" ".join(f"M70,{y} l8,0" for y in range(176, 340, 18)), 1.8, 0.8),
        *solid(box(96, 168, 208, 174, 12), CREAM, "slab", 2),
        flat("M96,192 L96,180 Q96,168 108,168 L292,168 Q304,168 304,180 L304,192 Z", fill.base),
        _path(glass, "#bfe0f2", 2.4),
        flat(fan, WHITE, 0.75),
        ink("M200,266 L150,214", 5, 1, "#30353d"),
        ink("M200,266 L252,222", 3, 0.25, "#30353d"),
        flat(oval(200, 266, 6, 6), "#30353d"),
        *_blend(blend),
        *(mixed if fluid_form == "Concentrate" else ready),
        gloss("M76,150 Q76,124 98,116", 6, 0.6),
    ]  # fmt: skip


DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "car scent": car_scent,
    "microfiber": microfiber,
    "wash pile": wash_pile,
    "washer jug": washer_jug,
}
