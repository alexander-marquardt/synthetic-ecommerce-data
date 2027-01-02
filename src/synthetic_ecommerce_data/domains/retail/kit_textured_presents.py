"""The textured drawings of a gift mug, a greeting card, a notebook, a money box and a pamper
hamper (gen#1194).

:mod:`kit_gifts` registers them and says what each param draws. Each is lit from the upper left by
a gradient over the record's color, with its own material on top: a gloss glaze, speckled
stoneware or steel-rimmed enamel, book cloth or stitched leather, lithographed tin or grained
wood, and woven willow. Each fills at least half of the product area
(``tests/test_textured_gifts_party_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import html
import math

from synthetic_ecommerce_data.domains.retail.kit import (
    FONT,
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import PAPER2, _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

SLOT_CLASS = "slot"
RIBBON = "#c8312e"
STEEL = "#3a4048"
CLAY = "#c9a57c"
GOLD = "#d8b25a"
WOOD = "#d9b27c"
#: The widest line of a printed slogan, in letters, before it wraps (gen#1522).
SLOGAN_WRAP = 9


def _ink_on(color: str) -> str:
    """The printing ink that reads on ``color``: white on a dark one, dark on a light one."""
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return INK if 0.299 * r + 0.587 * g + 0.114 * b > 150 else PAPER2


def _ball(gid: str, lit: float = 0.55, dark: float = 0.38) -> str:
    """The gradient ``gid`` of a round body: light at its upper left, shade round its far edge."""
    return (
        f'<radialGradient id="{gid}" cx=".34" cy=".26" r=".82">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></radialGradient>'
    )


def _lit_ell(cx: float, cy: float, rx: float, ry: float, paint: str, gid: str, width: float = 3.0) -> list[str]:  # fmt: skip
    """An ellipse in ``paint`` under the light of gradient ``gid``."""
    return [
        _ell(cx, cy, rx, ry, paint, width),
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="url(#{gid})"/>',
    ]


# --------------------------------------------------------------------------
# Mug
# --------------------------------------------------------------------------

#: The mug's axis, and its radius at the rim and at the foot.
_AXIS, _RIM_R, _FOOT_R = 170.0, 118.0, 107.0
_MUG = "M52,84 L63,322 Q68,356 170,356 Q272,356 277,322 L288,84 Z"
_HANDLE = "M282,126 C382,108 390,304 274,290 L275,260 C344,268 338,146 281,157 Z"
_STRAP = "M283,122 C376,112 380,290 275,284 L276,268 C358,272 356,130 282,139 Z"
#: A stoneware glaze's specks, as (x, y, radius): the clay showing through.
_SPECKS = ((84, 134, 2.6), (252, 158, 2.2), (98, 248, 2.6), (226, 276, 2.2), (142, 120, 1.9),
           (196, 290, 2.4), (76, 200, 2.0), (264, 216, 2.6), (134, 284, 1.8), (238, 118, 2.0),
           (190, 142, 1.8), (218, 232, 2.1), (110, 172, 1.7), (160, 262, 2.0), (92, 286, 1.8),
           (256, 262, 1.7), (206, 112, 1.6), (120, 218, 2.2))  # fmt: skip


def slogan_lines(slogan: str, wrap: int = SLOGAN_WRAP) -> list[str]:
    """``slogan`` in lines of at most ``wrap`` letters, broken at spaces; a longer word keeps a line."""
    lines: list[str] = []
    for word in slogan.split():
        if lines and len(lines[-1]) + 1 + len(word) <= wrap:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def _slogan(slogan: str, ink: str) -> list[str]:
    """The slogan printed on the glaze in ``ink``, one ``<text>`` per line between two rules, in
    letters sized so the longest line fits the front of the mug."""
    lines = slogan_lines(slogan)
    size = min(42.0, 158 / (0.66 * max(len(line) for line in lines)), 150 / (1.12 * len(lines)))
    lead = size * 1.12
    top = 216 - lead * (len(lines) - 1) / 2
    rule = f"M136,{{0:.1f}} Q{_AXIS:g},{{1:.1f}} 204,{{0:.1f}}"
    above, below = top - size * 0.95, top + lead * (len(lines) - 1) + size * 0.95
    return [
        *[_line(rule.format(y, y + 3), 3, "", ink) for y in (above, below)],
        *[
            f'<text x="{_AXIS:g}" y="{top + i * lead + size * 0.35:.1f}" text-anchor="middle" '
            f'font-family="{FONT}" font-size="{size:.1f}" font-weight="700" fill="{ink}">'
            f"{html.escape(line, quote=False)}</text>"
            for i, line in enumerate(lines)
        ],
    ]


def _dots(ink: str) -> list[str]:
    """Rows of printed spots that wrap round the mug: narrower and closer toward its sides."""
    out = []
    for row, y in enumerate((142, 182, 222, 262, 302)):
        radius = _RIM_R + (_FOOT_R - _RIM_R) * (y - 84) / 240
        for step in range(-3, 4):
            turn = math.radians(24 * step + (12 if row % 2 else 0))
            if abs(turn) < 1.25:
                x, sag = _AXIS + radius * math.sin(turn), 14 * math.cos(turn)
                out.append(_ell(x, y + sag - 8, 12 * math.cos(turn), 12, ink, 0))
    return out


def gift_mug(
    paint: str,
    fill: Fill,
    label: str | None,
    design: str = "plain",
    material: str = "ceramic",
    slogan: str = "",
) -> list[str]:
    """A mug with its handle to the right, seen from a little above: glossy ``ceramic``, speckled
    ``stoneware`` on a bare clay foot, or ``enamel`` on steel with a dark rolled rim. The design
    (a ``slogan`` in words, an ``initial``, a ``pattern`` of spots) is printed on the glaze."""
    enamel, stone = material == "enamel", material == "stoneware"
    ink = _ink_on(fill.base)
    inside = PAPER2 if enamel else _tint(fill.base, 0.5)
    out = [
        _round("mug-round", 0.3 if stone else 0.4, 0.42),
        _light("mug-light", 0.3, 0.34),
        _shadow(196, 354, 146),
        *_shaded(_STRAP if enamel else _HANDLE, paint, "mug-light"),
        _highlight("M292,131 C328,132 346,164 346,202", 3, 0.5)
        if enamel
        else _highlight("M293,136 C330,138 349,166 350,202", 6, 0.5),
        _dim("M272,118 L287,118 L279,296 L266,296 Z", 0.16),
        *_shaded(_MUG, paint, "mug-round"),
    ]
    if stone:
        rings = " ".join(f"M{54 + (y - 84) / 22:.1f},{y} Q170,{y + 26} {286 - (y - 84) / 22:.1f},{y}" for y in range(112, 300, 17))  # fmt: skip
        out += [
            _line(rings, 2.2, ' stroke-opacity=".1"', "#000000"),
            # the glaze stops short of the foot, in a dipped edge over bare clay
            _path("M62,308 Q96,330 132,328 Q170,336 214,328 Q250,328 278,308 L277,322 Q272,356 170,356 Q68,356 63,322 Z", CLAY, LW_DETAIL),
            '<path d="M62,308 Q96,330 132,328 Q170,336 214,328 Q250,328 278,308 L277,322 Q272,356 170,356 Q68,356 63,322 Z" fill="url(#mug-round)"/>',
            *[_ell(x, y, r, r, _shade(fill.base, 0.5), 0) for x, y, r in _SPECKS],
        ]  # fmt: skip
    elif enamel:
        out += [
            _line("M64,328 Q72,353 170,353 Q268,353 276,328", 6, "", STEEL),
            *[_ell(x, y, r * 0.8, r * 0.6, _tint(fill.base, 0.6), 0) for x, y, r in _SPECKS],
        ]
    else:
        out += [
            _dim("M64,326 Q70,356 170,356 Q270,356 276,326 Q262,345 170,345 Q78,345 64,326 Z", 0.2),
        ]  # fmt: skip
    if design == "slogan" and slogan:
        out += _slogan(slogan, ink)
    elif design == "slogan":
        out += [_rect(170 - w / 2, y, w, 16, ink, 8, 0) for w, y in ((150, 170), (106, 204), (134, 238))]  # fmt: skip
    elif design == "initial":
        out += [
            _line("M170,138 A74,74 0 1 1 169.9,138 Z", 5, "", ink),
            _line("M170,147 A65,65 0 1 1 169.9,147 Z", 1.6, "", ink),
            f'<text x="170" y="244" text-anchor="middle" font-family="{FONT}" font-size="92" font-weight="700" fill="{ink}">A</text>',
        ]
    elif design == "pattern":
        out += _dots(ink)
    # the open mouth: the rim's lip, the glazed inside and the shade down its near wall
    out += [
        _ell(170, 84, 118, 23, STEEL if enamel else CLAY if stone else _tint(fill.base, 0.25)),
        _ell(170, 86, 107, 17, inside, LW_DETAIL),
        _dim("M63,86 A107,17 0 0 1 277,86 A107,8 0 0 0 63,86 Z", 0.3),
        _lit("M120,99 Q170,106 236,97 Q200,92 120,99 Z", 0.6),
        _highlight("M58,92 Q90,106 150,107", 2.4, 0.7),
    ]
    if stone:  # a satin glaze: a broad, soft light
        out.append(_highlight("M74,124 L82,292", 16, 0.18))
    else:  # a gloss one: the window it stands by
        out += [
            _lit("M62,122 L79,126 L84,226 L68,222 Z", 0.5),
            _lit("M69,232 L84,236 L87,286 L72,280 Z", 0.4),
            _highlight("M266,130 L258,304", 3, 0.3),
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Greeting card
# --------------------------------------------------------------------------

#: The words printed under each occasion's motif.
GREETINGS = {
    "birthday": "Happy Birthday",
    "anniversary": "Happy Anniversary",
    "thank_you": "Thank You",
    "wedding": "On Your Wedding",
    "new_baby": "Welcome, Baby",
    "christmas": "Merry Christmas",
}


def _heart(cx: float, cy: float, s: float) -> str:
    return (
        f"M{cx:g},{cy + s:g} C{cx - 1.5 * s:g},{cy:g} {cx - s:g},{cy - 1.1 * s:g} {cx:g},{cy - 0.4 * s:g} "
        f"C{cx + s:g},{cy - 1.1 * s:g} {cx + 1.5 * s:g},{cy:g} {cx:g},{cy + s:g} Z"
    )


def _flower(cx: float, cy: float, r: float, petal: str) -> list[str]:
    turns = [math.radians(a) for a in range(0, 360, 60)]
    return [
        *[e for t in turns for e in _lit_ell(round(cx + r * math.cos(t), 1), round(cy + r * math.sin(t), 1), r * 0.62, r * 0.62, petal, "card-ball", LW_DETAIL)],
        *_lit_ell(cx, cy, r * 0.5, r * 0.5, "#f2c230", "card-ball", LW_DETAIL),
    ]  # fmt: skip


def _star(cx: float, cy: float, r: float) -> str:
    pts = []
    for i in range(10):
        rad, turn = r if i % 2 == 0 else r * 0.45, math.radians(-90 + i * 36)
        pts.append(f"{cx + rad * math.cos(turn):.1f},{cy + rad * math.sin(turn):.1f}")
    return "M" + " L".join(pts) + " Z"


def _motif(occasion: str) -> list[str]:
    """The occasion's motif, embossed on the card's front round (152, 170)."""
    gid = "card-ball"
    if occasion == "anniversary":
        return [
            *_shaded(_heart(176, 184, 46), "#e8607a", gid, 2),
            *_shaded(_heart(128, 160, 52), PAPER2, gid, 2),
            _highlight("M98,150 Q100,134 114,132", 4, 0.8),
        ]
    if occasion == "thank_you":
        return [
            _line("M152,262 Q150,214 118,176 M152,262 Q158,214 190,186 M152,262 Q152,190 154,124", 4, "", "#4d7a3a"),
            *_shaded("M150,238 Q116,238 104,212 Q140,208 150,238 Z", "#6a9a4a", gid, LW_DETAIL),
            *_shaded("M156,240 Q190,242 204,216 Q168,210 156,240 Z", "#6a9a4a", gid, LW_DETAIL),
            *_flower(108, 164, 21, "#f2a1b8"),
            *_flower(198, 172, 21, "#f6d7a0"),
            *_flower(154, 116, 25, PAPER2),
        ]  # fmt: skip
    if occasion == "wedding":
        rings = [
            p
            for cx, cy in ((126, 186), (178, 186))
            for p in (_ell(cx, cy, 42, 42, "none", 13), _ell(cx, cy, 42, 42, "none", 9.5).replace(INK, GOLD))
        ]  # fmt: skip
        return [
            *rings,
            _highlight("M92,170 Q100,148 122,143 M146,168 Q156,146 176,143", 3, 0.8),
            *_shaded("M126,144 L108,124 L116,112 L136,112 L144,124 Z", "#dff0f7", gid, LW_DETAIL),
            _line("M108,124 L144,124 M118,124 L126,144 L134,124 M116,112 L118,124 M136,112 L134,124", 1.2),
            *_shaded(_heart(178, 110, 15), PAPER2, gid, LW_DETAIL),
        ]  # fmt: skip
    if occasion == "new_baby":
        return [
            *_shaded("M164,104 A66,66 0 1 0 208,214 A54,54 0 0 1 164,104 Z", PAPER2, gid, 2),
            *[p for x, y, r in ((190, 140, 26), (214, 188, 13), (96, 108, 13)) for p in _shaded(_star(x, y, r), "#f2c230", gid, LW_DETAIL)],
            _line("M128,176 Q136,184 144,176", 2.4),
        ]  # fmt: skip
    if occasion == "christmas":
        tiers = ((236, 74, 58), (196, 60, 52), (156, 44, 50))
        return [
            *_shaded("M140,232 L164,232 L164,256 L140,256 Z", "#8a5a2b", gid, LW_DETAIL),
            *[p for foot, half, rise in tiers for p in _shaded(f"M152,{foot - rise} L{152 + half},{foot} Q{152 + half * 0.5:g},{foot - 12} 152,{foot + 4} Q{152 - half * 0.5:g},{foot - 12} {152 - half},{foot} Z", "#3f7d4a", gid, 2)],
            _line("M120,182 Q152,198 182,176 M106,222 Q152,242 198,214", 3, "", GOLD),
            *[p for x, y, c in ((132, 176, "#c8312e"), (170, 190, GOLD), (118, 214, GOLD), (152, 222, "#c8312e"), (190, 226, "#2f6db5")) for p in _lit_ell(x, y, 7, 7, c, gid, 1.2)],
            *_shaded(_star(152, 104, 17), "#f2c230", gid, LW_DETAIL),
        ]  # fmt: skip
    balloons = ((112, 146, "#f2c230"), (194, 150, "#7fb4d8"), (152, 122, PAPER2))
    return [
        _line("M112,186 Q120,226 152,262 M194,190 Q184,226 152,262 M152,166 L152,262", 2, "", PAPER2),
        *[p for x, y, c in balloons for p in (*_lit_ell(x, y, 31, 38, c, gid, 2), _path(f"M{x - 5},{y + 44} L{x},{y + 37} L{x + 5},{y + 44} Z", c, 1.4), _highlight(f"M{x - 18},{y - 4} Q{x - 16},{y - 20} {x - 4},{y - 26}", 4, 0.75))],
        *_shaded("M152,250 Q124,234 126,256 Q128,270 152,256 Q176,270 178,256 Q180,234 152,250 Z", GOLD, gid, LW_DETAIL),
    ]  # fmt: skip


def greeting_card(
    paint: str, fill: Fill, label: str | None, occasion: str = "birthday"
) -> list[str]:
    """A card standing open before its envelope: the occasion's motif embossed on the front over
    its printed greeting, inside a foil border, with the white inside leaf behind."""
    front = "M48,40 L258,30 L258,360 L48,346 Z"
    envelope = "M170,62 L364,82 L342,334 L170,318 Z"
    kraft = "#d8bd92"
    ink = _ink_on(fill.base)
    return _label(
        [
            _light("card-paper", 0.26, 0.2),
            _ball("card-ball", 0.4, 0.3),
            _shadow(196, 356, 150),
            *_shaded(envelope, kraft, "card-paper", 2.4),
            _path("M364,82 L258,206 L170,62", _shade(kraft, 0.08), 2),
            _line("M342,334 L268,196", 1.6, ' stroke-opacity=".6"'),
            _highlight("M352,92 L268,192", 2, 0.5),
            # the inside of the back leaf, in the front's shade
            *_shaded("M48,40 L290,52 L290,340 L48,346 Z", PAPER2, "card-paper", 2.4),
            _dim("M258,50 L276,51 L276,341 L258,341 Z", 0.1),
            *_shaded(front, paint, "card-paper"),
            _line("M64,56 L242,48 L242,340 L64,329 Z", 3, "", GOLD),
            _line("M70,63 L236,56 L236,332 L70,322 Z", 1, "", GOLD),
            _dim("M48,40 L56,40 L56,346 L48,346 Z", 0.22),
            *_motif(occasion),
            _word(GREETINGS.get(occasion, GREETINGS["birthday"]), 153, 294, 138, 28, ink),
            _highlight("M254,38 L254,350", 2.4, 0.6),
        ],
        label,
    )


# --------------------------------------------------------------------------
# Notebook
# --------------------------------------------------------------------------

_COVER = "M56,34 L246,34 Q262,34 262,50 L262,326 Q262,342 246,342 L56,342 Q46,342 46,332 L46,44 Q46,34 56,34 Z"
_PAGE = "M176,52 L352,64 Q366,65 365,78 L352,326 Q351,338 338,337 L176,330 Z"


def _ruled(ruling: str) -> list[str]:
    """The ruling of the page shown behind the cover: lines, dots, or none."""
    blue = "#6d86a8"
    if ruling == "lined":
        rows = " ".join(f"M262,{y} L{364 - (y - 70) * 0.052:.1f},{y + 7}" for y in range(100, 326, 18))  # fmt: skip
        return [
            _line(rows, 1.6, ' stroke-opacity=".75"', blue),
            _line("M284,60 L278,334", 1.6, ' stroke-opacity=".7"', "#d06a6a"),
        ]
    if ruling == "dotted":
        return [
            f'<circle cx="{x - (y - 70) * 0.05:.1f}" cy="{y + (x - 262) * 0.07:.1f}" r="2" fill="{blue}"/>'
            for y in range(86, 326, 16)
            for x in range(280, 362, 16)
        ]
    return []


def notebook(
    paint: str, fill: Fill, label: str | None, ruling: str = "lined", cover: str = "hardback"
) -> list[str]:
    """A closed notebook before one of its pages, which shows the ruling: a cloth ``hardback`` with
    an elastic closure and a ribbon, a thread-sewn ``softback``, or a stitched ``leather`` journal
    with a tab and a press stud."""
    seam, dark = _tint(fill.base, 0.55), _shade(fill.base, 0.4)
    out = [
        _light("book-light", 0.32, 0.28),
        _ball("book-stud", 0.7, 0.4),
        _shadow(202, 356, 156),
        *_shaded(_PAGE, PAPER2, "book-light", 2.4),
        *_ruled(ruling),
        _dim("M262,58 L282,60 L278,334 L262,333 Z", 0.16),
    ]
    if cover == "softback":
        out += [
            *_shaded(_COVER, paint, "book-light"),
            _dim("M46,40 L62,34 L62,342 L46,336 Z", 0.16),
            _line("M54,58 L54,322", 3, ' stroke-dasharray="14 9" class="thread"', seam),
            _dim("M230,342 Q252,318 262,290 L262,326 Q262,342 246,342 Z", 0.14),
            _lit("M222,342 Q246,314 262,276 L262,288 Q250,320 230,342 Z", 0.35),
        ]
    else:
        # the sheets' edge under a board that stands proud of them
        out += [
            _path("M60,334 L250,334 L256,350 L64,350 Z", PAPER2, LW_DETAIL),
            _line("M62,345 L254,345 M63,348 L255,348", 0.8, ' stroke-opacity=".5"'),
            *_shaded(_COVER, paint, "book-light"),
        ]
    if cover == "hardback":
        weave = " ".join(f"M50,{y} L258,{y}" for y in range(42, 340, 6))
        weft = " ".join(f"M{x},38 L{x},338" for x in range(80, 258, 6))
        out += [
            _line(f"{weave} {weft}", 0.8, ' stroke-opacity=".16"', "#000000"),
            _dim("M46,40 L72,34 L72,342 L46,336 Z", 0.12),
            _line("M72,35 L72,341", 2, ' stroke-opacity=".5"'),
            _highlight("M77,38 L77,338", 2, 0.35),
            _path("M226,34 L238,34 L238,342 L226,342 Z", dark, LW_DETAIL),
            _highlight("M230,38 L230,338", 1.6, 0.35),
            _path("M96,342 L108,342 L108,366 L102,359 L96,366 Z", RIBBON, LW_DETAIL),
        ]
    elif cover == "leather":
        grain = " ".join(
            f"M{x + 7 * (y // 11 % 2)},{y} q4,-3 8,0" for y in range(48, 334, 11) for x in range(58, 246, 15)
        )  # fmt: skip
        out += [
            _line(grain, 1, ' stroke-opacity=".28"', "#000000"),
            _dim("M46,40 L70,34 L70,342 L46,336 Z", 0.18),
            _line("M78,46 L250,46 L250,330 L78,330 Z", 2.4, ' stroke-dasharray="8 5" class="stitch"', seam),
            *_shaded("M262,172 L212,172 Q194,172 194,195 Q194,218 212,218 L262,218 Z", _shade(fill.base, 0.22), "book-light", 2.4),
            _line("M260,179 L214,179 Q202,179 202,195 Q202,211 214,211 L260,211", 1.6, ' stroke-dasharray="6 4"', seam),
            *_lit_ell(217, 195, 8, 8, GOLD, "book-stud", LW_DETAIL),
        ]  # fmt: skip
    out += [
        _lit("M88,38 L142,38 L82,196 L82,60 Z", 0.12),
        _highlight("M84,42 L218,42", 2.4, 0.45),
    ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Money box
# --------------------------------------------------------------------------


def _slot(x: float, y: float, w: float) -> str:
    return (
        f'<rect class="{SLOT_CLASS}" x="{x:g}" y="{y:g}" width="{w:g}" height="10" rx="4" '
        f'fill="{INK}" stroke="{GOLD}" stroke-width="2"/>'
    )


def _grain(x0: float, x1: float, rows: range) -> str:
    """Wood grain across ``x0`` to ``x1``: long wandering lines with a knot's swirl in one."""
    third = (x1 - x0) / 3
    return " ".join(
        f"M{x0:g},{y} C{x0 + third:g},{y - 7} {x1 - third:g},{y + 8} {x1:g},{y - 1}" for y in rows
    )


def _finish(material: str, box: tuple[float, float, float, float], seam: str) -> list[str]:
    """The material over a money box's body, inside ``box`` (left, top, right, bottom): wood's
    grain, tin's rolled seams and rivets, or a glaze's window of light."""
    x0, y0, x1, y1 = box
    if material == "wood":
        return [
            _line(_grain(x0, x1, range(int(y0) + 8, int(y1), 15)), 1.8, ' stroke-opacity=".5"', seam),
            _line(f"M{x1 - 50:g},{y1 - 34:g} q12,-9 24,0 q-12,9 -24,0 Z", 1.8, ' stroke-opacity=".6"', seam),
        ]  # fmt: skip
    if material == "tin":
        mid = (x0 + x1) / 2
        return [
            _line(f"M{x0:g},{y0:g} Q{mid:g},{y0 + 7:g} {x1:g},{y0:g} M{x0:g},{y1:g} Q{mid:g},{y1 + 7:g} {x1:g},{y1:g}", 4, ' stroke-opacity=".55"', seam),
            _highlight(f"M{x0:g},{y0 + 4:g} Q{mid:g},{y0 + 11:g} {x1:g},{y0 + 4:g} M{x0:g},{y1 + 4:g} Q{mid:g},{y1 + 11:g} {x1:g},{y1 + 4:g}", 2, 0.6),
            *[_ell(x0 + (x1 - x0) * (i + 0.5) / 5, y, 3.4, 3.4, "#d9dde3", 1) for i in range(5) for y in (y0 + 15, y1 - 8)],
            _lit(f"M{x0 + 30:g},{y0 + 6:g} L{x0 + 58:g},{y0 + 6:g} L{x0 + 34:g},{y1 - 3:g} L{x0 + 6:g},{y1 - 3:g} Z", 0.26),
        ]  # fmt: skip
    w = x1 - x0
    return [
        _highlight(f"M{x0 + w * 0.06:g},{y0 + 52:g} Q{x0 + w * 0.1:g},{y0 + 18:g} {x0 + w * 0.28:g},{y0 + 4:g}", 11, 0.6),
        _highlight(f"M{x0 + w * 0.05:g},{y0 + 78:g} L{x0 + w * 0.05:g},{y0 + 84:g}", 9, 0.5),
    ]  # fmt: skip


def _pig(paint: str, fill: Fill, material: str) -> list[str]:
    pink, dark = _tint(fill.base, 0.35), _shade(fill.base, 0.3)
    legs = [
        p
        for x, far in ((112, True), (232, True), (86, False), (206, False))
        for p in _shaded(f"M{x},278 L{x + 50},278 L{x + 46},346 Q{x + 25},356 {x + 4},346 Z", dark if far else paint, "box-round", 2.6)
    ]  # fmt: skip
    return [
        _line("M50,190 C18,184 20,146 40,150 C56,154 44,176 30,166", 8),
        _line("M50,190 C18,184 20,146 40,150 C56,154 44,176 30,166", 4.4, "", paint),
        *legs,
        *_shaded("M232,104 Q238,52 280,46 Q290,82 282,122 Z", dark, "box-light", 2.6),
        *_lit_ell(188, 194, 146, 120, paint, "box-ball"),
        *_finish(material, (92, 128, 262, 262) if material != "ceramic" else (58, 96, 300, 262), dark),
        *_shaded("M206,96 Q196,46 230,36 Q262,58 262,108 Q236,86 206,96 Z", paint, "box-light", 2.6),
        _dim("M216,88 Q210,60 230,48 Q246,64 250,94 Q234,82 216,88 Z", 0.18),
        *_lit_ell(330, 204, 34, 38, pink, "box-ball", 2.6),
        _ell(322, 204, 5, 9, INK, 0),
        _ell(341, 204, 5, 9, INK, 0),
        _ell(270, 158, 8, 9, INK, 0),
        _ell(267, 155, 2.6, 3, "#ffffff", 0),
        _line("M282,254 Q302,264 316,250", 3),
        _slot(142, 86, 66),
    ]  # fmt: skip


def _rocket(paint: str, fill: Fill, material: str) -> list[str]:
    trim = WOOD if material == "wood" else _shade(fill.base, 0.3)
    fin = "M110,196 Q46,232 38,350 L70,350 Q92,318 132,312 Z"
    mirrored = "M290,196 Q354,232 362,350 L330,350 Q308,318 268,312 Z"
    hull = "M200,30 C270,62 306,140 300,220 Q296,280 268,322 L132,322 Q104,280 100,220 C94,140 130,62 200,30 Z"
    return [
        *_shaded(fin, trim, "box-light"),
        *_shaded(mirrored, trim, "box-light"),
        *_shaded("M146,322 L254,322 L266,354 L134,354 Z", trim, "box-round"),
        _line("M172,324 L166,352 M200,324 L200,352 M228,324 L234,352", LW_DETAIL),
        *_shaded(hull, paint, "box-round"),
        *_finish(material, (124, 204, 276, 306), _shade(fill.base, 0.4)),
        # the nose cone, the porthole and its rim
        *_shaded("M200,30 C238,48 266,78 282,114 Q200,136 118,114 C134,78 162,48 200,30 Z", trim, "box-round", 2.6),
        _highlight("M150,96 Q164,66 190,48", 6, 0.55),
        *_lit_ell(200, 170, 40, 40, "#d9dde3", "box-ball", 2.6),
        *_lit_ell(200, 170, 28, 28, "#9ecbe4", "box-ball", 2),
        _highlight("M184,162 Q188,150 200,148", 5, 0.85),
        _slot(166, 234, 68),
        *_shaded("M192,256 L208,256 L212,350 L188,350 Z", trim, "box-light", 2.4),
    ]  # fmt: skip


def _house(paint: str, fill: Fill, material: str) -> list[str]:
    trim = WOOD if material == "wood" else _shade(fill.base, 0.35)
    wall, gable = (
        "M64,176 L252,176 L252,352 L64,352 Z",
        "M252,176 L300,92 L342,168 L342,336 L252,352 Z",
    )
    tiles = " ".join(
        f"M{52 + 7 * i},{184 - 24 * i} L{270 + 7 * i},{184 - 24 * i}" for i in range(1, 5)
    )
    window = [
        p
        for x in (84, 194)
        for p in (*_shaded(f"M{x},222 L{x + 40},222 L{x + 40},266 L{x},266 Z", "#bfe0ef", "box-light", 2.6), _line(f"M{x + 20},222 L{x + 20},266 M{x},244 L{x + 40},244", 2.4, "", PAPER2), _path(f"M{x - 5},266 L{x + 45},266 L{x + 45},274 L{x - 5},274 Z", PAPER2, LW_DETAIL))
    ]  # fmt: skip
    return [
        *_shaded(gable, paint, "box-light"),
        _dim(gable, 0.2),
        *_shaded(wall, paint, "box-light"),
        *_finish(material, (68, 194, 248, 342), _shade(fill.base, 0.4)),
        # the chimney, then the roof whose ridge runs back from the gable
        *_shaded("M98,52 L134,52 L134,110 L98,110 Z", paint, "box-round", 2.6),
        _path("M92,42 L140,42 L140,56 L92,56 Z", trim, 2.4),
        _path("M300,68 L364,168 L346,178 L298,98 Z", _shade(trim, 0.25), 2.6),
        *_shaded("M44,188 L88,68 L302,68 L264,188 Z", trim, "box-light"),
        _line(tiles, 2, ' stroke-opacity=".45"'),
        _highlight("M92,74 L294,74", 3, 0.5),
        _slot(148, 116, 66),
        *window,
        *_shaded("M138,276 Q159,250 180,276 L180,352 L138,352 Z", _tint(fill.base, 0.5) if material != "wood" else WOOD, "box-light", 2.6),
        _ell(172, 314, 4, 4, GOLD, 1.2),
        *_lit_ell(299, 214, 20, 22, "#bfe0ef", "box-ball", 2.4),
        _line("M299,192 L299,236 M279,214 L319,214", 2, "", PAPER2),
    ]  # fmt: skip


_FORMS = {"pig": _pig, "rocket": _rocket, "house": _house}


def money_box(
    paint: str, fill: Fill, label: str | None, form: str = "pig", material: str = "ceramic"
) -> list[str]:
    """A money box with a brass-edged coin slot: a round ``pig``, a ``rocket`` on its fins or a
    ``house`` with a tiled roof, in glazed ``ceramic``, riveted ``tin`` or grained ``wood``."""
    out = [
        _light("box-light", 0.34, 0.3),
        _round("box-round", 0.36, 0.38),
        _ball("box-ball"),
        _shadow(200, 353, 142),
        *_FORMS.get(form, _pig)(paint, fill, material),
    ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Pamper hamper
# --------------------------------------------------------------------------


def _bath_body() -> list[str]:
    """Two bottles of bath and body wash, a jar of cream and a wrapped soap."""
    return [
        *_shaded("M92,92 Q92,80 104,80 L146,80 Q158,80 158,92 L158,240 L92,240 Z", "#9ec7d8", "ware-round"),
        *_shaded("M110,50 L140,50 L140,80 L110,80 Z", PAPER2, "ware-round", 2.4),
        _path("M100,112 L150,112 L150,166 L100,166 Z", PAPER2, LW_DETAIL),
        _line("M108,126 L142,126 M112,138 L138,138", 3, "", "#4f8a9e"),
        *_shaded("M168,82 Q168,68 182,68 L214,68 Q228,68 228,82 L228,240 L168,240 Z", "#f2b8c6", "ware-round"),
        *_shaded("M192,42 L204,42 L204,68 L192,68 Z", "#d9dde3", "ware-round", 2),
        *_shaded("M168,34 L212,34 Q218,34 218,44 L168,44 Z", "#d9dde3", "ware-light", 2),
        _path("M176,104 L220,104 L220,156 L176,156 Z", PAPER2, LW_DETAIL),
        _line("M184,120 L212,120 M188,132 L208,132", 3, "", "#b0607a"),
        *_shaded("M240,140 L318,140 L318,240 L240,240 Z", "#fbfaf6", "ware-round"),
        *_shaded("M234,112 L324,112 L324,142 L234,142 Z", GOLD, "ware-round", 2.6),
        _line("M252,162 L306,162", 3, "", "#8a8f98"),
    ]  # fmt: skip


def _candle_diffuser() -> list[str]:
    """A lit candle in its glass and a reed diffuser."""
    return [
        *_shaded("M78,102 L184,102 L180,240 L82,240 Z", "#f2e6c9", "ware-round"),
        _ell(131, 102, 53, 12, "#fff6df", 2.4),
        _line("M131,102 L131,88", 3),
        *_shaded("M131,92 Q114,76 131,48 Q148,76 131,92 Z", "#f6b73c", "ware-light", LW_DETAIL),
        _lit("M131,88 Q123,78 131,66 Q139,78 131,88 Z", 0.7),
        _path("M98,136 L164,136 L164,176 L98,176 Z", PAPER2, LW_DETAIL),
        _line("M108,150 L154,150 M114,162 L148,162", 3, "", "#a08a58"),
        *[_line(f"M263,124 L{x},{y}", 4.4) + _line(f"M263,124 L{x},{y}", 2.2, "", WOOD) for x, y in ((216, 38), (244, 30), (272, 30), (306, 40))],
        *_shaded("M248,122 L278,122 L278,144 Q322,152 322,190 L322,240 L204,240 L204,190 Q204,152 248,144 Z", "#9ec7d8", "ware-round"),
        *_shaded("M244,112 L282,112 L282,128 L244,128 Z", GOLD, "ware-round", 2),
        _line("M208,184 L318,184", 2, ' stroke-opacity=".5"'),
    ]  # fmt: skip


def _sock_slipper() -> list[str]:
    """Two rolled pairs of socks and a fleece-lined slipper."""
    rolls = [
        p
        for x, y, r, c in ((108, 158, 46, "#f2c230"), (178, 140, 44, "#9ec7d8"))
        for p in (
            *_lit_ell(x, y, r, r, c, "ware-ball"),
            _line(f"M{x + r * 0.62:g},{y} a{r * 0.62:g},{r * 0.62:g} 0 1 0 {-r * 0.6:g},{r * 0.6:g} M{x + r * 0.3:g},{y} a{r * 0.3:g},{r * 0.3:g} 0 1 0 {-r * 0.3:g},{r * 0.3:g}", 2.2),
            _line(f"M{x - r * 0.86:g},{y - 12} L{x - r * 0.6:g},{y - 8} M{x - r * 0.7:g},{y - 26} L{x - r * 0.46:g},{y - 18} M{x - r * 0.42:g},{y - 36} L{x - r * 0.28:g},{y - 24}", 2, ' stroke-opacity=".6"'),
        )
    ]  # fmt: skip
    return [
        *rolls,
        *_shaded("M222,240 L222,104 Q224,58 270,56 Q318,58 320,104 L320,240 Z", "#c99a6a", "ware-round"),
        *_shaded("M224,150 Q222,110 246,104 Q272,96 298,104 Q322,112 318,150 Q306,136 294,146 Q282,136 270,146 Q258,136 246,146 Q236,138 224,150 Z", "#fff6e6", "ware-light", 2.4),
        _line("M238,82 Q270,62 302,82", 1.6, ' stroke-dasharray="5 4"'),
        _highlight("M236,98 Q238,74 258,68", 5, 0.5),
    ]  # fmt: skip


_CONTENTS = {
    "bath_body": _bath_body,
    "candle_diffuser": _candle_diffuser,
    "sock_slipper": _sock_slipper,
}


def gift_hamper(
    paint: str, fill: Fill, label: str | None, contents: str = "bath_body"
) -> list[str]:
    """A lidless wicker basket on a bed of shredded paper, tied with a satin bow; ``bath_body``
    shows bottles and a jar, ``candle_diffuser`` a lit candle and a reed diffuser, ``sock_slipper``
    rolled socks and a slipper."""
    dark = _shade(fill.base, 0.35)
    basket = "M40,218 L360,218 L336,344 Q334,354 322,354 L78,354 Q66,354 64,344 Z"
    # willow rods over and under the stakes: each row bulges between the stakes the next one hides
    rods, gaps = [], []
    for row in range(8):
        y, inset = 236 + row * 15, 3.2 * row
        step, x = (300 - 2 * inset) / 10, 50 + inset - (15 if row % 2 else 0)
        for i in range(11 if row % 2 else 10):
            x0 = max(x + i * step, 46 + inset)
            x1 = min(x + (i + 1) * step, 354 - inset)
            rods.append(f"M{x0 + 3:.1f},{y - 3} Q{(x0 + x1) / 2:.1f},{y - 8} {x1 - 3:.1f},{y - 3}")
            gaps.append(
                f"M{x0:.1f},{y - 8} Q{x0 - 4:.1f},{y} {x0:.1f},{y + 6} M{x0 + 2:.1f},{y + 5} Q{(x0 + x1) / 2:.1f},{y + 8} {x1 - 2:.1f},{y + 5}"
            )
    # crinkle-cut paper: short strips lying every way, in two creams
    shreds = [
        " ".join(
            f"M{x},{214 - 5 * (x % 3)} l{lean * (12 + x % 9)},{-14 - x % 11} l{lean * 9},{x % 7}"
            for x in range(first, 344, 11)
        )
        for first, lean in ((52, 1), (62, -1))
    ]
    rim = "M30,206 Q30,196 42,196 L358,196 Q370,196 370,206 L370,220 Q370,230 358,230 L42,230 Q30,230 30,220 Z"
    twist = " ".join(f"M{x},229 Q{x + 2},208 {x + 16},197" for x in range(40, 356, 14))
    bow = "M200,238 C168,196 108,206 118,240 C124,272 172,262 200,238 C228,262 276,272 282,240 C292,206 232,196 200,238 Z"
    out = [
        _light("ware-light", 0.32, 0.3),
        _round("ware-round", 0.42, 0.3),
        _ball("ware-ball", 0.4, 0.32),
        _shadow(200, 354, 142),
        *_CONTENTS.get(contents, _bath_body)(),
        *[p for strips, cream in zip(shreds, ("#dcc48e", "#f4e6c2"), strict=True) for p in (_line(strips, 6.4), _line(strips, 4, "", cream))],
        *_shaded(basket, paint, "ware-light"),
        _line(" ".join(gaps), 2.6, ' stroke-opacity=".7"', dark),
        _highlight(" ".join(rods), 3, 0.4),
        *_shaded(rim, paint, "ware-light", 2.8),
        _line(twist, 2.4, ' stroke-opacity=".7"', dark),
        # the satin ribbon round the basket, its tails and its bow
        *_shaded("M188,230 L212,230 L211,354 L189,354 Z", RIBBON, "ware-light", 2),
        *_shaded("M196,240 L150,312 L166,310 L176,324 L208,246 Z M204,240 L250,312 L234,310 L224,324 L192,246 Z", RIBBON, "ware-light", 2.2),
        *_shaded(bow, RIBBON, "ware-light", 2.6),
        _dim("M200,238 C176,214 142,216 136,236 C152,226 176,230 200,238 C224,230 248,226 264,236 C258,216 224,214 200,238 Z", 0.28),
        _highlight("M128,228 Q134,212 156,212 M246,212 Q266,212 272,226", 4, 0.55),
        *_shaded("M186,226 Q200,220 214,226 L214,252 Q200,258 186,252 Z", RIBBON, "ware-round", 2.4),
    ]  # fmt: skip
    return _label(out, label)
