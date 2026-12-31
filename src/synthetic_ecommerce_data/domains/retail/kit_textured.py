"""The textured drawings of a T-shirt, a celebration cake, a potted tree, socks, a sweatshirt and a
foundation (gen#1559).

:mod:`textured_looks` says which categories are drawn with :data:`DRAWINGS`; every ``potted_tree``
of :mod:`kit_more` is drawn with the tree. Each is lit from the upper left by one gradient over the
record's fill, with the material on top: a garment's ribs, folds and stitched hems, a sock's rows
of knit, a cake's piped and dripping icing, a bottle's thick glass. The tree is a crown of single
leaves over its pot. Each fills at least half of the product area at every size and pack sold
(``tests/test_textured_looks_1559.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_garments import _dark


def _light(gid: str, lit: float = 0.34, dark: float = 0.3) -> str:
    """The gradient ``gid``: light from the upper left, shade at the lower right. It has no
    ``<defs>`` of its own: a pack puts the drawing inside one."""
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2=".55">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".58" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient>'
    )


def _shaded(d: str, paint: str, gid: str, width: float = 3.0) -> list[str]:
    """``d`` in ``paint`` under the light of gradient ``gid``."""
    return [_path(d, paint, width), f'<path d="{d}" fill="url(#{gid})"/>']


# --------------------------------------------------------------------------
# T-shirt
# --------------------------------------------------------------------------

_BODY = (
    "M150,44 Q200,58 250,44 L300,60 Q306,120 304,178 Q300,270 308,352 "
    "Q200,364 92,352 Q100,270 96,178 Q94,120 100,60 Z"
)
_SLEEVE = "M102,59 Q74,66 58,92 Q36,128 22,176 Q50,198 86,204 Q94,184 97,158 Q95,106 102,59 Z"


def jersey(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cotton T-shirt laid flat: a ribbed crew collar, set-in sleeves, soft folds from the
    arms and stitched hems."""
    seam = _shade(fill.base, 0.45)
    collar = "M150,44 Q158,96 200,98 Q242,96 250,44 L238,40 Q232,82 200,84 Q168,82 162,40 Z"
    ribs = " ".join(
        f"M{x0},{y0} L{x1},{y1}"
        for x0, y0, x1, y1 in (
            (153, 56, 164, 52), (157, 68, 168, 62), (164, 80, 174, 71), (174, 90, 182, 78),
            (187, 96, 191, 82), (200, 98, 200, 84), (213, 96, 209, 82), (226, 90, 218, 78),
            (236, 80, 226, 71), (243, 68, 232, 62), (247, 56, 236, 52),
        )
    )  # fmt: skip
    folds = (
        "M98,166 Q128,190 142,232 Q118,206 97,196 Z",
        "M112,350 Q126,290 118,236 Q138,292 132,353 Z",
    )
    return [
        _light("tee-light"),
        _shadow(200, 358, 112),
        *_shaded(_SLEEVE, paint, "tee-light"),
        *_shaded(_mirror(_SLEEVE), paint, "tee-light"),
        *_shaded(_BODY, paint, "tee-light"),
        # the inside of the back, seen in the open neck
        _path("M162,40 Q200,52 238,40 Q232,82 200,84 Q168,82 162,40 Z", _shade(fill.base, 0.35), LW_DETAIL),
        _path(collar, paint, 2.2, ' class="part-collar"'),
        _line(ribs, 1.0, ' stroke-opacity=".6"', seam),
        # each fold is a shaded hollow with a lit ridge beside it
        *[_dim(d, 0.12) for f in folds for d in (f, _mirror(f))],
        _dim("M180,353 Q196,300 188,262 Q206,306 200,354 Z", 0.1),
        _highlight("M146,240 Q124,206 104,194 M140,350 Q144,296 128,246 M208,352 Q212,304 196,264 M262,348 Q258,296 272,246", 3.5, 0.3),
        _highlight("M112,72 Q106,120 109,160 M50,112 Q38,140 32,168", 5, 0.32),
        # the hems' twin stitching
        _line("M93,336 Q200,348 307,336 M93,341 Q200,353 307,341", 1.1, ' stroke-dasharray="4 3"', seam),
        _line("M27,163 Q54,184 90,190 M373,163 Q346,184 310,190", 1.1, ' stroke-dasharray="4 3"', seam),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Cake
# --------------------------------------------------------------------------


def _drip(cx: float, y: float, rx: float, ry: float, lengths: tuple[float, ...]) -> str:
    """Icing poured over a tier: its round top, and a drip of each of ``lengths`` down its front."""
    n = len(lengths)

    def edge(i: float) -> tuple[float, float]:
        x = -1 + 2 * i / n
        return cx + rx * x, y + ry * (1 - x * x) ** 0.5

    d = f"M{cx - rx:.1f},{y:.1f} "
    for i, length in enumerate(lengths):
        (x0, y0), (x1, y1) = edge(i), edge(i + 1)
        low = max(y0, y1) + length
        d += f"C{x0:.1f},{low:.1f} {x1:.1f},{low:.1f} {x1:.1f},{y1 + 5:.1f} "
    return d + f"L{cx + rx:.1f},{y:.1f} A{rx},{ry} 0 0 0 {cx - rx:.1f},{y:.1f} Z"


def _piping(cx: float, y: float, rx: float, ry: float, count: int, r: float) -> list[str]:
    """A row of piped icing shells round the front of a tier's foot, each with its own shade."""
    out = []
    for i in range(count):
        x = -1 + (2 * i + 1) / count
        px, py = cx + rx * x, y + ry * (1 - x * x) ** 0.5
        out.append(_ellipse(px, py, r, r * 0.82, "#fffaf0", 1.2))
        out.append(
            _dim(
                f"M{px + r * 0.8:.1f},{py - 2:.1f} Q{px + r * 0.7:.1f},{py + r * 0.8:.1f} {px - r * 0.4:.1f},{py + r * 0.7:.1f} Q{px + r * 0.4:.1f},{py + r * 0.4:.1f} {px + r * 0.8:.1f},{py - 2:.1f} Z",
                0.2,
            )
        )
    return out


def _tier(cx: float, top: float, foot: float, rx: float, ry: float, paint: str) -> list[str]:
    """One round tier of cake, seen from a little above, under the cake's light."""
    d = f"M{cx - rx},{top} L{cx - rx},{foot} A{rx},{ry} 0 0 0 {cx + rx},{foot} L{cx + rx},{top} A{rx},{ry} 0 0 0 {cx - rx},{top} Z"
    return _shaded(d, paint, "cake-light")


def iced(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A two-tier celebration cake on its board: sponge in the record's fill, white icing dripping
    over each tier, piped shells round each foot, and two lit candles."""
    icing = "#fffdf7"
    candles = []
    for x in (178, 222):
        candles += [
            _path(
                f"M{x - 5},92 L{x - 5},52 L{x + 5},52 L{x + 5},92 Z", _tint(fill.base, 0.55), 1.4
            ),
            _line(
                f"M{x - 5},64 L{x + 5},58 M{x - 5},76 L{x + 5},70 M{x - 5},88 L{x + 5},82",
                2.2,
                stroke="#ffffff",
            ),
            _path(f"M{x},51 Q{x - 10},40 {x},24 Q{x + 10},40 {x},51 Z", "#f6b23c", 1.2),
            _path(f"M{x},50 Q{x - 4},44 {x},36 Q{x + 4},44 {x},50 Z", "#fff3b0", 0),
        ]
    return [
        _light("cake-light", 0.4, 0.38),
        _shadow(200, 356, 172),
        _ellipse(200, 336, 172, 25, "#d9dde0", LW_DETAIL),
        _ellipse(200, 331, 172, 25, "#f3f4f5", LW_DETAIL),
        *_tier(200, 236, 322, 158, 26, paint),
        _path(_drip(200, 236, 158, 26, (14, 26, 12, 20, 10, 16, 10, 24, 12, 28, 14)), icing, 1.8),
        _dim("M96,236 A108,18 0 0 0 312,240 Q300,262 200,264 Q110,262 96,236 Z", 0.14),
        *_piping(200, 322, 158, 26, 19, 9),
        *_tier(200, 104, 232, 104, 17, paint),
        _path(_drip(200, 104, 104, 17, (18, 34, 14, 26, 40, 20, 32, 16)), icing, 1.8),
        *_piping(200, 232, 104, 17, 13, 8.5),
        _dim("M206,120 Q270,118 300,106 Q290,90 236,88 Q268,102 206,120 Z", 0.1),
        _highlight("M108,130 L108,204 M54,268 L54,304", 6, 0.45),
        *candles,
        *(_panel(100, 253, 200, 64, label, 46, rim=(158, 26)) if label else []),
    ]


# --------------------------------------------------------------------------
# Potted tree
# --------------------------------------------------------------------------


def _foliage(cx: float, cy: float, rx: float, ry: float, count: int, leaves: str) -> list[str]:
    """A dense crown of ``count`` leaves round (cx, cy), the lit ones at the upper left and the
    shaded ones at the lower right, each with its midrib."""
    tones = (_shade(leaves, 0.3), _shade(leaves, 0.12), leaves, _tint(leaves, 0.25))
    out = [
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{_shade(leaves, 0.42)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    ]
    # The golden angle spreads the leaves evenly; the outermost are drawn first, under the rest.
    for i in reversed(range(count)):
        r, a = ((i + 0.5) / count) ** 0.5, math.radians(137.508 * i)
        ux, uy = math.cos(a) * r, math.sin(a) * r
        x, y = cx + ux * rx * 0.95, cy + uy * ry * 0.93
        light = -(ux + uy) / 2**0.5 + 0.35 * math.sin(2.4 * i)
        tone = tones[min(3, max(0, round(1.5 + 1.8 * light)))]
        turn = math.degrees(math.atan2(uy, ux)) + 25 * math.sin(1.7 * i)
        out.append(
            f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f})">'
            f'<path d="M-17,0 Q-3,-12 19,0 Q-3,12 -17,0 Z" fill="{tone}" stroke="{_shade(leaves, 0.55)}" stroke-width="0.9"/>'
            f'<path d="M-14,0 L15,0" fill="none" stroke="{_shade(leaves, 0.5)}" stroke-width="0.7"/></g>'
        )
    return out


def _fruit(label: str | None) -> list[str]:
    """The fruit a labelled apple or olive tree bears, each with its own light."""
    size, color = {"Apple": (12, "#c8312e"), "Olive": (6, "#3d3a4f")}.get(label or "", (0, ""))
    spots = (
        (92, 116),
        (140, 78),
        (196, 52),
        (262, 82),
        (312, 124),
        (168, 134),
        (232, 130),
        (124, 168),
        (200, 182),
        (278, 172),
    )
    return [
        f'<circle cx="{x}" cy="{y}" r="{size}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="{x - size * 0.35:.1f}" cy="{y - size * 0.35:.1f}" r="{size * 0.28:.1f}" fill="#ffffff" fill-opacity=".6"/>'
        for x, y in spots
        if size
    ]


def tree(paint: str, fill: Fill, label: str | None, leaves: str, wrap: str) -> list[str]:
    """``kit_more.potted_tree``: a dense crown over a broad pot, or over a hessian-wrapped one."""
    pot = "M106,250 L124,344 A76,12 0 0 0 276,344 L294,250 Z"
    out = [
        ground_shadow.ellipse(200, 352, 104, 10),
        _path("M186,262 Q190,220 184,176 L216,176 Q210,220 214,262 Z", "#7a6a52", LW_DETAIL),
        _dark("M202,262 Q203,220 202,196 L215,196 Q210,220 214,262 Z", 0.25),
        *_foliage(200, 128, 164, 104, 120, leaves),
        *_fruit(label),
    ]
    if wrap == "hessian":
        out += [
            _path(
                "M104,226 L132,240 L150,222 L174,242 L200,224 L226,242 L250,222 L268,240 L296,226 L286,262 L114,262 Z",
                paint,
            ),
            _path(pot, paint),
            # the open weave of the sacking
            _line(
                " ".join(
                    f"M{x},{254} L{200 + (x - 200) * 0.82:.0f},{350}" for x in range(116, 290, 8)
                ),
                0.9,
                ' stroke-opacity=".35"',
                _shade(fill.base, 0.5),
            ),
            _line(
                " ".join(
                    f"M{106 + (y - 250) * 0.19:.0f},{y} Q200,{y + 12} {294 - (y - 250) * 0.19:.0f},{y}"
                    for y in range(260, 344, 8)
                ),
                0.9,
                ' stroke-opacity=".35"',
                _shade(fill.base, 0.5),
            ),
        ]
    else:
        out += [
            _path(pot, paint),
            _path("M96,232 L96,254 A104,14 0 0 0 304,254 L304,232 Z", paint),
            f'<ellipse cx="200" cy="232" rx="104" ry="14" fill="{_shade(fill.base, 0.25)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
            '<ellipse cx="200" cy="234" rx="92" ry="10" fill="#4a3a2c"/>',
            _path("M186,238 Q190,220 188,204 L212,204 Q210,220 214,238 Z", "#7a6a52", LW_DETAIL),
            _dark("M98,256 A104,14 0 0 0 302,256 L300,264 Q200,284 104,264 Z", 0.2),
        ]
    out += [
        _lit("M112,262 L126,340 L146,346 L136,266 Z", 0.32),
        _dark("M232,270 Q264,266 288,260 L272,342 Q250,352 230,354 Z", 0.18),
    ]
    if wrap == "hessian":
        twine = _shade(fill.accent, 0.05)
        out += [
            _line("M112,262 Q200,280 288,262", 4.5, stroke=twine),
            _line("M200,271 Q184,284 176,298 M200,271 Q216,284 226,296", 3, stroke=twine),
        ]
    if label:
        out += [_line("M226,262 L244,286", 1.4), *_panel(210, 286, 76, 32, label, 18)]
    return out


#: look -> its drawing, called as a shape's own is.
#: The sweatshirt's torso down to its hem band, and its left sleeve down to its ribbed cuff.
_FLEECE = "M146,42 L108,58 Q100,110 98,170 L94,318 Q200,328 306,318 L302,170 Q300,110 292,58 L254,42 Q242,92 200,94 Q158,92 146,42 Z"
_LONG_SLEEVE = "M112,57 Q76,72 64,118 L24,300 Q46,316 82,314 L101,206 Z"
_HEM = "M94,316 Q200,326 306,316 L302,350 Q200,360 98,350 Z"
_CUFF = "M24,298 Q46,314 82,312 L78,346 Q46,348 22,334 Z"


def fleece(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A brushed cotton sweatshirt laid flat: long set-in sleeves, soft folds, and a ribbed collar,
    cuffs and hem."""
    seam = _shade(fill.base, 0.45)
    collar = "M146,42 Q156,102 200,104 Q244,102 254,42 L240,37 Q234,84 200,86 Q166,84 160,37 Z"
    neck = "M160,37 Q200,50 240,37 Q234,84 200,86 Q166,84 160,37 Z"
    collar_ribs = " ".join(
        f"M{x0},{y0} L{x1},{y1} M{400 - x0},{y0} L{400 - x1},{y1}"
        for x0, y0, x1, y1 in (
            (149, 54, 162, 49), (153, 66, 166, 59), (158, 78, 171, 69), (166, 89, 177, 76),
            (177, 98, 185, 82), (189, 103, 193, 85),
        )
    )  # fmt: skip
    hem_ribs = " ".join(
        f"M{x},{321 - (x - 200) ** 2 / 2300:.1f} L{x},{354 - (x - 200) ** 2 / 2300:.1f}"
        for x in range(104, 300, 8)
    )
    cuff_ribs = " ".join(
        f"M{x},{y} L{x - 3},{y + 32} M{400 - x},{y} L{403 - x},{y + 32}"
        for x, y in ((32, 304), (40, 308), (48, 311), (56, 312), (64, 313), (72, 313))
    )
    folds = (
        "M100,170 Q132,200 146,250 Q120,218 98,204 Z",
        "M106,316 Q124,262 114,212 Q136,262 128,318 Z",
        "M62,132 Q86,150 97,186 Q76,166 57,160 Z",
        "M36,250 Q62,262 90,258 Q62,276 32,268 Z",
        "M31,276 Q58,290 86,286 Q58,302 28,290 Z",
    )
    return [
        _light("fleece-light"),
        _shadow(200, 356, 116),
        *_shaded(_LONG_SLEEVE, paint, "fleece-light"),
        *_shaded(_mirror(_LONG_SLEEVE), paint, "fleece-light"),
        *_shaded(_FLEECE, paint, "fleece-light"),
        # each fold is a shaded hollow with a lit ridge beside it
        *[_dim(d, 0.13) for f in folds for d in (f, _mirror(f))],
        _dim("M184,319 Q198,272 190,236 Q208,276 204,320 Z", 0.1),
        _highlight("M150,260 Q130,222 106,206 M137,314 Q146,262 126,214 M212,318 Q216,276 200,240 M263,314 Q254,262 274,214", 3.5, 0.3),
        _highlight("M112,72 Q106,120 107,162 M66,128 L42,238", 5, 0.32),
        *[p for d in (_CUFF, _mirror(_CUFF)) for p in _shaded(d, paint, "fleece-light")],
        *[_dim(d, 0.08) for d in (_CUFF, _mirror(_CUFF))],
        _path(_HEM, paint, 3.0, ' class="part-hem"'),
        f'<path d="{_HEM}" fill="url(#fleece-light)"/>',
        # the inside of the back, seen in the open neck
        _path(neck, _shade(fill.base, 0.35), LW_DETAIL),
        _path(collar, paint, 2.2, ' class="part-collar"'),
        _line(f"{collar_ribs} {hem_ribs} {cuff_ribs}", 1.1, ' stroke-opacity=".55"', seam),
        # the twin stitching where the sleeves and the ribs are set in
        _line("M95,310 Q200,320 305,310 M115,62 Q107,112 105,172 L107,200 M285,62 Q293,112 295,172 L293,200", 1.1, ' stroke-dasharray="4 3"', seam),
    ]  # fmt: skip


#: One crew sock, its toe to the right, with its heel and its toe patch.
_CREW = "M60,34 L216,34 L214,188 Q216,214 242,226 L322,256 Q368,276 358,324 Q348,362 298,356 L140,336 Q58,322 58,238 Z"
_CREW_HEEL = "M58,226 L58,238 Q58,322 140,336 L172,340 Q160,256 58,226 Z"
_CREW_TOE = "M300,248 L322,256 Q368,276 358,324 Q348,362 298,356 L280,354 Q262,300 300,248 Z"
_CREW_CUFF = "M57,32 L219,32 L218,84 L58,84 Z"


def _crew(paint: str, fill: Fill, transform: str) -> str:
    seam = _shade(fill.base, 0.45)
    # the knit's rows of stitches, from the cuff round to the toe
    rows = " ".join(
        f"M{212 - 150 * t:.1f},88 L{211 - 150 * t:.1f},{190 + 42 * t:.1f}"
        f" Q{214 - 140 * t:.1f},{216 + 96 * t:.1f} {242 - 98 * t:.1f},{228 + 104 * t:.1f}"
        f" L{316 - 20 * t:.1f},{256 + 96 * t:.1f}"
        for t in (n / 15 for n in range(1, 15))
    )
    ribs = " ".join(f"M{x},36 L{x},81" for x in range(66, 216, 9))
    parts = [
        *_shaded(_CREW, paint, "knit-light"),
        _line(rows, 1.3, ' stroke-opacity=".34" stroke-dasharray="4 2.5"', seam),
        _path(_CREW_HEEL, paint, 1.6, ' class="part-heel"'),
        _dim(_CREW_HEEL, 0.12),
        _path(_CREW_TOE, paint, 1.6, ' class="part-toe"'),
        _dim(_CREW_TOE, 0.12),
        # the folds at the ankle, and the lit side of the leg and the foot
        _dim("M214,186 Q170,206 120,196 Q176,222 217,204 Z", 0.16),
        _dim("M226,218 Q190,246 138,240 Q196,262 246,228 Z", 0.13),
        _highlight("M206,180 Q170,196 130,190 M222,214 Q190,236 150,234", 3, 0.3),
        _highlight("M76,98 L75,200", 6, 0.32),
        _highlight("M250,242 L300,262", 5, 0.32),
        *_shaded(_CREW_CUFF, paint, "knit-light"),
        _line(ribs, 1.6, ' stroke-opacity=".5"', seam),
        _line("M58,78 L218,78", 1.1, ' stroke-dasharray="4 3"', seam),
    ]
    return f'<g class="sock" transform="{transform}">{"".join(parts)}</g>'


def knit(paint: str, fill: Fill, label: str | None, lone: str = "") -> list[str]:
    """A pair of knitted crew socks; a pack of them is :mod:`pack_copies`', which fans ``lone``
    socks, one for a pair, as it does the plain ``socks``."""
    light = [_light("knit-light"), _shadow(200, 358, 130)]
    if lone:
        return [*light, _crew(paint, fill, "translate(0 0) scale(1)")]
    return [
        *light,
        _crew(paint, fill, "translate(48 10) scale(.88)"),
        _crew(paint, fill, "translate(-26 38) scale(.9)"),
    ]


def glass(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "shouldered",
    top: str = "block",
    top_color: str = "#2b3440",
    emblem: str = "none",
    trim: str = "#cfd5da",
) -> list[str]:
    """A foundation in its glass bottle, the shade seen through the thick wall, before the carton
    it is sold in. The bottle's form, top and emblem are its line's (:mod:`pack_looks`)."""
    # deferred: kit_packs registers its shapes with the kit, which may not be loaded yet
    from synthetic_ecommerce_data.domains.retail import kit_packs as packs

    family = packs.FAMILIES["bottle"]
    drawn = family.forms[form]
    scale, wide, lap = 0.92, 178, 26
    half = _HALVES[form] * scale
    left = 200 - (wide + 2 * half - lap) / 2
    x, y = left + wide - lap + half - 200 * scale, 356 - 366 * scale
    right, card = left + wide, _tint(top_color, 0.72)
    mid = left + (wide - lap) / 2
    carton = f"M{left:g},58 L{right:g},58 L{right:g},346 L{left:g},346 Z"
    lid = f"M{left:g},58 L{left + 14:g},40 L{right - 14:g},40 L{right:g},58 Z"
    cap = min(family.half, drawn.panel[2] * 0.62)
    bottle = [
        # the glass, then the liquid inside its wall and above its thick base
        _path(drawn.body, _tint(fill.base, 0.6)),
        f'<g transform="translate(20 28) scale(.9 .88)">{_path(drawn.body, paint, 1.2, stroke=_shade(fill.base, 0.3))}</g>',
        f'<path d="{drawn.body}" fill="url(#glass-light)"/>',
        _highlight(
            f"M{200 - 0.6 * _HALVES[form]:g},358 L{200 + 0.6 * _HALVES[form]:g},358", 4, 0.8
        ),
        _highlight(drawn.gloss, 8, 0.6),
        *packs._top(family, drawn, top, top_color, trim),
        _highlight(
            f"M{200 - 0.5 * cap:g},{drawn.mouth - 14:g} L{200 - 0.5 * cap:g},{drawn.mouth - 5:g}",
            4,
            0.55,
        ),
        *packs._printed(family, drawn, label),
        *packs._lipstick_emblem(emblem, *drawn.mark, trim),
    ]
    return [
        _light("glass-light", 0.5, 0.26),
        _light("carton-light", 0.42, 0.2),
        _shadow(200, 354, (wide + 2 * half - lap) / 2),
        _path(lid, _shade(card, 0.12), LW_DETAIL),
        *_shaded(carton, card, "carton-light"),
        # the carton's foil bands, its emblem, and the shade as a dot
        _path(f"M{left:g},84 L{right:g},84 L{right:g},96 L{left:g},96 Z", trim, LW_DETAIL),
        _path(f"M{left:g},318 L{right:g},318 L{right:g},326 L{left:g},326 Z", trim, LW_DETAIL),
        *packs._lipstick_emblem(emblem, mid, 134, trim),
        f'<circle cx="{mid:g}" cy="212" r="34" fill="{fill.base}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight(f"M{mid - 22:g},204 Q{mid - 16:g},190 {mid - 2:g},188", 4, 0.6),
        _highlight(f"M{left + 9:g},106 L{left + 9:g},308", 4, 0.6),
        f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{"".join(bottle)}</g>',
    ]  # fmt: skip


#: Half the width of each form of ``kit_packs.BOTTLES``, which stands on x = 200.
_HALVES = {
    "shouldered": 58, "square": 70, "cone": 84, "waisted": 66,
    "flask": 96, "squat": 88, "slim": 44, "chamfered": 78,
}  # fmt: skip


DRAWINGS = {"jersey": jersey, "iced": iced, "fleece": fleece, "knit": knit, "glass": glass}
