"""Outdoors and winter-sports shapes for the retail drawing kit (gen#959, slice 3).

Each product is drawn as what it is, so a cooler never reads as a tackle box and a snowboard never
as a skateboard. Outlines are the kit's ink, and the record's fill (color and pattern) paints the
main surface: a pack's body, a cooler's box, a bottle's wall, a light's housing, a lock's body, a
sled's deck, a board's top sheet and a goggle's frame.

===============  ==========================================  ====================================
shape            draws                                       params
===============  ==========================================  ====================================
hiking_backpack  a pack from the front with its side          pack_frame (internal frame, external
                 pockets and its lid or roll top              frame, frameless)
cooler           a cooler from the front                     cooler_type (hard, soft, wheeled)
bottle_insul     a wide bottle and its lid                   bottle_lid (straw lid, chug lid,
                                                             screw cap)
bike_light       a light, its lens to the left, on its       light_position (front, rear,
                 strap mount                                 twin-pack)
bike_lock        a U lock, steel links from a sleeve to a    lock_type (shackle, chain, folding,
                 padlock, a coiled cable or a folded lock    cable)
sled             a sled from above, a long one laid across   sled_type (toboggan, saucer,
                 the diagonal                                steerable)
snowboard        a board across the diagonal, its bindings   board_profile (camber, rocker, flat)
                 on it and its profile beside it
ski_goggles      goggles face on, their strap looped         lens_shape (spherical, cylindrical,
                 behind                                      toric)
===============  ==========================================  ====================================

Each is drawn across the product area, lit from the upper left by one gradient over the record's
fill (``kit_textured._light``), with a ground shadow, so it fills at least half of the product
area, textured (gen#1202, ``tests/test_outdoor_fill_1202.py``). A snowboard is long and thin:
laid across the diagonal it fills less, and the test holds it at its own measured floor.

Each param's values are the lower-cased attribute values of the spec rows, so a derived style that
changes a cooler's ``cooler_type`` or a lock's ``lock_type`` draws what it states (gen#512). A
drawing never prints a capacity, a length or a size: a style's SKUs share one image per colorway.
Every param is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import POLE, _ell, _label, _rect, _tilted
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The dark webbing of a strap, a wheel's tyre and a lock's shackle coat.
STRAP = "#33363c"
#: The steel of a lid's hinge, a lock's shackle and a bottle's rim.
STEEL = "#b8bec6"
#: The lens of a light and a goggle's mirrored glass.
LENS = "#dfe7ee"
#: The red lens of a rear light.
RED_LENS = "#d84a3a"
#: The pull rope of a sled.
ROPE = "#e9dfc6"
#: The gradient every outdoor drawing is lit by.
LIGHT = "outdoor-light"


def _box(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    """A rectangle with rounded corners of radius ``r``, as path data."""
    return (
        f"M{x0 + r},{y0} L{x1 - r},{y0} Q{x1},{y0} {x1},{y0 + r} L{x1},{y1 - r} Q{x1},{y1} {x1 - r},{y1} "
        f"L{x0 + r},{y1} Q{x0},{y1} {x0},{y1 - r} L{x0},{y0 + r} Q{x0},{y0} {x0 + r},{y0} Z"
    )


def _oval(cx: float, cy: float, rx: float, ry: float, sweep: int = 0) -> str:
    """An ellipse as path data, drawn one way (``sweep`` 0) or the other (1), so an oval drawn
    one way and a smaller one the other leave the smaller unpainted (a ring)."""
    return f"M{cx - rx},{cy} A{rx},{ry} 0 1,{sweep} {cx + rx},{cy} A{rx},{ry} 0 1,{sweep} {cx - rx},{cy} Z"


def hiking_backpack(
    paint: str, fill: Fill, label: str | None, pack_frame: str = "internal frame"
) -> list[str]:
    """A pack from the front with its side pockets: an ``internal frame`` pack shows a hip belt
    with padded wings and a top lid, an ``external frame`` one its bare frame rails beside the
    bag, and a ``frameless`` one a roll top and a cord grid on its front."""
    kind = pack_frame.lower()
    dark = _shade(fill.base, 0.3)
    out = [_light(LIGHT), _shadow(200, 360, 150)]
    if kind == "external frame":
        out += [
            *_shaded(_box(74, 40, 96, 358, 8), POLE, LIGHT),
            *_shaded(_box(304, 40, 326, 358, 8), POLE, LIGHT),
            _line("M86,76 L314,76 M86,346 L314,346", 8, stroke=POLE),
        ]
    out += [
        *_shaded(_box(78, 214, 110, 344, 12), dark, LIGHT),
        *_shaded(_box(290, 214, 322, 344, 12), dark, LIGHT),
        *_shaded("M104,112 Q104,62 200,58 Q296,62 296,112 L306,330 Q306,358 278,358 L122,358 Q94,358 94,330 Z", paint, LIGHT),
        *_shaded(_box(136, 196, 264, 322, 20), _tint(fill.base, 0.18), LIGHT),
        _line("M148,212 L252,212", LW_DETAIL),
        _line("M120,150 L120,330 M280,150 L280,330", 5, stroke=STRAP),
    ]
    if kind == "frameless":
        out += [
            *_shaded(_box(116, 30, 284, 84, 14), dark, LIGHT),
            _line("M120,48 L280,48 M120,64 L280,64", LW_DETAIL, ' stroke-opacity=".5"', STRAP),
            _line("M150,232 L250,304 M250,232 L150,304 M150,232 L250,232 L250,304 L150,304 Z", LW_DETAIL, stroke=STRAP),
        ]
    else:
        out += _shaded("M108,114 Q110,66 200,62 Q290,66 292,114 Q200,138 108,114 Z", dark, LIGHT)
        out.append(_rect(186, 120, 28, 30, STEEL, 4))
    if kind == "internal frame":
        out += [
            *_shaded("M48,276 L104,266 L104,322 L48,330 Z", STRAP, LIGHT),
            *_shaded("M352,276 L296,266 L296,322 L352,330 Z", STRAP, LIGHT),
            _rect(184, 300, 32, 30, STEEL, 4),
        ]
    out.append(_highlight("M112,128 L108,330", 8, 0.4))
    return _label(out, label)


def cooler(paint: str, fill: Fill, label: str | None, cooler_type: str = "hard") -> list[str]:
    """A cooler from the front: a ``hard`` cooler is a box with a lid, latches and rope
    handles, a ``soft`` one a rounded bag with a zip lid, a front pocket and a shoulder strap,
    and a ``wheeled`` one a box with a tow handle and two wheels."""
    kind = cooler_type.lower()
    dark = _shade(fill.base, 0.3)
    out = [_light(LIGHT), _shadow(200, 360, 160)]
    if kind == "soft":
        return _label(
            [
                *out,
                _line("M92,140 Q200,20 308,140", 12, stroke=STRAP),
                *_shaded(_box(52, 116, 348, 358, 40), paint, LIGHT),
                *_shaded(_box(60, 116, 340, 156, 20), dark, LIGHT),
                _line("M72,136 L328,136", 3, ' stroke-dasharray="4 3"', STEEL),
                _rect(286, 128, 28, 14, STEEL, 3),
                *_shaded(_box(108, 212, 292, 322, 18), _tint(fill.base, 0.2), LIGHT),
                _line("M120,228 L280,228", 3, ' stroke-dasharray="4 3"', STEEL),
                _highlight("M70,176 L68,330", 8, 0.4),
            ],
            label,
        )
    top = 108 if kind == "wheeled" else 128
    out += [
        *_shaded(f"M52,{top + 24} L348,{top + 24} L352,326 Q352,350 328,350 L72,350 Q48,350 48,326 Z", paint, LIGHT),
        *_shaded(_box(40, top, 360, top + 46, 12), dark, LIGHT),
        _rect(96, top + 46, 26, 34, STEEL, 4),
        _rect(278, top + 46, 26, 34, STEEL, 4),
        _line(f"M64,{top + 70} L64,{top + 120} M336,{top + 70} L336,{top + 120}", 7, stroke=STRAP),
        _line("M60,318 L340,318", LW_DETAIL),
        _highlight(f"M66,{top + 70} L62,326", 8, 0.4),
    ]
    if kind == "wheeled":
        out += [
            _line(f"M320,{top} L332,40 L376,40", 10, stroke=POLE),
            _ell(96, 334, 30, 30, STRAP),
            _ell(96, 334, 10, 10, STEEL),
            _ell(304, 334, 30, 30, STRAP),
            _ell(304, 334, 10, 10, STEEL),
        ]
    else:
        out += [_rect(156, top - 16, 88, 18, STRAP, 6), _ell(80, 330, 8, 8, STEEL, LW_DETAIL)]
    return _label(out, label)


def bottle_insul(
    paint: str, fill: Fill, label: str | None, bottle_lid: str = "screw cap"
) -> list[str]:
    """A wide bottle with a steel rim: a ``straw lid`` carries a flip straw and a loop, a
    ``chug lid`` a wide spout under a flip cap, and a ``screw cap`` a ridged cap with a carry
    loop."""
    kind = bottle_lid.lower()
    dark = _shade(fill.base, 0.3)
    out = [
        _light(LIGHT),
        _shadow(200, 360, 120),
        *_shaded("M92,128 Q92,96 124,94 L276,94 Q308,96 308,128 L310,332 Q310,360 282,360 L118,360 Q90,360 90,332 Z", paint, LIGHT),
        *_shaded(_box(112, 86, 288, 110, 6), STEEL, LIGHT),
        _line("M94,334 L306,334", LW_DETAIL, stroke=dark),
        _highlight("M112,134 L112,330", 10, 0.45),
    ]
    if kind == "straw lid":
        out += [
            *_shaded(_box(124, 38, 276, 90, 16), STRAP, LIGHT),
            *_shaded("M188,40 L196,30 L212,30 L216,40 Z", _tint(STRAP, 0.6), LIGHT),
            _path("M252,50 Q306,40 296,90", "none", 9, stroke=STRAP),
        ]
    elif kind == "chug lid":
        out += [
            *_shaded(_box(124, 50, 276, 90, 12), STRAP, LIGHT),
            *_shaded("M172,52 L228,52 L222,32 L178,32 Z", STEEL, LIGHT),
            _path("M236,56 Q290,30 284,84", "none", 9, stroke=STRAP),
        ]
    else:
        out += [
            *_shaded(_box(128, 40, 272, 90, 10), STRAP, LIGHT),
            _line(" ".join(f"M{140 + 16 * i},48 L{140 + 16 * i},84" for i in range(9)), LW_DETAIL, ' stroke-opacity=".5"', STEEL),
            _path("M168,42 Q200,0 232,42", "none", 10, stroke=STRAP),
        ]
    return _label(out, label)


def _front_light(x0: float, y0: float, x1: float, y1: float, paint: str) -> list[str]:
    """A front light's housing from the side, its round white lens to the left, on its mount."""
    h = y1 - y0
    mx = (x0 + x1) / 2
    return [
        *_shaded(_box(mx - 40, y1 - 10, mx + 40, y1 + h * 0.32, 10), STRAP, LIGHT),
        *_shaded(_box(x0, y0, x1, y1, h * 0.3), paint, LIGHT),
        _line(" ".join(f"M{x0 + (x1 - x0) * (0.45 + 0.08 * i)},{y0 + 8} L{x0 + (x1 - x0) * (0.45 + 0.08 * i)},{y1 - 8}" for i in range(5)), LW_DETAIL, ' stroke-opacity=".4"', STRAP),
        *_shaded(_oval(x0 + h * 0.3, (y0 + y1) / 2, h * 0.26, h * 0.42), LENS, LIGHT),
        _ell(x0 + h * 0.3, (y0 + y1) / 2, h * 0.11, h * 0.18, "#ffffff", LW_DETAIL),
        _rect(x0 + (x1 - x0) * 0.6, y0 - 8, 30, 12, STRAP, 4),
        _highlight(f"M{x0 + h * 0.7},{y0 + 14} L{x1 - 20},{y0 + 14}", 7, 0.45),
    ]


def _rear_light(x0: float, y0: float, x1: float, y1: float, paint: str) -> list[str]:
    """A rear light standing: its housing around a ribbed red lens."""
    w = x1 - x0
    return [
        *_shaded(_box(x0, y0, x1, y1, w * 0.2), paint, LIGHT),
        *_shaded(_box(x0 + w * 0.1, y0 + w * 0.12, x1 - w * 0.1, y1 - w * 0.12, w * 0.14), RED_LENS, LIGHT),
        _line(" ".join(f"M{x0 + w * 0.16},{y0 + (y1 - y0) * (0.2 + 0.12 * i)} L{x1 - w * 0.16},{y0 + (y1 - y0) * (0.2 + 0.12 * i)}" for i in range(6)), LW_DETAIL, stroke=_shade(RED_LENS, 0.4)),
        _highlight(f"M{x0 + w * 0.2},{y0 + w * 0.2} L{x0 + w * 0.2},{y1 - w * 0.3}", 6, 0.45),
    ]


def bike_light(
    paint: str, fill: Fill, label: str | None, light_position: str = "front"
) -> list[str]:
    """A light on its strap mount: a ``front`` light is a long finned housing with a round white
    lens, a ``rear`` one a tall housing with a ribbed red lens, and a ``twin-pack`` both."""
    kind = light_position.lower()
    out = [_light(LIGHT), _shadow(200, 360, 160)]
    if kind == "rear":
        out += [*_shaded(_box(160, 334, 240, 360, 6), STRAP, LIGHT), *_rear_light(94, 30, 306, 342, paint)]
    elif kind == "twin-pack":
        out += [*_front_light(28, 56, 254, 232, paint), *_rear_light(262, 70, 372, 358, paint)]
    else:
        out += _front_light(32, 96, 368, 284, paint)
    return _label(out, label)


#: The ring a coiled lock runs round: its center, and the middle of its band.
RING = (200.0, 194.0, 118.0)


def _on_ring(angle: float, r: float = RING[2]) -> tuple[float, float]:
    """The point of the ring at ``angle`` degrees, clockwise from the right."""
    turn = math.radians(angle)
    return RING[0] + r * math.cos(turn), RING[1] + r * math.sin(turn)


def _sleeve(start: float, end: float, half: float) -> str:
    """The band of the ring from ``start`` to ``end`` degrees clockwise, over half of the ring
    long, ``half`` wide each side of its middle, as path data."""
    outer, inner = RING[2] + half, RING[2] - half
    (x0, y0), (x1, y1) = _on_ring(start, outer), _on_ring(end, outer)
    (x2, y2), (x3, y3) = _on_ring(end, inner), _on_ring(start, inner)
    return (
        f"M{x0:.1f},{y0:.1f} A{outer:g},{outer:g} 0 1,1 {x1:.1f},{y1:.1f} "
        f"L{x2:.1f},{y2:.1f} A{inner:g},{inner:g} 0 1,0 {x3:.1f},{y3:.1f} Z"
    )


def _link(angle: float, flat: bool) -> list[str]:
    """One steel link of a chain on the ring at ``angle``: an open loop seen ``flat``, or the bar
    of a link seen on its edge."""
    x, y = (round(at) for at in _on_ring(angle))
    if flat:
        loop = f"{_oval(x, y, 24, 33)} {_oval(x, y, 9, 18, 1)}"
        return _tilted(_shaded(loop, STEEL, LIGHT), angle, x, y)
    return _tilted(_shaded(_box(x - 8, y - 27, x + 8, y + 27, 8), _shade(STEEL, 0.2), LIGHT), angle, x, y)


def bike_lock(paint: str, fill: Fill, label: str | None, lock_type: str = "shackle") -> list[str]:
    """A lock: a ``shackle`` lock is a coated steel U in a crossbar, a ``chain`` steel links that
    run out of both ends of a sleeve to their padlock, a ``folding`` lock its jointed plates folded
    flat by its lock body, and a ``cable`` lock a coil with its lock head."""
    kind = lock_type.lower()
    dark = _shade(fill.base, 0.3)
    out = [_light(LIGHT), _shadow(200, 360, 160)]
    if kind == "chain":
        out += _shaded(_sleeve(116, 338, 51), paint, LIGHT)
        out += [_line(_sleeve(120, 334, 39), LW_DETAIL, ' stroke-dasharray="10 8"', dark)]
        for flat in (False, True):
            for i, angle in enumerate((-14, 1, 16, 74, 89, 104)):
                if (i % 2 == 0) == flat:
                    out += _link(angle, flat)
        out += [
            _path("M264,262 Q306,186 348,262", "none", 20, stroke=INK),
            _path("M264,262 Q306,186 348,262", "none", 14, stroke=STEEL),
            *_shaded(_box(242, 254, 370, 358, 18), STRAP, LIGHT),
            _ell(306, 298, 11, 11, STEEL, LW_DETAIL),
            _path("M302,304 L310,304 L313,326 L299,326 Z", STEEL, LW_DETAIL),
            _highlight("M74,130 Q110,68 180,50", 8, 0.45),
        ]
        return _label(out, label)
    if kind == "cable":
        out += _shaded(f"{_disk(196, 194, 166)} {_disk(196, 194, 86, 1)}", paint, LIGHT)
        out += [_line(_disk(196, 194, r), LW_DETAIL, ' stroke-opacity=".5"', dark) for r in (106, 126, 146)]
        out += [*_shaded(_box(270, 250, 368, 350, 16), STRAP, LIGHT), _rect(290, 270, 58, 18, STEEL, 6)]
        out += [_ell(325, 312, 8, 8, STEEL, LW_DETAIL), _highlight("M80,120 Q120,60 190,46", 8, 0.45)]
        return _label(out, label)
    if kind == "folding":
        for i in range(6):
            out += _shaded(_box(40, 96 + 40 * i, 316, 134 + 40 * i, 16), paint if i % 2 == 0 else dark, LIGHT)
        out += [_ell(60, 115 + 40 * i, 7, 7, STEEL, LW_DETAIL) for i in range(6)]
        out += [*_shaded(_box(292, 140, 368, 310, 16), STRAP, LIGHT), _ell(330, 226, 10, 10, STEEL, LW_DETAIL)]
        out.append(_highlight("M66,108 L290,108", 6, 0.45))
        return _label(out, label)
    out += [
        *_shaded("M44,262 L44,186 A156,156 0 0,1 356,186 L356,262 L296,262 L296,186 A96,96 0 0,0 104,186 L104,262 Z", paint, LIGHT),
        *_shaded(_box(28, 240, 372, 356, 44), STEEL, LIGHT),
        _rect(28, 286, 46, 24, STRAP, 6),
        _ell(316, 298, 12, 12, STRAP, LW_DETAIL),
        _highlight("M60,250 Q66,120 140,60", 8, 0.45),
        _highlight("M72,264 L320,264", 6, 0.45),
    ]
    return _label(out, label)


#: How far a long sled is turned: its nose to the upper left, its tail to the lower right.
SLED_TURN = -45


def _toboggan(paint: str, dark: str) -> list[str]:
    """A toboggan's parts from above, nose up: lengthwise slats under three crossbars, the nose
    rolled back over the deck, and a rope from the nose back to the last crossbar's ends."""
    rope = "M118,70 C98,150 106,236 130,298 M282,70 C302,150 294,236 270,298"
    return [
        *_shaded("M102,60 L298,60 L298,316 Q298,362 252,362 L148,362 Q102,362 102,316 Z", paint, LIGHT),
        _line(" ".join(f"M{x},90 L{x},360" for x in (141, 180, 220, 259)), LW_DETAIL, stroke=dark),
        *[part for y in (140, 214, 288) for part in _shaded(_box(102, y, 298, y + 18, 5), dark, LIGHT)],
        _line(rope, 9),
        _line(rope, 5, stroke=ROPE),
        *[_ell(x, 298, 8, 8, STEEL, LW_DETAIL) for x in (130, 270)],
        *_shaded("M94,62 Q94,28 128,28 L272,28 Q306,28 306,62 Q306,96 272,96 L128,96 Q94,96 94,62 Z", paint, LIGHT),
        _line("M112,86 Q200,92 288,86", LW_DETAIL, stroke=dark),
        *[_line(f"M{x + 13},62 a13,13 0 1,0 -13,13 a8,8 0 1,0 -5,-14", 3, stroke=dark) for x in (124, 276)],
        _highlight("M130,40 L266,40", 7, 0.5),
        _highlight("M116,166 L116,204", 6, 0.4),
    ]


def _steerable(paint: str, dark: str) -> list[str]:
    """A steerable sled's parts from above, nose up: a slatted deck on two steel runners whose
    tips curl in past the nose, and a steering bar across its front."""
    left = "M89,330 L89,92 Q89,32 150,27 Q162,27 162,38 Q162,49 150,49 Q111,54 111,92 L111,330 Q111,341 100,341 Q89,341 89,330 Z"
    right = "M311,330 L311,92 Q311,32 250,27 Q238,27 238,38 Q238,49 250,49 Q289,54 289,92 L289,330 Q289,341 300,341 Q311,341 311,330 Z"
    return [
        *_shaded(left, STEEL, LIGHT),
        *_shaded(right, STEEL, LIGHT),
        *_shaded("M112,104 Q116,40 200,30 Q284,40 288,104 L288,326 Q288,362 252,362 L148,362 Q112,362 112,326 Z", paint, LIGHT),
        _line("M156,122 L156,360 M200,122 L200,360 M244,122 L244,360", LW_DETAIL, stroke=dark),
        *[part for y in (190, 290) for part in _shaded(_box(90, y, 310, y + 20, 5), dark, LIGHT)],
        *_shaded(_box(56, 96, 344, 122, 13), STRAP, LIGHT),
        _ell(200, 109, 9, 9, STEEL, LW_DETAIL),
        _highlight("M128,136 L128,180", 6, 0.4),
    ]


def sled(paint: str, fill: Fill, label: str | None, sled_type: str = "toboggan") -> list[str]:
    """A sled from above: a ``toboggan`` is a long slatted deck across the diagonal, its nose
    curled back over it and a rope run from the nose to the deck, a ``saucer`` a round dish with
    two handles, and a ``steerable`` sled a deck on two runners with a steering bar."""
    kind = sled_type.lower()
    dark = _shade(fill.base, 0.3)
    out = [_light(LIGHT), _shadow(200, 362, 160)]
    if kind == "saucer":
        out += [
            *_shaded(_disk(200, 195, 167), paint, LIGHT),
            _ell(200, 195, 120, 120, "none", LW_DETAIL),
            _rect(52, 180, 40, 30, STRAP, 8),
            _rect(308, 180, 40, 30, STRAP, 8),
            _highlight("M90,120 Q130,60 210,46", 8, 0.45),
        ]
        return _label(out, label)
    parts = _steerable(paint, dark) if kind == "steerable" else _toboggan(paint, dark)
    return _label([*out, *_tilted(parts, SLED_TURN, 200, 195)], label)


def snowboard(
    paint: str, fill: Fill, label: str | None, board_profile: str = "camber"
) -> list[str]:
    """A board across the diagonal with two bindings, its edge drawn beside it from the side:
    ``camber`` arches up between the contact points, ``rocker`` bows down, and ``flat`` lies
    straight."""
    kind = board_profile.lower()
    dark = _shade(fill.base, 0.3)
    edge = {
        "rocker": "M276,90 Q300,200 276,310",
        "flat": "M286,90 Q280,94 280,108 L280,292 Q280,306 286,310",
    }.get(kind, "M292,90 Q274,96 278,114 Q270,200 278,286 Q274,304 292,310")
    parts = [
        *_shaded("M136,44 Q200,16 264,44 Q246,200 264,356 Q200,384 136,356 Q154,200 136,44 Z", paint, LIGHT),
        _line("M150,74 Q200,56 250,74", LW_DETAIL, stroke=dark),
        _line("M150,326 Q200,344 250,326", LW_DETAIL, stroke=dark),
        *[part for y in (116, 234) for part in (_rect(160, y, 80, 50, STRAP, 12), _rect(176, y + 10, 48, 30, STEEL, 6))],
        _highlight("M156,66 Q170,200 156,334", 7, 0.4),
        _line(edge, 7, stroke=_shade(fill.base, 0.45)),
    ]
    return _label([_light(LIGHT), _shadow(200, 360, 140), *_tilted(parts, 45)], label)


def ski_goggles(
    paint: str, fill: Fill, label: str | None, lens_shape: str = "spherical"
) -> list[str]:
    """Goggles face on, their strap looped behind: a ``spherical`` lens bulges top and bottom, a
    ``cylindrical`` lens is flat top to bottom with straight edges, and a ``toric`` lens sits
    between, its corners rounder."""
    kind = lens_shape.lower()
    lens = {
        "cylindrical": "M82,128 L318,128 L318,262 L236,262 Q200,232 164,262 L82,262 Z",
        "toric": "M82,132 Q200,100 318,132 L318,260 L236,266 Q200,236 164,266 L82,260 Z",
    }.get(
        kind,
        "M82,142 Q200,76 318,142 Q328,200 318,262 L236,270 Q200,238 164,270 L82,262 Q72,200 82,142 Z",
    )
    strap = f"{_oval(200, 198, 170, 148)} {_oval(200, 198, 140, 120, 1)}"
    return _label(
        [
            _light(LIGHT),
            _shadow(200, 360, 150),
            *_shaded(strap, _shade(fill.base, 0.45), LIGHT),
            _line(_oval(200, 198, 155, 134), 4, ' stroke-dasharray="14 10" stroke-opacity=".6"', _tint(fill.base, 0.3)),
            *_shaded("M58,118 Q200,58 342,118 Q366,200 344,296 L240,304 Q200,262 160,304 L56,296 Q34,200 58,118 Z", paint, LIGHT),
            *_shaded(lens, LENS, LIGHT),
            _path(lens, _tint(fill.base, 0.4), 0, ' fill-opacity=".35"'),
            _highlight("M104,150 Q150,124 206,118", 8, 0.6),
            _line("M100,240 Q140,254 164,252", LW_DETAIL, stroke=_shade(LENS, 0.3)),
        ],
        label,
    )


SHAPES = {
    "hiking_backpack": hiking_backpack,
    "cooler": cooler,
    "bottle_insul": bottle_insul,
    "bike_light": bike_light,
    "bike_lock": bike_lock,
    "sled": sled,
    "snowboard": snowboard,
    "ski_goggles": ski_goggles,
}
register(SHAPES)
