"""Jams, honeys, chutneys, spreads, pickles, sauces and cooking pastes in their jars (gen#1196).

All of them are the ``jar`` shape of :mod:`kit_packs`; :mod:`food_jar_looks` gives each product the
look named here. The record's color is the food's, seen through the glass over and under the label.

==================  ===============================================================
type                its jar
==================  ===============================================================
Jam                 a fluted preserve jar under a gingham lid; a gift jar wears a
                    gingham cloth tied with twine, and a tag
Honey               a six-sided jar under a gold lid, a paper seal over it
Chutney             a squat, round-bellied jar with a tag tied to its neck; a gift
                    jar stands before its box and recipe card
Spread              a straight, wide jar under a ribbed screw lid; a chocolate
                    spread's is waisted, under a smooth white one
Butter & Spreads    chilled tubs, seen from above: houmous under a clear lid, and a
                    spread's printed oblong tub
Pickle              a tall jar of whole pieces in their vinegar, oil, brine or syrup
Sauce               a shouldered jar of pasta sauce, a small jar of pesto under its
                    oil, and a drum of gravy granules under a flip lid
World Food          a jar narrowing to its foot, with a patterned band round its
                    lid and its label
==================  ===============================================================

A label word is printed as before. A product with none shows its food on the label.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math

from synthetic_ecommerce_data.domains.retail import kit_jar_foods as foods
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
from synthetic_ecommerce_data.domains.retail.kit_jar_foods import Food, put
from synthetic_ecommerce_data.domains.retail.kit_jar_parts import (
    LIGHT,
    TILT,
    Jar,
    band,
    glass,
    glaze,
    label_round,
    lid,
    spots,
)

GOLD = "#d3a83f"
TWINE = "#b08a52"
KRAFT = "#d9bd8f"
PAPER = "#fbf7ec"
#: What is cut or stirred into a chutney: each piece, its spacing and its scale.
Bits = tuple[tuple[Food, float, float], ...]


def _pieces(
    jar: Jar, food: Food, color: str, top: float, foot: float, step: float, scale: float,
    seed: int = 1, reach: float = 20.0, upright: bool = False,
) -> list[str]:
    """``food`` all through the jar between two rows, none of it past the glass."""
    margin = reach * scale + 7
    return [
        put(food, color if k % 3 else _tint(color, 0.16), x, y, scale, (turn / 20 - 9) if upright else turn)
        for k, (x, y, turn) in enumerate(spots(jar, top, foot, step, seed, margin))
    ]  # fmt: skip


def _label(
    jar: Jar, y: float, h: float, label: str | None, food: Food, color: str, ground: str, size: float = 40
) -> list[str]:
    """The label round the jar: its food on a band of ``ground``, over the product's word. With no
    word to print, the food fills a paper label."""
    w = min(jar.width(y), jar.width(y + h)) - 9
    cx, sag = jar.cx, w * TILT * 0.95
    edge = _shade(ground, 0.35)
    if not label:
        return [
            _path(band(cx, w, y, h, sag), PAPER, LW_DETAIL),
            _line(f"M{cx - w + 7:.1f},{y + 8:.1f} Q{cx:g},{y + 8 + 2 * sag:.1f} {cx + w - 7:.1f},{y + 8:.1f} M{cx - w + 7:.1f},{y + h - 8:.1f} Q{cx:g},{y + h - 8 + 2 * sag:.1f} {cx + w - 7:.1f},{y + h - 8:.1f}", 3, stroke=ground),
            put(food, color, cx - w * 0.6, y + h * 0.5 + sag * 0.6, h / 74, -14),
            put(food, color, cx + w * 0.6, y + h * 0.5 + sag * 0.6, h / 74, 14),
            put(food, color, cx, y + h * 0.5 + sag, h / 56),
            f'<path d="{band(cx, w, y, h, sag)}" fill="url(#jar-light)" fill-opacity=".5"/>',
        ]  # fmt: skip
    head = h * 0.4
    return [
        _path(band(cx, w, y, head + 12, sag), ground, LW_DETAIL),
        _line(f"M{cx - w + 4:.1f},{y + 5:.1f} Q{cx:g},{y + 5 + 2 * sag:.1f} {cx + w - 4:.1f},{y + 5:.1f}", 1.4, stroke=edge),
        put(food, color, cx - w * 0.52, y + head * 0.5 + sag * 0.7, head / 58, -16),
        put(food, color, cx + w * 0.52, y + head * 0.5 + sag * 0.7, head / 58, 16),
        put(food, color, cx, y + head * 0.5 + sag * 0.8, head / 44),
        f'<path d="{band(cx, w, y, head + 12, sag)}" fill="url(#jar-light)" fill-opacity=".5"/>',
        *label_round(jar, y + head, h - head, label, size),
    ]


def _check(cx: float, half: float, top: float, h: float, color: str) -> list[str]:
    """A gingham print over a lid (:func:`kit_jar_parts.lid`): crossed bands on its side and disc."""
    ry = half * TILT
    across, disc = [], []
    for k in range(-5, 6):
        x = half * math.sin(math.radians(k * 16))
        drop = ry * math.sqrt(max(0.0, 1 - (x / half) ** 2))
        across.append(f"M{x + cx:.1f},{top + drop + 2:.1f} L{x + cx:.1f},{top + h + drop - 1:.1f}")
        disc.append(f"M{x + cx:.1f},{top - drop + 1:.1f} L{x + cx:.1f},{top + drop - 1:.1f}")
    rows = " ".join(
        f"M{cx - half + 2:.1f},{top + at:.1f} Q{cx:g},{top + at + 2 * ry:.1f} {cx + half - 2:.1f},{top + at:.1f}"
        for at in (10, 26)
    )
    ways = " ".join(
        f"M{cx - half * math.sqrt(1 - t * t) + 4:.1f},{top + ry * t:.1f} L{cx + half * math.sqrt(1 - t * t) - 4:.1f},{top + ry * t:.1f}"
        for t in (-0.62, 0.0, 0.62)
    )
    soft = ' stroke-opacity=".5" style="stroke-linecap:butt"'
    return [
        _line(" ".join(across), 9, soft, color),
        _line(rows, 9, soft, color),
        _line(" ".join(disc), 8, soft, color),
        _line(ways, 3.4, soft, color),
    ]


# --------------------------------------------------------------------------
# Jam
# --------------------------------------------------------------------------

_JAM = Jar(neck=100, top=70, collar=94, shoulder=124, half=121, foot=350, heel=24)


def _flutes(jar: Jar, color: str) -> list[str]:
    """The flat facets pressed into a preserve jar, over and under its label."""
    out = []
    for k in (-3, -2, -1, 1, 2, 3):
        x = jar.cx + jar.half * math.sin(math.radians(k * 22))
        up = jar.cx + (x - jar.cx) * 0.9
        out.append(f"M{up:.1f},{jar.collar + 13:.1f} Q{x:.1f},{jar.collar + 22:.1f} {x:.1f},{jar.shoulder + 14:.1f} L{x:.1f},{jar.foot - 12:.1f}")
    d = " ".join(out)
    return [_line(d, 2.2, ' stroke-opacity=".28"', _shade(color, 0.6)), _highlight(d, 1, 0.5)]


def jam(
    food: Food, bit: Food | None, step: float, scale: float, paint: str, fill: Fill, label: str | None
) -> list[str]:
    """A fluted preserve jar under a gingham lid. ``bit`` is the fruit left whole in it."""
    jar, cloth = _JAM, fill.accent
    seen = _shade(paint, 0.14) if bit is foods.berry else _mix(paint, "#ffffff", 0.1)
    return [
        LIGHT,
        _shadow(200, 352, 120),
        *glass(jar, paint, 90),
        *(_pieces(jar, bit, seen, 114, 336, step, scale) if bit else []),
        *_flutes(jar, paint),
        *glaze(jar),
        *_label(jar, 164, 128, label, food, paint, _tint(paint, 0.62)),
        *lid(200, 109, 46, 38, cloth),
        # a check prints on a pale lid; a dark one is plain lacquer
        *([] if int(cloth[1:3], 16) < 0x80 else _check(200, 109, 46, 38, paint)),
    ]  # fmt: skip


def gift_jam(
    food: Food, bit: Food, step: float, scale: float, paint: str, fill: Fill, label: str | None
) -> list[str]:
    """The preserve jar under a gingham cloth tied with twine, a tag hung from the knot."""
    jar, cloth = _JAM, fill.accent
    cap = "M104,56 Q104,38 140,34 Q200,27 260,34 Q296,38 296,56 L300,86 Q200,112 100,86 Z"
    skirt = "M102,84 Q200,110 298,84 L330,120 Q316,132 304,122 Q290,142 272,130 Q254,150 234,134 Q216,152 198,136 Q178,152 162,134 Q142,148 126,130 Q108,140 94,122 Q80,130 70,118 Z"
    folds = "M112,98 L96,120 M140,106 L128,128 M170,110 L163,132 M200,112 L198,134 M230,110 L234,132 M260,106 L271,128 M288,98 L304,120"
    # crossed bands of the check: down the crown, fanned over the skirt, and round both
    down = " ".join(
        f"M{200 + k * 17},{35 + abs(k) * 0.9:.1f} L{200 + k * 18},{98 - abs(k) * 1.6:.1f} M{200 + k * 18},{105 - abs(k) * 2:.1f} L{200 + k * 23},{127 - abs(k):.1f}"
        for k in range(-5, 6)
    )
    rows = "M108,48 Q200,58 292,48 M104,64 Q200,82 296,64 M88,106 Q200,140 312,106"
    soft = ' stroke-opacity=".55" style="stroke-linecap:butt"'
    return [
        LIGHT,
        _shadow(200, 352, 120),
        *glass(jar, paint, 90),
        *_pieces(jar, bit, _shade(paint, 0.1), 122, 336, step, scale),
        *_flutes(jar, paint),
        *glaze(jar),
        *_label(jar, 178, 122, label, food, paint, _tint(cloth, 0.6)),
        _path(skirt, "#ffffff"),
        _path(cap, "#ffffff"),
        _line(down, 9, soft, cloth),
        _line(rows, 9, soft, cloth),
        _line(folds, 1.8, ' stroke-opacity=".55"', _shade(cloth, 0.45)),
        f'<path d="{skirt}" fill="url(#jar-light)"/><path d="{cap}" fill="url(#jar-light)"/>',
        _line("M100,87 Q200,113 300,87", 7, stroke=_shade(TWINE, 0.45)),
        _line("M100,87 Q200,113 300,87", 4.4, ' stroke-dasharray="5 2"', TWINE),
        _line("M256,97 Q236,74 226,88 Q230,100 256,97 Q276,72 288,82 Q284,98 256,97 M256,97 L246,126 M256,97 L274,146", 3.4, stroke=TWINE),
        '<g transform="rotate(14 274 146)">',
        _path("M274,142 L292,156 L292,204 L256,204 L256,156 Z", KRAFT, 2),
        f'<circle cx="274" cy="154" r="3.4" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>',
        _path("M274,194 Q258,182 264,174 Q270,169 274,177 Q278,169 284,174 Q290,182 274,194 Z", cloth, 1.4),
        "</g>",
        _highlight("M122,60 Q124,46 148,42", 5, 0.6),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Honey
# --------------------------------------------------------------------------


def honey(clear: bool, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A six-sided jar under a gold lid, sealed by a strip of the accent's paper. Clear honey lets
    the light through and holds a few bubbles; set honey is pale and dense, with a swirl in it."""
    x0, x1, x2, x3 = 78, 138, 262, 322
    body = "M118,74 L282,74 L282,96 L322,128 L322,334 L262,358 L138,358 L78,334 L78,128 L118,96 Z"
    held = "M124,92 L276,92 L276,100 L315,132 L315,325 L260,346 L140,346 L85,325 L85,132 L124,100 Z"
    left = f"M124,96 L146,96 L{x1},138 L{x1},346 L85,325 L85,132 Z"
    right = f"M276,96 L254,96 L{x2},138 L{x2},346 L315,325 L315,132 Z"
    ground = _tint(paint, 0.55)
    hexes = [
        (cx, cy) for cx, cy in ((160, 184), (180, 195.5), (160, 207), (240, 184), (220, 195.5), (240, 207))
    ]  # fmt: skip
    cell = "M{0:g},{1:g} l11.5,6.6 v13.3 l-11.5,6.6 l-11.5,-6.6 v-13.3 Z"
    comb = " ".join(cell.format(cx, cy - 13.3) for cx, cy in hexes)
    if clear:
        inside = [
            '<linearGradient id="honey-glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a3d00" stop-opacity=".3"/><stop offset=".55" stop-color="#ffd76a" stop-opacity=".1"/><stop offset="1" stop-color="#ffe79a" stop-opacity=".75"/></linearGradient>',
            f'<path d="{held}" fill="url(#honey-glow)"/>',
            *(
                f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity=".35" stroke="{_shade(paint, 0.25)}" stroke-width=".8"/>'
                for x, y, r in ((104, 160, 3), (112, 300, 4), (166, 122, 3.4), (228, 118, 2.4), (296, 176, 3), (290, 304, 2.6), (182, 334, 3), (236, 330, 4), (98, 232, 2.4), (304, 246, 3.6))
            ),
        ]
    else:
        inside = [
            f'<path d="{held}" fill="#fff3d2" fill-opacity=".42"/>',
            _line("M90,150 Q110,138 132,152 M144,116 Q180,102 206,120 T256,118 M268,150 Q292,134 312,152 M90,306 Q112,292 134,312 M146,334 Q190,316 254,336 M268,312 Q292,294 312,308", 5, ' stroke-opacity=".6"', "#fffaf0"),
            _line("M92,160 Q110,148 132,162 M146,126 Q180,112 206,130 T254,128 M270,160 Q292,146 312,162 M92,316 Q112,302 134,322", 2, ' stroke-opacity=".35"', _shade(paint, 0.4)),
        ]  # fmt: skip
    return [
        LIGHT,
        _shadow(200, 354, 122),
        _path(body, "#dfe9ea"),
        _path(held, paint, 1.0, stroke=_shade(paint, 0.35)),
        *inside,
        f'<path d="{left}" fill="#ffffff" fill-opacity=".2"/>',
        f'<path d="{right}" fill="{_shade(paint, 0.6)}" fill-opacity=".26"/>',
        f'<path d="{body}" fill="url(#jar-light)" fill-opacity=".6"/>',
        _line(f"M146,100 L{x1},138 L{x1},358 M254,100 L{x2},138 L{x2},358 M{x0},128 L{x1},138 L{x2},138 L{x3},128", 1.8, ' stroke-opacity=".6"', _shade(paint, 0.5)),
        _highlight(f"M{x1 + 4},142 L{x1 + 4},344 M{x2 + 4},142 L{x2 + 4},340", 2.4, 0.6),
        _highlight(f"M{x0 + 12},318 L{x0 + 12},140 L124,106", 6, 0.65),
        # the label: a comb and a bee over the word, on the front face and folded onto its sides
        _path("M84,166 L138,176 L138,322 L84,302 Z M316,166 L262,176 L262,322 L316,302 Z", _shade(ground, 0.12), LW_DETAIL),
        _path("M138,176 L262,176 L262,322 L138,322 Z", ground, LW_DETAIL),
        _path(comb, _tint(paint, 0.15), 1.4, stroke=_shade(paint, 0.35)),
        put(foods.bee, paint, 200, 202, 1.25),
        *_flat_label(110, 232, 180, 76, label, paint),
        *lid(200, 96, 44, 34, GOLD),
        # the paper seal, over the disc and down the front of the jar
        _path("M184,34 L216,34 L217,126 L183,126 Z", fill.accent, LW_DETAIL),
        _line("M186,44 Q200,46 214,44 M184,54 Q200,57 216,54 M188,110 L212,110 M188,116 L212,116", 1.2, ' stroke-opacity=".5"', _shade(paint, 0.4)),
        put(foods.bee, paint, 200, 80, 0.55),
    ]  # fmt: skip


def _flat_label(x: float, y: float, w: float, h: float, label: str | None, paint: str) -> list[str]:
    """A flat paper panel for the word, or, with none, a dipper dripping honey."""
    if label:
        return _panel(x, y, w, h, label, 40)
    cx, cy = x + w / 2, y + h / 2
    wood = "#b98246"
    return [
        *_panel(x, y, w, h, None),
        _path(f"M{cx - 72:g},{cy - 4:g} L{cx - 4:g},{cy - 4:g} L{cx - 4:g},{cy + 4:g} L{cx - 72:g},{cy + 4:g} Z", wood, 1.4),
        *(_path(f"M{cx + k * 9 - 2:g},{cy - r:g} h6 v{2 * r:g} h-6 Z", wood if k % 2 else _tint(wood, 0.25), 1.4) for k, r in enumerate((11, 17, 20, 20, 17, 11))),
        _path(f"M{cx + 4:g},{cy + 12:g} Q{cx + 24:g},{cy + 28:g} {cx + 44:g},{cy + 10:g} Q{cx + 40:g},{cy + 26:g} {cx + 28:g},{cy + 25:g} Q{cx + 28:g},{cy + 34:g} {cx + 24:g},{cy + 34:g} Q{cx + 20:g},{cy + 34:g} {cx + 21:g},{cy + 25:g} Q{cx + 8:g},{cy + 24:g} {cx + 4:g},{cy + 12:g} Z", paint, 1.4),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Chutney
# --------------------------------------------------------------------------


def _tag(x: float, y: float, food: Food, paint: str) -> list[str]:
    """A kraft tag hung at (``x``, ``y``) by its string."""
    return [
        f'<g transform="rotate(10 {x:g} {y:g})">',
        _path(f"M{x:g},{y - 4:g} L{x + 20:g},{y + 10:g} L{x + 20:g},{y + 62:g} L{x - 20:g},{y + 62:g} L{x - 20:g},{y + 10:g} Z", KRAFT, 2),
        f'<circle cx="{x:g}" cy="{y + 8:g}" r="3.2" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>',
        put(food, paint, x, y + 38, 0.72),
        "</g>",
    ]


def _belly(jar: Jar, food: Food, bits: Bits, paint: str, fill: Fill, label: str | None) -> list[str]:
    """The round-bellied jar of a chutney, its cut pieces and its spice, under a lacquered lid."""
    seen = []
    for k, (bit, step, scale) in enumerate(bits):
        color = _tint(paint, 0.14) if k == 0 else _tint(paint, 0.55)
        seen += _pieces(jar, bit, color, jar.collar + 14, jar.foot - 16, step, scale, seed=k + 3)
    return [
        *glass(jar, paint, jar.collar - 3),
        *seen,
        *glaze(jar),
        *_label(jar, jar.shoulder + 26, (jar.foot - jar.shoulder) * 0.62, label, food, _tint(paint, 0.3) if food is foods.onion else paint, KRAFT, jar.neck * 0.44),
        *lid(jar.cx, jar.neck + 8, jar.top - 18, jar.collar - jar.top + 12, fill.accent),
        _line(f"M{jar.cx - jar.neck - 2:g},{jar.collar + 4:g} Q{jar.cx:g},{jar.collar + 4 + 2 * jar.neck * TILT:.1f} {jar.cx + jar.neck + 2:g},{jar.collar + 4:g}", 4.4, ' stroke-dasharray="5 2"', TWINE),
    ]  # fmt: skip


def chutney(food: Food, bits: Bits, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A squat, round-bellied jar with a kraft tag tied at its neck."""
    jar = Jar(neck=96, top=72, collar=98, shoulder=150, half=134, foot=350, low=112, bulge=13, heel=26)
    return [
        LIGHT,
        _shadow(200, 352, 124),
        *_belly(jar, food, bits, paint, fill, label),
        _line("M272,112 Q292,116 300,130", 3, stroke=TWINE),
        *_tag(300, 130, food, _tint(paint, 0.3) if food is foods.onion else paint),
    ]  # fmt: skip


def gift_chutney(food: Food, bits: Bits, paint: str, fill: Fill, label: str | None) -> list[str]:
    """The jar before the box it is given in, and the recipe card that comes with it."""
    jar = Jar(neck=70, top=128, collar=146, shoulder=182, half=98, foot=352, low=84, bulge=9, heel=22, cx=246)
    box = "#7b5a3c"
    return [
        LIGHT,
        _shadow(200, 354, 158),
        # the box: its lid and its side, a ribbon round it
        _path("M44,96 L58,84 L232,84 L220,96 Z", _tint(box, 0.25), LW_DETAIL),
        _path("M220,96 L232,84 L232,342 L220,354 Z", _shade(box, 0.3), LW_DETAIL),
        _path("M44,96 L220,96 L220,354 L44,354 Z", box),
        '<path d="M44,96 L220,96 L220,354 L44,354 Z" fill="url(#jar-light)" fill-opacity=".6"/>',
        _path("M38,90 L226,90 L226,128 L38,128 Z", _tint(box, 0.12)),
        _path("M80,90 L98,90 L98,354 L80,354 Z", fill.accent, LW_DETAIL),
        # the recipe card tucked in it
        '<g transform="rotate(6 250 90)">',
        _path("M178,36 L322,36 L322,136 L178,136 Z", PAPER, 2),
        _path("M178,36 L322,36 L322,56 L178,56 Z", fill.accent, 1.4),
        _word("Recipe", 250, 46, 90, 15),
        _line("M192,70 L262,70 M192,82 L256,82 M192,94 L262,94", 2.2, ' stroke-opacity=".5"'),
        put(food, _tint(paint, 0.3) if food is foods.onion else paint, 292, 86, 0.95),
        "</g>",
        *_belly(jar, food, bits, paint, fill, label),
        # the bow on the box
        _path("M89,108 Q58,78 50,100 Q52,122 89,108 Q120,78 128,100 Q126,122 89,108 Z", fill.accent, 2),
        _path("M80,102 L98,102 L98,116 L80,116 Z", _shade(fill.accent, 0.15), 1.6),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Spread
# --------------------------------------------------------------------------


def nut_butter(food: Food, crunchy: bool, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A straight, wide jar under a ribbed screw lid. A smooth butter shows the folds it was
    filled in; a crunchy one its chopped nuts."""
    jar = Jar(neck=112, top=84, collar=100, shoulder=112, half=121, foot=352, heel=18)
    folds = " ".join(
        f"M{200 - 108 + dx},{y} Q{160 + dx},{y + d} 200,{y + 8} T{304 - dx},{y + 4}"
        for y, d, dx in ((130, 26, 0), (146, -14, 8), (322, 24, 2), (336, -10, 14))
    )
    return [
        LIGHT,
        _shadow(200, 354, 120),
        *glass(jar, paint, 98, wall=5),
        _line(folds, 5, ' stroke-opacity=".45"', _tint(paint, 0.45)),
        _line(folds, 1.4, ' stroke-opacity=".5"', _shade(paint, 0.4)),
        *(_pieces(jar, foods.crumb, paint, 124, 338, 21, 0.62) if crunchy else []),
        *glaze(jar),
        *_label(jar, 158, 140, label, food, paint, _tint(paint, 0.6)),
        *lid(200, 119, 48, 48, fill.accent, ribs=34, rolled=False),
    ]  # fmt: skip


def chocolate(food: Food, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A chocolate spread's jar, waisted for the hand, under a wide smooth lid."""
    jar = Jar(neck=98, top=84, collar=100, shoulder=140, half=128, foot=352, low=122, bulge=-15, heel=30)
    swirl = "M94,150 Q130,122 168,140 T250,132 Q286,126 308,150 M92,320 Q130,300 172,322 T300,316"
    return [
        LIGHT,
        _shadow(200, 354, 120),
        *glass(jar, paint, 98, wall=5),
        _line(swirl, 6, ' stroke-opacity=".5"', _tint(paint, 0.35)),
        _line(swirl, 1.6, ' stroke-opacity=".8"', _shade(paint, 0.5)),
        *glaze(jar),
        *_label(jar, 168, 132, label, food, paint, _tint(paint, 0.72)),
        *lid(200, 111, 48, 44, fill.accent),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Butter & Spreads: chilled tubs
# --------------------------------------------------------------------------


def houmous(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A round pot seen from above, its swirl and its roasted carrots under a clear lid."""
    cream = _mix(paint, "#f3e2bd", 0.78)
    wall = "M42,176 Q50,300 84,334 Q200,384 316,334 Q350,300 358,176 Z"
    swirl = "M200,150 Q236,148 234,166 Q228,188 186,184 Q136,178 142,144 Q154,108 218,110 Q288,116 288,162 Q280,212 196,214 Q104,210 92,154"
    return [
        LIGHT,
        _shadow(200, 340, 126),
        _path(wall, "#f4f1ea"),
        # the card sleeve round the pot, in the record's color
        _path("M50,232 Q200,322 350,232 L338,302 Q200,382 62,302 Z", paint, LW_DETAIL),
        f'<path d="{wall}" fill="url(#jar-light)"/>',
        *(put(f, c, x, y, s, t) for f, c, x, y, s, t in (
            (foods.carrot, _shade(paint, 0.05), 128, 302, 0.95, -20), (foods.carrot, _shade(paint, 0.05), 272, 302, 0.95, 20))),
        _path("M168,302 Q200,310 232,302 L230,332 Q200,340 170,332 Z", PAPER, LW_DETAIL),
        put(foods.pip, "#d9b97a", 189, 321, 0.9), put(foods.pip, "#d9b97a", 210, 321, 0.9),
        f'<ellipse cx="200" cy="162" rx="164" ry="104" fill="#e9eef0" stroke="{INK}" stroke-width="3"/>',
        f'<ellipse cx="200" cy="162" rx="146" ry="90" fill="{cream}" stroke="{_shade(cream, 0.35)}" stroke-width="1.6"/>',
        '<ellipse cx="200" cy="162" rx="146" ry="90" fill="url(#jar-light)" fill-opacity=".6"/>',
        _line(swirl, 15, ' stroke-opacity=".5"', _shade(cream, 0.22)),
        _line(swirl, 9, ' stroke-opacity=".85"', _tint(cream, 0.4)),
        *(put(foods.chunk, paint, x, y, s, t) for x, y, s, t in (
            (186, 146, 0.95, 20), (214, 164, 0.85, 120), (168, 170, 0.7, 70), (236, 136, 0.75, 200), (120, 178, 0.6, 30), (268, 186, 0.65, 90), (206, 124, 0.6, 160))),
        *(put(foods.pip, "#9c6a34", x, y, 0.3, t) for x, y, t in ((150, 122, 10), (246, 200, 60), (110, 146, 120), (290, 150, 30), (170, 204, 90), (222, 100, 0), (142, 204, 40), (258, 116, 70))),
        # the clear lid: its rim and the light across it
        '<ellipse cx="200" cy="160" rx="154" ry="96" fill="#ffffff" fill-opacity=".12" stroke="#ffffff" stroke-width="2.5" stroke-opacity=".8"/>',
        '<path d="M86,114 Q128,72 196,68 L108,216 Q62,176 86,114 Z" fill="#ffffff" fill-opacity=".22"/>',
        _highlight("M62,138 Q84,82 158,68", 6, 0.75),
        _highlight("M330,196 Q306,240 238,254", 4, 0.55),
        *([_word(label, 200, 280, 120, 26)] if label else []),
    ]  # fmt: skip


def spread_tub(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An oblong plastic tub under its printed lid, seen from above: an olive branch and a curl of
    the spread."""
    top = "M88,64 L312,64 Q332,64 337,82 L362,194 Q366,216 342,216 L58,216 Q34,216 38,194 L63,82 Q68,64 88,64 Z"
    face = "M96,76 L304,76 Q320,76 324,90 L344,186 Q347,203 330,203 L70,203 Q53,203 56,186 L76,90 Q80,76 96,76 Z"
    wall = "M44,216 L356,216 L334,330 Q330,350 308,350 L92,350 Q70,350 66,330 Z"
    lip = "M38,196 Q36,232 58,232 L342,232 Q364,232 362,196 Q364,216 342,216 L58,216 Q36,216 38,196 Z"
    olive = "#8a9a3c"
    return [
        LIGHT,
        '<linearGradient id="tub-light" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".5"/><stop offset=".5" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity=".18"/></linearGradient>',
        _shadow(200, 350, 140),
        _path(wall, paint),
        f'<path d="{wall}" fill="url(#jar-light)" fill-opacity=".75"/>',
        _path("M52,256 L348,256 L338,308 L62,308 Z", "#fffdf4", LW_DETAIL),
        *(put(foods.olives, olive, x, 282, 0.85, t) for x, t in ((104, -8), (200, 0), (296, 8))),
        _path("M140,272 Q152,262 164,274 Q158,292 146,292 Q138,284 140,272 Z M236,272 Q248,262 260,274 Q254,292 242,292 Q234,284 236,272 Z", _tint(paint, 0.2), 1.2),
        _path(lip, _shade(paint, 0.12), LW_DETAIL),
        _path(top, _tint(paint, 0.12)),
        _path(face, "#fffdf4", LW_DETAIL),
        # a curl of the spread on the lid, with the branch beside it
        _path("M92,180 Q86,150 116,140 Q124,112 160,116 Q196,104 214,128 Q240,138 232,162 Q236,184 208,186 L112,188 Q96,190 92,180 Z", paint, 2),
        _line("M112,166 Q120,142 150,142 Q186,140 188,160 Q180,174 156,168 Q142,160 158,152", 4, stroke=_shade(paint, 0.22)),
        _highlight("M108,158 Q114,136 144,130 M170,126 Q196,122 206,138", 5, 0.75),
        put(foods.olives, olive, 278, 138, 2.1, -6),
        f'<path d="{top}" fill="url(#tub-light)"/>',
        _highlight("M58,176 L76,92 Q80,74 98,71 L190,71", 4, 0.8),
        *([_word(label, 200, 282, 220, 34)] if label else []),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Pickle
# --------------------------------------------------------------------------

_TALL = Jar(neck=94, top=66, collar=86, shoulder=112, half=115, foot=352, heel=22)


def pickle(
    food: Food, liquor: str, step: float, scale: float, paint: str, fill: Fill, label: str | None,
    reach: float = 20.0, spice: Food | None = None, spice_color: str = "#c9a24a",
) -> list[str]:  # fmt: skip
    """A tall jar packed with whole pieces of ``food`` in ``liquor``. The label is a low one, so
    they show over it."""
    jar = _TALL
    standing = food is foods.gherkin
    if standing:
        # gherkins are packed on end, side by side, in two layers
        packed = [
            put(food, paint if k % 2 else _shade(paint, 0.14), 200 + x, y + (k % 2) * 6, scale, (x / 9) + (k % 3 - 1) * 3)
            for y in (150, 304)
            for k, x in enumerate((-88, 88, -54, 54, -19, 19))
        ]
    else:
        packed = _pieces(jar, food, paint, 116, 330, step, scale, seed=5, reach=reach, upright=food is foods.onion)
    return [
        LIGHT,
        _shadow(200, 354, 114),
        *glass(jar, liquor, 82),
        *packed,
        *(_pieces(jar, spice, spice_color, 108, 338, 44, 0.42, seed=9) if spice else []),
        f'<path d="{jar.outline(82, 6, 11)}" fill="{liquor}" fill-opacity=".2"/>',
        *glaze(jar),
        *_label(jar, 204, 92, label, foods.dill if standing else food, "#4f7f3a" if standing else paint, _tint(paint, 0.3)),
        *lid(200, 103, 44, 34, fill.accent),
    ]  # fmt: skip


def onion_pickle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Slow-cooked onions, sold beside the pickles in the same tall jar."""
    jar = _TALL
    return [
        LIGHT,
        _shadow(200, 354, 114),
        *glass(jar, paint, 82),
        *_pieces(jar, foods.strand, _tint(paint, 0.12), 108, 336, 25, 0.68, seed=4),
        *glaze(jar),
        *_label(jar, 192, 104, label, foods.onion, _tint(paint, 0.35), _tint(paint, 0.3)),
        *lid(200, 103, 44, 34, fill.accent),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Sauce
# --------------------------------------------------------------------------


def pasta_sauce(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A long-shouldered jar of chunky tomato sauce, flecked with basil."""
    jar = Jar(neck=78, top=60, collar=78, shoulder=158, half=118, foot=352, heel=22)
    return [
        LIGHT,
        _shadow(200, 354, 116),
        *glass(jar, paint, 76),
        *_pieces(jar, foods.chunk, _tint(paint, 0.12), 104, 336, 29, 0.68),
        *_pieces(jar, foods.crumb, "#3f7a3a", 100, 338, 38, 0.42, seed=8),
        *glaze(jar),
        *_label(jar, 186, 120, label, foods.tomato, paint, "#f3e3c3"),
        *lid(200, 87, 42, 30, fill.accent),
    ]  # fmt: skip


def pesto(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A small, squat jar of basil pesto under its layer of olive oil."""
    jar = Jar(neck=106, top=96, collar=116, shoulder=140, half=130, foot=350, heel=30)
    oil = "#c9b53a"
    rim = jar.width(134) - 6
    layer = f"M{200 - 100},112 L{200 + 100},112 L{200 + rim:.1f},132 Q200,{132 + 2 * rim * 0.07:.1f} {200 - rim:.1f},132 Z"
    return [
        LIGHT,
        _shadow(200, 352, 126),
        *glass(jar, paint, 112),
        *_pieces(jar, foods.crumb, _shade(paint, 0.3), 152, 336, 19, 0.45, seed=2),
        *_pieces(jar, foods.crumb, "#e9d9a4", 156, 334, 34, 0.5, seed=6),
        _path(layer, oil, 1.2, stroke=_shade(oil, 0.4)),
        *glaze(jar),
        *_label(jar, 184, 116, label, foods.basil, paint, _tint(paint, 0.45)),
        *lid(200, 115, 72, 34, fill.accent),
    ]  # fmt: skip


def gravy(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A drum of gravy granules under a flip lid, its label printed with a gravy boat."""
    jar = Jar(neck=110, top=80, collar=96, shoulder=108, half=117, foot=352, heel=14)
    grain = _mix(paint, "#3a2012", 0.62)
    boat = "M146,232 Q156,262 200,264 Q244,262 250,236 Q262,226 274,216 L252,220 Q200,230 146,222 Q124,214 120,232 Q120,250 150,246"
    return [
        LIGHT,
        _shadow(200, 354, 116),
        *glass(jar, grain, 94, wall=5),
        *_pieces(jar, foods.granule, _tint(grain, 0.12), 122, 340, 17, 0.72, seed=7, reach=14),
        *glaze(jar),
        _path(band(200, 108, 160, 142, 12), paint, LW_DETAIL),
        _path(band(200, 108, 174, 112, 12), PAPER, LW_DETAIL),
        *(
            _label(jar, 176, 104, label, foods.spice, paint, PAPER)
            if label
            else [
                _path(boat, "#ffffff", 2.4),
                _path("M150,223 Q200,232 252,221 Q250,234 200,236 Q156,234 150,223 Z", _mix(paint, "#5a2a18", 0.55), 1.4),
                _path("M176,264 L224,264 L234,276 Q200,282 166,276 Z", "#ffffff", 2.4),
                _line("M176,210 q-7,-7 0,-13 M200,212 q-7,-7 0,-13 M224,210 q-7,-7 0,-13", 2.4, ' stroke-opacity=".5"'),
                put(foods.grapes, paint, 118, 212, 0.62), put(foods.grapes, paint, 284, 256, 0.62),
            ]
        ),
        f'<path d="{band(200, 108, 160, 142, 12)}" fill="url(#jar-light)" fill-opacity=".5"/>',
        *lid(200, 116, 46, 44, fill.accent, ribs=0, rolled=False),
        # the flap the granules are shaken from
        _path("M150,50 Q200,60 250,50 L240,40 Q200,34 160,40 Z", _tint(fill.accent, 0.28), 1.6),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# World Food
# --------------------------------------------------------------------------


def paste(food: Food, bits: tuple[tuple[Food, str, float, float], ...], trim: str, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cooking paste's jar, narrowing to its foot, its lid and label banded in a pattern. ``bits``
    are what is ground into it."""
    jar = Jar(neck=106, top=76, collar=94, shoulder=116, half=126, foot=352, low=106, heel=20)
    seen: list[str] = []
    for k, (bit, color, step, scale) in enumerate(bits):
        seen += _pieces(jar, bit, color or _tint(paint, 0.22), 114, 336, step, scale, seed=k + 11)
    teeth, half, foot = [], 113, 84
    for k in range(-6, 7):
        x = 200 + half * math.sin(math.radians(k * 13.5))
        wide = max(2.2, 11 * math.cos(math.radians(k * 13.5)))
        y = foot + 2 * half * TILT * (1 - ((x - 200) / half) ** 2) / 2 - 3
        teeth.append(f"M{x - wide:.1f},{y:.1f} L{x:.1f},{y - 19:.1f} L{x + wide:.1f},{y:.1f} Z")
    w = min(jar.width(158), jar.width(300)) - 9
    return [
        LIGHT,
        _shadow(200, 354, 108),
        *glass(jar, paint, 92),
        *seen,
        *glaze(jar),
        *_label(jar, 158, 136, label, food, paint, trim),
        _path(band(200, w, 294, 14, w * TILT * 0.95), trim, LW_DETAIL),
        _line(f"M{200 - w + 5:.1f},301 Q200,{301 + 2 * w * TILT * 0.95:.1f} {200 + w - 5:.1f},301", 5, ' stroke-dasharray="1 10"', "#ffffff"),
        *lid(200, half, 46, 40, fill.accent),
        _path(" ".join(teeth), trim, 1.2, stroke=_shade(trim, 0.4)),
    ]  # fmt: skip


_f = functools.partial
DRAWINGS = {
    "strawberry jam": _f(jam, foods.strawberry, foods.hulled, 38, 0.8),
    "raspberry jam": _f(jam, foods.raspberry, foods.pip, 17, 0.36),
    "seedless jam": _f(jam, foods.raspberry, None, 0, 0),
    "apricot jam": _f(jam, foods.apricot, foods.apricot, 42, 0.85),
    "damson jam": _f(jam, foods.damson, foods.berry, 36, 0.8),
    "cherry jam": _f(jam, foods.cherries, foods.berry, 36, 0.84),
    "marmalade": _f(jam, foods.citrus, foods.peel, 28, 0.8),
    "thin cut marmalade": _f(jam, foods.citrus, foods.peel, 20, 0.52),
    "lemon curd": _f(jam, foods.lemon, None, 0, 0),
    "blackcurrant jam": _f(jam, foods.currants, foods.berry, 24, 0.5),
    "gift blackcurrant jam": _f(gift_jam, foods.currants, foods.berry, 24, 0.62),
    "gift raspberry jam": _f(gift_jam, foods.raspberry, foods.pip, 17, 0.36),
    "gift strawberry jam": _f(gift_jam, foods.strawberry, foods.hulled, 34, 0.76),
    "gift apricot jam": _f(gift_jam, foods.apricot, foods.apricot, 38, 0.8),
    "gift damson jam": _f(gift_jam, foods.damson, foods.berry, 33, 0.76),
    "clear honey": _f(honey, True),
    "set honey": _f(honey, False),
    "onion chutney": _f(chutney, foods.onion, ((foods.strand, 25, 0.68),)),
    "tomato chutney": _f(chutney, foods.tomato, ((foods.chunk, 30, 0.72), (foods.pip, 30, 0.3))),
    "mango chutney": _f(chutney, foods.mango, ((foods.chunk, 32, 0.8), (foods.nigella, 26, 0.36))),
    "apple chutney": _f(chutney, foods.apple, ((foods.chunk, 27, 0.66), (foods.pip, 32, 0.34))),
    "gift apple chutney": _f(gift_chutney, foods.apple, ((foods.chunk, 26, 0.6), (foods.pip, 34, 0.36))),
    "gift onion chutney": _f(gift_chutney, foods.onion, ((foods.strand, 23, 0.6),)),
    "gift tomato chutney": _f(gift_chutney, foods.tomato, ((foods.chunk, 24, 0.58), (foods.pip, 26, 0.3))),
    "gift mango chutney": _f(gift_chutney, foods.mango, ((foods.chunk, 28, 0.7), (foods.nigella, 24, 0.32))),
    "peanut butter": _f(nut_butter, foods.peanut, False),
    "crunchy peanut butter": _f(nut_butter, foods.peanut, True),
    "almond butter": _f(nut_butter, foods.almond, False),
    "cashew butter": _f(nut_butter, foods.cashew, False),
    "hazelnut spread": _f(chocolate, foods.hazelnut),
    "chocolate spread": _f(chocolate, foods.cocoa),
    "houmous pot": houmous,
    "spread tub": spread_tub,
    "gherkins": _f(pickle, foods.gherkin, "#c3c98a", 0, 1.0, spice=foods.seed),
    "pickled onions": _f(pickle, foods.onion, "#a8743c", 40, 1.05, spice=foods.seed, spice_color="#5a3a22"),
    "onion pickle": onion_pickle,
    "dried tomatoes": _f(pickle, foods.dried_tomato, "#dd9a3c", 34, 0.95, spice=foods.crumb, spice_color="#5f7a3a"),
    "tomatoes in olive oil": _f(pickle, foods.dried_tomato, "#b9a63a", 27, 0.72),
    "preserved lemons": _f(pickle, foods.lemon, "#efe3b0", 52, 1.45, reach=22),
    "cherries in syrup": _f(pickle, foods.berry, "#8a1f28", 34, 0.92, reach=17),
    "pasta sauce": pasta_sauce,
    "pesto": pesto,
    "gravy granules": gravy,
    "korma paste": _f(paste, foods.spice, ((foods.pip, "#c98f2e", 24, 0.32), (foods.crumb, "#7a9a4a", 40, 0.3)), "#e6a92e"),
    "thai curry paste": _f(paste, foods.chilli, ((foods.pip, "#f3d79a", 20, 0.32), (foods.crumb, "#5a1410", 26, 0.42)), "#4f9a62"),
    "mango relish": _f(paste, foods.mango, ((foods.chunk, "", 30, 0.7), (foods.nigella, "", 34, 0.32)), "#e2703a"),
    "harissa": _f(paste, foods.chilli, ((foods.crumb, "#5a1410", 18, 0.4), (foods.pip, "#eccb8a", 28, 0.3)), "#e0b64a"),
    "coconut paste": _f(paste, foods.coconut, ((foods.crumb, "#9db36a", 26, 0.4), (foods.crumb, "#ffffff", 22, 0.4)), "#6fb1a0"),
    "miso paste": _f(paste, foods.soybeans, ((foods.crumb, "", 21, 0.44),), "#c0503c"),
}  # fmt: skip
