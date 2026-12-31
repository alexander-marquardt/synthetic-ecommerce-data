"""Spirits, mead, olive oil, vinegar and bottled sauce, each in the pack it is sold in (gen#1196).

All nine are the ``bottle`` shape of :mod:`kit_packs`, and :mod:`textured_looks` gives each type
the look named here. The record's color is the liquid's, seen through the glass; an olive oil's is
its glass, which is dark to keep the light out.

A tall bottle covers well under half of the product area, so a spirit and an olive oil stand beside
the carton or the tube they are boxed in. The other three are stout enough to stand alone: a mead's
stoneware flagon, a vinegar's glass flagon with its finger ring, and a sauce's squeezy bottle.

============  ====================================  ==============================
look          the bottle and its closure            beside it
============  ====================================  ==============================
gin           a round apothecary bottle, a cork     a carton with a juniper sprig
rum           a full-shouldered decanter, a cord    a carton with a sailing ship
              round its neck, a wooden stopper
vodka         a straight cylinder, a steel cap      a frosted carton, cut facets
whisky        a round-shouldered bottle, a capsule  a tube with a metal lid
tequila       a squat square bottle, a ball cork    a box with an agave
mead          a glazed stoneware flagon, a cork     nothing
              under wax
olive_oil     a square dark bottle, a pourer cap    a carton with an olive branch
vinegar       a glass flagon with a finger ring     nothing
sauce         a squeezy bottle: on its cap for a    nothing
              thick sauce, upright for a pourable
============  ====================================  ==============================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _panel,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_bottle_parts import (
    FLAT_LIGHT,
    ROUND_LIGHT,
    Step,
    carton,
    cork,
    glass,
    lit,
    outline,
    rect,
    screw_cap,
)

GOLD = "#c9a24a"
DARK_GLASS = "#10140e"
#: The oil's own color, where the light comes up through the foot of a dark bottle.
_GLOW = (
    '<linearGradient id="oil-glow" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#e0c03c" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#e0c03c" stop-opacity=".5"/></linearGradient>'
)
_LIGHTS = (ROUND_LIGHT, FLAT_LIGHT)


def _wrapped(cx: float, half: float, y: float, h: float, label: str | None) -> list[str]:
    """A paper label round a body ``half`` wide, shaded toward its far edge."""
    x, w = cx - half + 6, 2 * half - 12
    rx, ry = half, round(half * 0.1, 1)
    paper = f"M{x:g},{y:g} A{rx:g},{ry:g} 0 0 0 {x + w:g},{y:g} L{x + w:g},{y + h:g} A{rx:g},{ry:g} 0 0 1 {x:g},{y + h:g} Z"
    return [
        *_panel(x, y, w, h, label, 30, rim=(rx, ry)),
        f'<path d="{paper}" fill="url(#round-light)" fill-opacity=".55"/>',
    ]


def _title(label: str | None, cx: float, y: float, w: float, ink: str) -> list[str]:
    """The product's word again, printed on its carton."""
    return [_word(label, cx, y, w, 20, ink)] if label else []


def _sprig(cx: float, cy: float, stem: str, leaf: str, berry: str, needles: bool) -> list[str]:
    """A printed branch: juniper needles with their berries, or olive leaves with olives."""
    out = [
        _path(
            f"M{cx - 26:g},{cy + 48:g} Q{cx + 8:g},{cy + 10:g} {cx + 14:g},{cy - 48:g}",
            "none",
            3,
            stroke=stem,
        )
    ]
    for k in range(7):
        t = k / 6
        x, y = cx - 22 + 36 * t, cy + 40 - 84 * t
        for sign in (-1, 1):
            turn = -62 + 24 * t + sign * 48
            reach, wide = (26, 2.6) if needles else (30, 7)
            out.append(
                f'<path transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f})" '
                f'd="M0,0 Q{reach / 2:g},{-wide:g} {reach:g},0 Q{reach / 2:g},{wide:g} 0,0 Z" '
                f'fill="{leaf if sign > 0 else _shade(leaf, 0.2)}" stroke="{_shade(leaf, 0.5)}" stroke-width=".7"/>'
            )
    for dx, dy in ((-18, 12), (16, 16), (-6, -14), (24, -18)):
        rx, ry = (7, 7) if needles else (7, 9.5)
        out += [
            f'<ellipse cx="{cx + dx:g}" cy="{cy + dy:g}" rx="{rx}" ry="{ry}" fill="{berry}" stroke="{_shade(berry, 0.5)}" stroke-width="1"/>',
            f'<circle cx="{cx + dx - 2:g}" cy="{cy + dy - 3:g}" r="1.8" fill="#ffffff" fill-opacity=".7"/>',
        ]
    return out


def gin(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A round apothecary bottle under a cork, before its carton with a sprig of juniper."""
    cx, half = 268, 70
    side = (
        ((21, 142),),
        ((22, 152), (half, 166), (half, 206)),
        ((half, 344),),
        ((half, 354), (half - 10, 354)),
    )
    card = _mix("#e9efe6", paint, 0.25)
    return [
        *_LIGHTS,
        _shadow(200, 354, 150),
        *carton(58, 36, 164, 316, card, GOLD),
        *_sprig(150, 118, "#5b4a35", "#4f7f5c", "#3b4a7c", needles=True),
        *_title(label, 137, 200, 104, INK),
        *glass(cx, (21, 104), side, paint, 124),
        *cork(cx, 98, 17, 22),
        *lit(rect(cx - 26, 94, 52, 14), "#e3ecec"),
        *_wrapped(cx, half, 218, 96, label),
        _highlight(f"M{cx - 56},202 Q{cx - 56},180 {cx - 34},168", 5, 0.7),
        _highlight(f"M{cx - 50},346 L{cx + 50},346", 3, 0.7),
    ]  # fmt: skip


def rum(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A full-shouldered decanter with cord round its neck, before a carton with a ship."""
    cx, half = 270, 72
    side = (
        ((18, 126),),
        ((20, 142), (58, 143)),
        ((half, 146), (half, 170)),
        ((half - 12, 344),),
        ((half - 13, 354), (half - 24, 354)),
    )
    card, sail = "#5b3322", "#ecd9b4"
    cords = " ".join(f"M{cx - 21},{y} Q{cx},{y + 6} {cx + 21},{y - 2}" for y in range(94, 120, 5))
    hull = "M112,152 L176,152 Q172,170 158,172 L128,172 Q114,168 112,152 Z"
    sails = "M124,146 Q116,122 132,98 Q142,122 138,146 Z M142,146 Q136,112 146,82 Q166,112 160,146 Z M164,146 Q162,122 164,104 Q180,124 178,146 Z"
    return [
        *_LIGHTS,
        _shadow(200, 354, 152),
        *carton(56, 36, 162, 316, card, GOLD),
        _path(sails, sail, LW_DETAIL),
        _path(hull, GOLD, LW_DETAIL),
        _line("M106,182 q8,-7 16,0 t16,0 t16,0 t16,0 t16,0", 2.2, stroke=sail),
        *_title(label, 134, 208, 98, sail),
        *glass(cx, (18, 74), side, paint, 124, foot=16),
        _path(rect(cx - 21, 90, 42, 32), "#c9ab78", LW_DETAIL),
        _line(cords, 2, stroke="#7d6238"),
        *lit(rect(cx - 23, 70, 46, 10), "#e3ecec"),
        *lit(f"M{cx - 20},70 L{cx - 25},46 Q{cx - 25},40 {cx - 18},40 L{cx + 18},40 Q{cx + 25},40 {cx + 25},46 L{cx + 20},70 Z", "#7a4a28"),
        _line(f"M{cx - 22},52 Q{cx},58 {cx + 22},50 M{cx - 20},62 Q{cx},66 {cx + 20},60", 1.1, stroke="#4a2a14"),
        *_wrapped(cx, half - 6, 204, 100, label),
        _highlight(f"M{cx - 60},196 L{cx - 60},168 Q{cx - 58},154 {cx - 42},150", 5, 0.7),
        _highlight(f"M{cx - 42},345 L{cx + 42},345", 3, 0.7),
    ]  # fmt: skip


def vodka(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A straight clear cylinder under a steel cap, before a frosted carton cut in facets."""
    cx, half = 274, 60
    side = (
        ((20, 108),),
        ((22, 122), (half - 6, 124)),
        ((half, 126), (half, 136)),
        ((half, 346),),
        ((half, 354), (half - 8, 354)),
    )
    card = _mix("#a9c6d8", paint, 0.3)
    facets = (
        ("M78,64 L138,150 L78,190 Z", "#ffffff", 0.4),
        ("M222,64 L138,150 L222,206 Z", "#2f5f86", 0.22),
        ("M78,190 L138,150 L222,206 L150,262 Z", "#ffffff", 0.24),
        ("M78,190 L150,262 L78,326 Z", "#2f5f86", 0.18),
        ("M222,206 L150,262 L222,326 Z", "#ffffff", 0.32),
    )
    return [
        *_LIGHTS,
        _shadow(200, 354, 150),
        *carton(58, 32, 164, 320, card, "#cfd6dc"),
        *(f'<path d="{d}" fill="{c}" fill-opacity="{a}"/>' for d, c, a in facets),
        *_title(label, 146, 104, 116, "#1f3d59"),
        *glass(cx, (20, 78), side, paint, 100, foot=20),
        *screw_cap(cx, 82, 24, 40, "#b9c1c8"),
        *_wrapped(cx, half, 186, 108, label),
        _highlight(f"M{cx - 48},176 L{cx - 48},138", 5, 0.8),
        _highlight(f"M{cx - 42},347 L{cx + 42},347", 3, 0.8),
    ]  # fmt: skip


def whisky(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A round-shouldered bottle under its capsule, before the tube it is sold in."""
    cx, half = 272, 62
    side = (
        ((18, 124),),
        ((20, 146), (44, 156)),
        ((half, 164), (half, 190)),
        ((half, 346),),
        ((half, 354), (half - 8, 354)),
    )
    tube, x, w = "#26394a", 62, 150
    mid, r = x + w / 2, w / 2
    body = f"M{x},58 A{r:g},13 0 0 0 {x + w},58 L{x + w},338 A{r:g},13 0 0 1 {x},338 Z"

    def hoop(y: float, h: float) -> str:
        return (
            f"M{x},{y} A{r:g},13 0 0 0 {x + w},{y} L{x + w},{y + h} A{r:g},13 0 0 1 {x},{y + h} Z"
        )

    # a cask's head, its staves inside its hoops
    staves = " ".join(
        f"M{mid + d:g},{136 - math.sqrt(34**2 - d * d):.1f} L{mid + d:g},{136 + math.sqrt(34**2 - d * d):.1f}"
        for d in (-24, -12, 0, 12, 24)
    )
    return [
        *_LIGHTS,
        _shadow(198, 353, 140),
        *lit(body, tube),
        *lit(hoop(326, 12), GOLD, width=LW_DETAIL),
        *lit(hoop(48, 22), GOLD, width=LW_DETAIL),
        f'<ellipse cx="{mid:g}" cy="48" rx="{r:g}" ry="13" fill="{_tint(GOLD, 0.35)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<circle cx="{mid:g}" cy="136" r="42" fill="{GOLD}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<circle cx="{mid:g}" cy="136" r="34" fill="#a8743c" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _line(staves, 1.4, stroke="#5e3b18"),
        *_title(label, mid - 4, 206, 112, _tint(GOLD, 0.45)),
        *glass(cx, (18, 86), side, paint, 122, foot=16),
        *lit(f"M{cx - 20},52 L{cx + 20},52 L{cx + 22},112 L{cx - 22},112 Z", "#2a2326"),
        _path(rect(cx - 21, 74, 42, 5), GOLD, 0.8),
        *_wrapped(cx, half, 206, 98, label),
        _highlight(f"M{cx - 50},198 Q{cx - 50},176 {cx - 32},166", 5, 0.7),
        _highlight(f"M{cx - 44},346 L{cx + 44},346", 3, 0.7),
    ]  # fmt: skip


def _agave(cx: float, foot: float, size: float, leaf: str) -> list[str]:
    out = []
    for turn in (-78, 78, -58, 58, -38, 38, -19, 19, 0):
        tone = leaf if turn <= 0 else _shade(leaf, 0.22)
        out.append(
            f'<path transform="translate({cx:g} {foot:g}) rotate({turn})" d="M-4,0 Q-9,{-size * 0.55:.1f} 0,{-size:g} Q9,{-size * 0.55:.1f} 4,0 Z" fill="{tone}" stroke="{_shade(leaf, 0.5)}" stroke-width="1"/>'
        )
    return out


def tequila(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A squat square bottle with a heavy foot and a ball cork, before a box with an agave."""
    cx, half = 262, 76
    side = (
        ((20, 148),),
        ((22, 160), (half - 12, 164)),
        ((half, 166), (half, 180)),
        ((half, 346),),
        ((half, 354), (half - 8, 354)),
    )
    card = "#e6e0b8"
    return [
        *_LIGHTS,
        _shadow(200, 354, 152),
        *carton(62, 42, 166, 310, card, "#5d8a4a"),
        *_agave(150, 148, 62, "#5f9a72"),
        _path("M112,148 Q150,140 190,148 L190,156 L112,156 Z", "#b3743c", LW_DETAIL),
        *_title(label, 134, 186, 90, "#2f4a30"),
        *glass(cx, (20, 116), side, paint, 146, wall=8, foot=24, light="flat-light"),
        # the edge where the square bottle turns to its shaded side
        f'<path d="M{cx + half - 16},172 L{cx + half - 2},176 L{cx + half - 2},346 L{cx + half - 16},340 Z" fill="#000000" fill-opacity=".14"/>',
        *cork(cx, 114, 15, 16),
        f'<circle cx="{cx}" cy="80" r="24" fill="#d9b98a" stroke="{INK}" stroke-width="3"/>',
        f'<circle cx="{cx}" cy="80" r="24" fill="url(#round-light)"/>',
        *lit(rect(cx - 25, 110, 50, 12), "#e3ecec"),
        # the ribbon round its neck
        _path(rect(cx - 21, 128, 42, 9), "#5d8a4a", LW_DETAIL),
        *_panel(cx - 60, 206, 120, 98, label, 30),
        _highlight(f"M{cx - 66},326 L{cx - 66},186 Q{cx - 64},174 {cx - 50},172", 5, 0.75),
        _highlight(f"M{cx - 60},342 L{cx + 60},342", 4, 0.8),
    ]  # fmt: skip


def olive_oil(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A square bottle in its own dark glass under a pourer cap, before a carton with an olive
    branch. The oil shows as a warmer light low in the glass."""
    cx, half = 272, 56
    side = (
        ((17, 120),),
        ((18, 138), (half - 8, 144)),
        ((half, 146), (half, 158)),
        ((half, 348),),
        ((half, 354), (half - 6, 354)),
    )
    cap = "#23262a"
    return [
        *_LIGHTS,
        _shadow(200, 354, 150),
        *carton(56, 32, 170, 320, "#efe6cc", fill.accent),
        *_sprig(152, 118, "#6b5836", "#7d9153", "#3f4a2a", needles=False),
        *_title(label, 146, 200, 120, "#3b4a22"),
        *glass(cx, (17, 82), side, paint, 112, tint=_mix(paint, DARK_GLASS, 0.35), foot=12, light="flat-light"),
        _GLOW,
        f'<path d="{rect(cx - half + 7, 296, 2 * half - 14, 45)}" fill="url(#oil-glow)"/>',
        f'<path d="M{cx + half - 14},150 L{cx + half - 2},154 L{cx + half - 2},348 L{cx + half - 14},342 Z" fill="#000000" fill-opacity=".18"/>',
        *screw_cap(cx, 88, 20, 42, cap),
        _path(rect(cx - 20, 88, 40, 14), fill.accent, LW_DETAIL),
        *_panel(cx - 48, 184, 92, 112, label, 30),
        _highlight(f"M{cx - 49},172 L{cx - 49},160 Q{cx - 47},152 {cx - 34},149", 4, 0.6),
        _highlight(f"M{cx - 51},304 L{cx - 51},340", 4, 0.5),
    ]  # fmt: skip


_DRUPES = (
    (-24, -16),
    (-8, -18),
    (8, -18),
    (24, -16),
    (-16, -3),
    (0, -4),
    (16, -3),
    (-8, 11),
    (8, 11),
    (0, 25),
)


def _grapes(cx: float, cy: float, skin: str) -> list[str]:
    """A bunch of grapes under its leaf, printed on a wine vinegar that has no label word."""
    return [
        _line(f"M{cx},{cy - 22} Q{cx + 2},{cy - 34} {cx + 12},{cy - 40}", 3, stroke="#5b4a35"),
        _path(f"M{cx - 2},{cy - 28} Q{cx - 34},{cy - 50} {cx - 44},{cy - 26} Q{cx - 26},{cy - 14} {cx - 2},{cy - 28} Z", "#6d8f4e", LW_DETAIL),
        *(
            f'<circle cx="{cx + dx}" cy="{cy + dy}" r="9" fill="{skin}" stroke="{_shade(skin, 0.5)}" stroke-width="1"/>'
            f'<circle cx="{cx + dx - 3}" cy="{cy + dy - 3}" r="2.2" fill="#ffffff" fill-opacity=".6"/>'
            for dx, dy in _DRUPES
        ),
    ]  # fmt: skip


def mead(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A stoneware flagon with a loop handle, dipped in a glaze of the mead's color, its cork
    sealed in wax."""
    cx, half, clay = 194, 124, "#d9c6a2"
    side = (
        ((26, 84),),
        ((30, 110), (78, 118)),
        ((half, 128), (half, 172)),
        ((half, 340),),
        ((half, 358), (half - 16, 358)),
    )
    dipped = (((26, 84),), ((30, 110), (78, 118)), ((half, 128), (half, 172)), ((half, 206),))
    edge = f"M{cx - half},202 Q{cx - 84},222 {cx - 56},208 Q{cx - 30},196 {cx},210 Q{cx + 34},224 {cx + 62},206 Q{cx + 100},196 {cx + half},208 L{cx + half},190 L{cx - half},190 Z"
    handle = f"M{cx + 24},72 Q{cx + 128},58 {cx + 120},150"
    wax = _shade(paint, 0.35)
    return [
        ROUND_LIGHT,
        _shadow(cx, 354, 126),
        _path(handle, "none", 24),
        _path(handle, "none", 18, stroke=paint),
        _highlight(f"M{cx + 38},69 Q{cx + 112},62 {cx + 113},112", 4, 0.5),
        _path(outline(cx, (26, 62), side), clay),
        _path(outline(cx, (26, 62), dipped), paint, 0, stroke="none"),
        _path(edge, paint, 0, stroke="none"),
        f'<path d="{outline(cx, (26, 62), side)}" fill="url(#round-light)" stroke="{INK}" stroke-width="3"/>',
        *lit(rect(cx - 32, 58, 64, 14), paint),
        *cork(cx, 58, 19, 14),
        *lit(f"M{cx - 23},52 L{cx - 21},36 Q{cx},28 {cx + 21},36 L{cx + 23},52 L{cx + 19},62 L{cx + 13},54 L{cx + 5},66 L{cx - 3},54 L{cx - 13},60 Z", wax),
        # the thrown rings of the clay
        _line(f"M{cx - half + 2},326 Q{cx},340 {cx + half - 2},326 M{cx - half + 2},334 Q{cx},348 {cx + half - 2},334", 1.2, ' stroke-opacity=".45"', _shade(clay, 0.5)),
        *_wrapped(cx, half - 14, 222, 92, label),
        _highlight(f"M{cx - 104},188 Q{cx - 104},150 {cx - 70},136", 8, 0.6),
    ]  # fmt: skip


def vinegar(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A glass flagon with a finger ring at its neck, under a screw cap."""
    cx, half = 200, 124
    side = (
        ((25, 92),),
        ((28, 118), (80, 128)),
        ((half, 140), (half, 188)),
        ((half, 338),),
        ((half, 358), (half - 20, 358)),
    )
    ring = f"M{cx + 24},76 Q{cx + 78},66 {cx + 78},100 Q{cx + 76},122 {cx + 48},118"
    glassy = _mix(paint, "#dfe9ea", 0.55)
    return [
        ROUND_LIGHT,
        _shadow(cx, 354, 126),
        _path(ring, "none", 17),
        _path(ring, "none", 11, stroke=glassy),
        _highlight(f"M{cx + 36},73 Q{cx + 73},68 {cx + 75},94", 3, 0.8),
        *glass(cx, (25, 66), side, paint, 88, wall=6, foot=12),
        *screw_cap(cx, 70, 30, 40, "#2f3a33"),
        # a ring molded round the shoulder and one round the foot
        _highlight(f"M{cx - half + 10},198 Q{cx},214 {cx + half - 10},198", 2.5, 0.5),
        _highlight(f"M{cx - half + 12},334 Q{cx},348 {cx + half - 12},334", 2.5, 0.55),
        *_wrapped(cx, half, 214, 102, label),
        *([] if label else _grapes(cx, 280, _shade(paint, 0.25))),
        _highlight(f"M{cx - 106},192 Q{cx - 106},158 {cx - 72},144", 7, 0.75),
    ]  # fmt: skip


#: The sauces thick enough to be sold standing on their caps.
THICK = ("Mayonnaise", "Tomato Ketchup", "Brown Sauce", "Steak Sauce")
#: A sauce's cap; another's is a dark shade of the sauce.
CAPS = {"Mayonnaise": "#2f62a8", "Tomato Ketchup": "#f4f4f0", "Dressing": "#3f6b3a"}


def sauce(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A squeezy bottle the color of its sauce, waisted for the hand: on its wide cap where the
    sauce is thick, upright under a flip top where it pours."""
    cx = 200
    cap = CAPS.get(label or "", _shade(paint, 0.55))
    side: tuple[Step, ...]
    if label in THICK:
        side = (
            ((82, 30), (102, 50)),
            ((116, 92), (110, 150)),
            ((102, 206), (110, 262)),
            ((110, 296), (86, 306)),
        )
        body = outline(cx, (60, 30), side)
        closure = [
            *lit(
                f"M{cx - 86},304 L{cx + 86},304 L{cx + 92},346 Q{cx + 92},356 {cx + 82},356 L{cx - 82},356 Q{cx - 92},356 {cx - 92},346 Z",
                cap,
            ),
            _line(f"M{cx - 88},318 L{cx + 88},318 M{cx - 22},334 L{cx + 22},334", 1.6),
        ]
        panel = (cx - 88, 112, 176, 132)
        gloss = f"M{cx - 97},168 Q{cx - 102},92 {cx - 84},58"
    else:
        side = (
            ((82, 88), (104, 112)),
            ((120, 146), (114, 196)),
            ((106, 238), (114, 286)),
            ((118, 336),),
            ((118, 356), (98, 356)),
        )
        body = outline(cx, (42, 86), side)
        closure = [
            *lit(
                f"M{cx - 46},88 L{cx - 42},50 Q{cx - 41},44 {cx - 34},44 L{cx + 34},44 Q{cx + 41},44 {cx + 42},50 L{cx + 46},88 Z",
                cap,
            ),
            *lit(f"M{cx - 30},44 L{cx - 26},30 L{cx + 26},30 L{cx + 30},44 Z", _tint(cap, 0.12)),
            _line(f"M{cx - 44},66 L{cx + 44},66", 1.6),
        ]
        panel = (cx - 90, 160, 180, 134)
        gloss = f"M{cx - 100},172 Q{cx - 106},140 {cx - 88},118"
    x, y, w, h = panel
    seam = _mix(paint, "#000000", 0.35)
    return [
        ROUND_LIGHT,
        _shadow(cx, 354, 108),
        *lit(body, paint),
        *closure,
        *_panel(x, y, w, h, label, 34, rx=8),
        # with no word to print, the label shows a drop of the sauce
        *([] if label else lit(f"M{cx},{y + 26} Q{cx + 34},{y + 66} {cx + 28},{y + 86} Q{cx + 20},{y + 108} {cx},{y + 108} Q{cx - 20},{y + 108} {cx - 28},{y + 86} Q{cx - 34},{y + 66} {cx},{y + 26} Z", paint, width=LW_DETAIL)),
        _line(f"M{x + 10},{y + h + 9} Q{cx},{y + h + 17} {x + w - 10},{y + h + 9}", 1.4, ' stroke-opacity=".5"', seam),
        _highlight(gloss, 8, 0.65),
    ]  # fmt: skip


DRAWINGS = {
    "gin": gin, "rum": rum, "vodka": vodka, "whisky": whisky, "tequila": tequila,
    "mead": mead, "olive_oil": olive_oil, "vinegar": vinegar, "sauce": sauce,
}  # fmt: skip
