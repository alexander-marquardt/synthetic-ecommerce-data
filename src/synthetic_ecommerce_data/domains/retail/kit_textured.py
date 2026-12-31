"""The textured drawings of a T-shirt, a celebration cake and a potted tree (gen#1559).

:mod:`textured_looks` says which categories are drawn with the first two; every ``potted_tree`` of
:mod:`kit_more` is drawn with the third. The shirt and the cake are lit from the upper left by
one gradient over the record's fill, with the material on top: a T-shirt's ribbed collar, folds
and stitched hems, a cake's piped and dripping icing. The tree is a crown of single leaves over
its pot. Each fills at least half of the product area at every size and pack sold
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
        out.append(_dim(f"M{px + r * 0.8:.1f},{py - 2:.1f} Q{px + r * 0.7:.1f},{py + r * 0.8:.1f} {px - r * 0.4:.1f},{py + r * 0.7:.1f} Q{px + r * 0.4:.1f},{py + r * 0.4:.1f} {px + r * 0.8:.1f},{py - 2:.1f} Z", 0.2))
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
            _path(f"M{x - 5},92 L{x - 5},52 L{x + 5},52 L{x + 5},92 Z", _tint(fill.base, 0.55), 1.4),
            _line(f"M{x - 5},64 L{x + 5},58 M{x - 5},76 L{x + 5},70 M{x - 5},88 L{x + 5},82", 2.2, stroke="#ffffff"),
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
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{_shade(leaves, 0.42)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>']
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
    spots = ((92, 116), (140, 78), (196, 52), (262, 82), (312, 124), (168, 134), (232, 130), (124, 168), (200, 182), (278, 172))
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
            _path("M104,226 L132,240 L150,222 L174,242 L200,224 L226,242 L250,222 L268,240 L296,226 L286,262 L114,262 Z", paint),
            _path(pot, paint),
            # the open weave of the sacking
            _line(" ".join(f"M{x},{254} L{200 + (x - 200) * 0.82:.0f},{350}" for x in range(116, 290, 8)), 0.9, ' stroke-opacity=".35"', _shade(fill.base, 0.5)),
            _line(" ".join(f"M{106 + (y - 250) * 0.19:.0f},{y} Q200,{y + 12} {294 - (y - 250) * 0.19:.0f},{y}" for y in range(260, 344, 8)), 0.9, ' stroke-opacity=".35"', _shade(fill.base, 0.5)),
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
DRAWINGS = {"jersey": jersey, "iced": iced}
