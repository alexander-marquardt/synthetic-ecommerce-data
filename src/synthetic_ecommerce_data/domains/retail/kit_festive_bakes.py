"""The Christmas pudding and the panettone of :mod:`kit_more`, drawn as they come to the table
(gen#1192).

Both are lit from the upper left, and both show the fruit their records name: the pudding its
glossy cherries and orange zest, the panettone its cranberries and candied orange peel, on its crust
and in the crumb of the slice cut from it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from itertools import pairwise

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

CHERRY, CRANBERRY, PEEL, RAISIN = "#b3202c", "#a81f35", "#f0962e", "#2a1210"
HOLLY = "#2f7a3d"
CREAM = "#fbf3dd"
GOLD = "#d9b24c"
#: The brown paper a panettone is baked and sold in.
CASE = "#7d4f2c"

Spot = tuple[float, float, float]


def _ball_light(gid: str, lit: float, dark: float) -> str:
    """The gradient ``gid`` of a dome: a pool of light at its upper left, shade round its far edge."""
    return (
        f'<radialGradient id="{gid}" cx=".32" cy=".24" r=".86">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".38" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".55" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></radialGradient>'
    )


def _lump(x: float, y: float, r: float, color: str, kind: str) -> str:
    """One piece of fruit set in a bake: wrinkled, in its own shade, with a wet glint."""
    d = f"M{x - r:.1f},{y:.1f} Q{x - r:.1f},{y - 0.9 * r:.1f} {x - 0.1 * r:.1f},{y - 0.8 * r:.1f} Q{x + r:.1f},{y - r:.1f} {x + r:.1f},{y + 0.1 * r:.1f} Q{x + 0.8 * r:.1f},{y + 0.9 * r:.1f} {x:.1f},{y + 0.8 * r:.1f} Q{x - 0.9 * r:.1f},{y + 0.8 * r:.1f} {x - r:.1f},{y:.1f} Z"
    return (
        _path(d, color, 1.3, f' class="{kind}"', _shade(color, 0.55))
        + _dim(f"M{x + 0.9 * r:.1f},{y:.1f} Q{x + 0.7 * r:.1f},{y + 0.8 * r:.1f} {x:.1f},{y + 0.7 * r:.1f} Q{x + 0.5 * r:.1f},{y + 0.4 * r:.1f} {x + 0.9 * r:.1f},{y:.1f} Z", 0.28)
        + _highlight(f"M{x - 0.5 * r:.1f},{y - 0.1 * r:.1f} Q{x - 0.4 * r:.1f},{y - 0.5 * r:.1f} {x:.1f},{y - 0.5 * r:.1f}", max(1.2, 0.26 * r), 0.75)
    )


def _zest(x: float, y: float, r: float, turn: float) -> str:
    """One curled strip of orange peel, its pith along the inside of the curl."""
    d = f"M{-r:g},{0.3 * r:.1f} Q{-0.2 * r:.1f},{-0.9 * r:.1f} {r:g},{-0.1 * r:.1f}"
    return (
        f'<g class="peel" transform="translate({x:g} {y:g}) rotate({turn:g})">'
        + _line(d, 0.62 * r + 2, "", _shade(PEEL, 0.5))
        + _line(d, 0.62 * r, "", PEEL)
        + _highlight(d, 0.16 * r, 0.6, f' transform="translate(0 {-0.12 * r:.1f})"')
        + "</g>"
    )


def _holly(x: float, y: float, length: float, turn: float) -> str:
    """A glossy holly leaf from its stalk at (x, y): five spines a side, a pale midrib and veins."""
    n = length
    edge = [(0.0, 0.0)]
    for i in range(5):  # a spine, then the hollow after it
        t = 0.12 + 0.17 * i
        h = (0.24, 0.36, 0.38, 0.3, 0.19)[i]
        edge += [(t * n, h * n), ((t + 0.1) * n, h * 0.52 * n)]
    edge.append((n, 0.0))

    def half(side: int) -> str:
        d = "M0,0"
        for (x0, y0), (x1, y1) in pairwise(edge):
            d += f" Q{(x0 + x1) / 2:.1f},{side * (min(y0, y1) + 0.18 * abs(y1 - y0)):.1f} {x1:.1f},{side * y1:.1f}"
        return d

    veins = " ".join(f"M{t * n:.1f},0 L{(t + 0.1) * n:.1f},{s * 0.2 * n:.1f}" for t in (0.14, 0.31, 0.48, 0.65) for s in (-1, 1))
    return (
        f'<g class="holly" transform="translate({x:g} {y:g}) rotate({turn:g})">'
        + _path(half(-1) + " L0,0 Z", HOLLY, 1.8)
        + _path(half(1) + " L0,0 Z", _shade(HOLLY, 0.25), 1.8)
        + _line(f"M0,0 L{0.96 * n:.1f},0 {veins}", 1.3, ' stroke-opacity=".8"', _tint(HOLLY, 0.5))
        + _highlight(f"M{0.16 * n:.1f},{-0.1 * n:.1f} Q{0.45 * n:.1f},{-0.2 * n:.1f} {0.74 * n:.1f},{-0.09 * n:.1f}", 3.4, 0.5)
        + "</g>"
    )


# --------------------------------------------------------------------------
# Christmas pudding
# --------------------------------------------------------------------------

_DOME = "M58,318 C42,196 96,92 200,92 C304,92 358,196 342,318 Q200,356 58,318 Z"
#: The brandy sauce poured over the crown, running down in drips of unlike lengths.
_SAUCE = (
    "M84,182 C100,122 146,90 200,90 C254,90 300,122 316,182 C320,204 322,222 312,226 C300,230 298,206 290,196 "
    "C282,188 276,206 274,232 C272,258 252,262 248,236 C246,212 240,202 230,204 C218,206 220,232 208,234 "
    "C194,236 198,206 184,206 C170,206 174,236 170,262 C166,286 146,284 146,258 C146,232 142,206 130,204 "
    "C118,202 120,222 110,232 C96,242 84,226 82,206 Z"
)
_CHERRIES: tuple[Spot, ...] = ((92, 268, 13), (206, 282, 14), (300, 262, 13), (126, 306, 10), (268, 312, 11))
_RAISINS: tuple[Spot, ...] = ((74, 300, 7), (110, 252, 6), (126, 280, 7), (150, 318, 7), (186, 254, 7), (182, 314, 8), (222, 322, 7), (238, 272, 7), (252, 294, 6), (280, 284, 7), (322, 288, 8), (306, 310, 7), (232, 250, 5), (322, 244, 6), (78, 240, 5))  # fmt: skip
_ZESTS = ((160, 298, 11, 20), (248, 258, 10, -35), (102, 290, 9, -20), (290, 296, 10, 30), (226, 302, 10, 70), (324, 268, 8, 60))


def pudding(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A steamed pudding turned out on a gilt-edged plate: a dark, moist dome of fruit with cherries
    and orange zest, brandy sauce running down it and a sprig of holly on its crown."""
    crumb = " ".join(f"M{66 + (i * 47) % 270},{206 + (i * 31) % 118} l{3 + i % 3},{(i % 5) - 2}" for i in range(70))
    berries = []
    for x, y in ((186, 84), (212, 82), (200, 100)):
        berries += [
            _ellipse(x, y, 13, 13, CHERRY, 1.6, ' class="berry"'),
            _dim(f"M{x + 12},{y} A12,12 0 0 1 {x - 4},{y + 11} Q{x + 6},{y + 6} {x + 12},{y} Z", 0.26),
            _highlight(f"M{x - 6},{y - 3} Q{x - 5},{y - 7} {x - 1},{y - 7}", 3, 0.85),
        ]
    return [
        _ball_light("pudding-light", 0.36, 0.5),
        _shadow(200, 352, 166),
        _ellipse(200, 326, 171, 31, "#e9ecee", LW_DETAIL),
        _ellipse(200, 322, 171, 31, "#ffffff", LW_DETAIL),
        f'<ellipse cx="200" cy="322" rx="163" ry="27" fill="none" stroke="{GOLD}" stroke-width="3"/>',
        _dim("M52,326 Q200,378 348,326 Q340,344 200,347 Q60,344 52,326 Z", 0.22),
        _path(_DOME, paint),
        _line(crumb, 2.2, ' stroke-opacity=".6"', _shade(fill.base, 0.45)),
        _line(crumb, 1.4, ' stroke-opacity=".4" transform="translate(5 6)"', _tint(fill.base, 0.45)),
        *[_lump(x, y, r, RAISIN, "raisin") for x, y, r in _RAISINS],
        *[_lump(x, y, r, CHERRY, "cherry") for x, y, r in _CHERRIES],
        *[_zest(*z) for z in _ZESTS],
        f'<path d="{_DOME}" fill="url(#pudding-light)"/>',
        _dim(_SAUCE, 0.3).replace("<path", '<path transform="translate(4 8)"'),
        _path(_SAUCE, CREAM, LW_DETAIL),
        f'<path d="{_SAUCE}" fill="url(#pudding-light)" fill-opacity=".45"/>',
        _dim("M312,226 C320,222 320,204 316,182 C300,122 254,90 230,92 C280,112 300,160 302,206 Q306,228 312,226 Z", 0.1),
        _highlight("M154,262 Q152,246 152,226 M256,238 L256,222 M90,210 Q92,176 112,148 M200,222 Q202,214 206,212", 5, 0.95),
        _highlight("M66,300 Q62,272 64,246 M328,232 Q332,250 333,272", 5, 0.4),
        _holly(192, 92, 92, 192),
        _holly(208, 92, 92, -14),
        _holly(200, 88, 58, -84),
        *berries,
        *(_panel(128, 282, 144, 48, label, 26) if label else []),
    ]


# --------------------------------------------------------------------------
# Panettone
# --------------------------------------------------------------------------

_CROWN = "M40,190 C22,150 34,96 78,62 C120,26 206,26 248,62 C292,96 304,150 286,190 Q163,226 40,190 Z"
_PAPER = "M44,178 Q163,212 282,178 L274,344 Q163,366 52,344 Z"
#: The cut face of the slice that leans against the loaf: its crust outside, its crumb in the middle.
_SLICE = "M226,350 L236,214 C232,170 262,146 300,146 C342,146 370,174 364,214 L366,350 Q296,366 226,350 Z"
_FACE = "M238,344 L246,220 C242,184 268,158 300,158 C334,158 360,184 354,218 L355,343 Q296,356 238,344 Z"


def panettone(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A tall panettone in its printed paper case: a domed, glossy crust scored with a cross, fruit
    breaking through it, and a slice before it that shows the yellow, airy crumb."""
    crumb = "#f6d98c"
    crown_fruit: tuple[Spot, ...] = ((84, 104, 8), (132, 70, 7), (214, 84, 8), (122, 136, 9), (252, 132, 8), (186, 150, 8), (66, 158, 8), (226, 168, 8))
    face_fruit: tuple[Spot, ...] = ((274, 196, 8), (322, 214, 9), (264, 248, 8), (300, 268, 9), (338, 284, 8), (262, 312, 9), (310, 326, 8))
    holes = (
        (292, 184, 6, 3), (316, 186, 4, 2.4), (340, 200, 4, 5), (256, 220, 4, 3), (290, 228, 7, 3.6), (342, 242, 5, 7), (318, 250, 6, 3), (276, 276, 5, 3),
        (322, 300, 7, 3.4), (286, 300, 4, 5), (256, 284, 3, 6), (288, 330, 6, 3), (338, 316, 4, 3), (306, 238, 3, 2), (268, 176, 3, 2), (340, 262, 3, 2),
    )  # fmt: skip
    pleats = " ".join(f"M{x},{184 + 15 * (1 - ((x - 163) / 119) ** 2):.0f} L{163 + (x - 163) * 0.93:.0f},{345 + 10 * (1 - ((x - 163) / 119) ** 2):.0f}" for x in range(52, 280, 11))
    return [
        _ball_light("panettone-light", 0.5, 0.42),
        _round("panettone-case", 0.3, 0.42),
        _shadow(196, 354, 168),
        _path(_CROWN, paint),
        f'<path d="{_CROWN}" fill="{_shade(fill.base, 0.45)}" fill-opacity=".22"/>',
        # the cross cut in the top before baking, burst open over the paler dough
        _path("M92,74 Q140,112 232,142 Q176,92 92,74 Z M232,62 Q160,84 98,142 Q176,124 232,62 Z", _tint(fill.base, 0.35), 1.6, "", _shade(fill.base, 0.5)),
        *[_lump(x, y, r, CRANBERRY, "cranberry") for x, y, r in crown_fruit],
        *[_zest(*z) for z in ((104, 88, 10, -30), (182, 56, 10, 15), (268, 160, 9, 60), (92, 134, 9, 40), (154, 172, 11, -10), (230, 112, 9, -50))],
        f'<path d="{_CROWN}" fill="url(#panettone-light)"/>',
        _highlight("M56,140 Q62,98 96,76", 8, 0.5),
        _dim("M40,182 Q163,218 286,182 L286,192 Q163,228 40,192 Z", 0.3),
        _path(_PAPER, CASE),
        _path("M45,214 Q163,246 280,214 L278,240 Q163,272 47,240 Z M49,300 Q163,324 276,300 L275,314 Q163,338 50,314 Z", GOLD, 1.4),
        *[_path(f"M{x},{y} l8,9 l-8,9 l-8,-9 Z", GOLD, 1.0) for x, y in ((72, 262), (104, 269), (136, 273), (168, 274), (200, 272))],
        _line(pleats, 1.3, ' stroke-opacity=".5"', _shade(CASE, 0.55)),
        _highlight(pleats, 1.0, 0.18, ' transform="translate(3 0)"'),
        f'<path d="{_PAPER}" fill="url(#panettone-case)"/>',
        # the slice, in its own strip of the case
        _dim("M214,350 L224,206 Q230,160 262,148 L240,200 L232,352 Z", 0.3),
        _path(_SLICE, paint, LW_DETAIL),
        _dim(_SLICE, 0.3),
        _path("M226,350 L231,262 L243,264 L238,344 Q296,356 355,343 L354,258 L365,256 L366,350 Q296,366 226,350 Z", CASE, 1.6),
        _path(_FACE, crumb, 1.4, "", _shade(fill.base, 0.35)),
        *[f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{_shade(crumb, 0.22)}"/>' for x, y, rx, ry in holes],
        *[f'<ellipse cx="{x + 1.5}" cy="{y + 2}" rx="{rx * 0.8:.1f}" ry="{ry * 0.6:.1f}" fill="#fff3cd"/>' for x, y, rx, ry in holes],
        *[_lump(x, y, r, CRANBERRY, "cranberry") for x, y, r in face_fruit],
        *[_zest(*z) for z in ((300, 206, 9, 30), (280, 226, 8, -40), (334, 228, 8, 70), (326, 268, 9, 10), (282, 290, 9, -20), (330, 334, 8, 20), (254, 264, 7, 80))],
        _dim("M355,343 L354,218 Q358,186 334,168 Q346,190 342,220 L342,346 Z", 0.1),
        _lit("M238,344 L246,220 Q244,190 262,172 Q256,196 257,222 L250,346 Z", 0.35),
        *(_panel(72, 246, 120, 44, label, 26) if label else []),
    ]
