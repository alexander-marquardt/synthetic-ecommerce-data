"""The textured pairs of a brogue and a running shoe (gen#1559).

:mod:`textured_looks` says which categories are drawn with them; every other ``shoe`` keeps
:mod:`kit_footwear`'s drawing. One shoe seen from its outer side is a low, wide strip, so a pair is
drawn, one shoe above the other, which fills at least half of the product area at every size sold
(``tests/test_textured_looks_1559_shoes_gifts.py``).

Each shoe is drawn on a strip of its own, :data:`WIDE` across with its toe to the right, and set on
the sheet by :func:`_pair`. Its sole carries ``class="sole"``, which :mod:`details` colors for a
named sole. That color is laid over the whole drawing, so the shoe in front never covers the sole
of the one behind.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_footwear_last import (
    FOAM,
    METAL,
    _crossings,
    _dark,
    _detail,
    _points,
    _trim,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The strip a shoe is drawn on: its width. It stands on 160.
WIDE = 360


def _spaced(d: str, step: float, dy: float = 0.0) -> str:
    """Dots along ``d``, ``step`` apart and lowered by ``dy``: punched holes along a seam."""
    out: list[tuple[float, float]] = []
    for x, y in _points(d):
        if not out or (x - out[-1][0]) ** 2 + (y - out[-1][1]) ** 2 >= step * step:
            out.append((x, y))
    return " ".join(f"M{x:.1f},{y + dy:.1f} h.1" for x, y in out)


def _pair(shoe: list[str], scale: float, tops: tuple[float, float]) -> list[str]:
    """``shoe`` twice: one behind, up and to the left, and one in front."""
    left, drawn = 200 - WIDE * scale / 2, "".join(shoe)
    return [
        f'<g transform="translate({left + dx:g} {top:g}) scale({scale:g})">{drawn}</g>'
        for dx, top in zip((-5, 5), tops, strict=True)
    ]


def _laced(eyelets: list[tuple[float, float]], reach: tuple[float, float], lace: str) -> list[str]:
    """Eyelets, and the bars of a flat lace that cross from each to the far side."""
    dx, dy = reach
    bars = " ".join(
        f"M{x:g},{y:g} Q{x + dx * 0.4:g},{y + dy * 1.1:g} {x + dx:g},{y + dy:g}" for x, y in eyelets
    )
    holes = "".join(
        f'<circle cx="{x:g}" cy="{y:g}" r="3.4" fill="{METAL}" stroke="#25303b" stroke-width="1"/>'
        for x, y in eyelets
    )
    return [
        _line(bars, 8),
        _line(bars, 5.4, "", lace),
        _line(bars, 1, ' stroke-opacity=".35" stroke-dasharray="1.5 2"'),
        holes,
    ]


def _bow(x: float, y: float, lace: str) -> list[str]:
    d = (
        f"M{x:g},{y:g} C{x - 20:g},{y - 22:g} {x - 40:g},{y - 4:g} {x:g},{y:g} "
        f"C{x + 14:g},{y - 26:g} {x + 38:g},{y - 12:g} {x:g},{y:g} "
        f"M{x:g},{y:g} Q{x - 12:g},{y + 10:g} {x - 14:g},{y + 26:g} M{x:g},{y:g} Q{x + 14:g},{y + 12:g} {x + 12:g},{y + 30:g}"
    )
    return [_line(d, 6.4), _line(d, 4, "", lace)]


# --------------------------------------------------------------------------
# Brogue
# --------------------------------------------------------------------------

_BROGUE = (
    "M22,34 C40,48 76,54 102,38 Q112,30 116,12 L136,6 C152,28 180,44 214,54 C256,62 304,66 332,90 "
    "C348,104 352,118 348,130 C300,136 220,138 170,134 C130,130 110,128 16,128 C6,100 10,62 22,34 Z"
)
_WING = "M238,59 C246,84 222,98 184,102 C152,106 128,114 112,129"
_BROGUE_TOE = (
    "M238,59 C246,84 222,98 184,102 C152,106 128,114 112,129 C130,130 150,133 170,134 "
    "C220,138 300,136 348,130 C352,118 348,104 332,90 C310,70 270,64 238,59 Z"
)
_COUNTER = "M13,72 C44,74 68,94 66,128"
_FACING = "M106,34 C108,58 128,76 158,82 C176,84 194,78 206,60"
_CAP = "M282,68 C270,88 272,114 286,135"
_WELT = (
    "M12,126 L106,127 C130,128 150,134 200,136 C260,138 310,134 350,127 Q362,128 356,138 "
    "C330,149 240,150 196,149 C156,148 136,142 106,141 L12,141 Z"
)


def _brogue(paint: str, fill: Fill, lace: str) -> list[str]:
    base = fill.base
    seam, holes = _detail(base), _tint(base, 0.65) if _dark(base) else _shade(base, 0.62)
    edge = "#3b2f27" if _dark(base) else "#6e4a30"
    medallion = " ".join(
        f"M{312 + 8 * dx:g},{104 + 7 * dy:g} h.1"
        for dx, dy in (
            (0, 0),
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (1, 1),
            (-1, -1),
            (1, -1),
            (-1, 1),
            (2, 0.4),
            (-2, -0.4),
        )
    )
    eyes = [(124.0, 34.0), (138.0, 46.0), (154.0, 56.0), (172.0, 63.0)]
    return [
        _path(
            "M22,34 C44,22 84,20 116,14 Q110,34 102,40 C76,54 40,48 22,34 Z", "#b08a62", LW_DETAIL
        ),
        _dim("M22,34 C44,26 84,26 114,20 Q110,34 102,40 C76,54 40,48 22,34 Z", 0.3),
        # the stacked heel, its layers and its rubber top piece
        _path("M12,139 L98,139 L94,160 L14,160 Z", _shade(edge, 0.15), 2.4),
        _line("M14,145 L97,145 M14,150 L96,150", 1, ' stroke-opacity=".6"', _tint(edge, 0.4)),
        _path("M14,154 L95,154 L94,160 L14,160 Z", "#24262a", 1),
        *_shaded(_BROGUE, paint, "leather-light"),
        # the wing and the counter are a second, darker layer, burnished at the toe
        _dim(_BROGUE_TOE, 0.1),
        _dim(
            f"{_CAP} C310,136 330,134 348,130 C352,118 348,104 332,90 C318,76 300,71 282,68 Z", 0.12
        ),
        _dim(f"{_COUNTER} L16,128 C8,108 8,88 13,72 Z", 0.12),
        # creases where the foot bends, and the shade over the welt
        _dim("M212,66 Q208,84 190,96 Q214,88 220,64 Z", 0.2),
        _dim("M196,72 Q192,84 178,94 Q198,88 203,72 Z", 0.16),
        _dim(
            "M16,128 C110,128 130,130 170,134 C220,138 300,136 348,130 L350,120 C300,127 220,128 170,124 C130,120 110,118 13,118 Z",
            0.18,
        ),
        *[_line(d, 2.2, "", seam) for d in (_WING, _COUNTER, _FACING, _CAP)],
        *[
            _line(d, 1, ' stroke-dasharray="3 2.4" transform="translate(-4 -3)"', seam)
            for d in (_WING, _FACING)
        ],
        _line(
            " ".join([_spaced(_WING, 7, 6), _spaced(_COUNTER, 7, 6), _spaced(_CAP, 7, 1)]),
            3.2,
            "",
            holes,
        ),
        _line(medallion, 3.4, "", holes),
        # the polish: along the toe, the quarter and the back of the heel
        _highlight("M252,72 C286,74 312,82 330,100", 7, 0.42),
        _highlight("M262,82 C286,84 302,88 312,94", 3, 0.3),
        _highlight("M74,64 C82,82 100,96 124,100", 6, 0.26),
        _highlight("M24,48 C16,70 17,88 22,106", 4, 0.34),
        # the tongue, the laces and their bow
        _path(
            "M104,36 Q112,28 116,12 L136,6 Q142,14 148,21 L126,38 Z", _trim(base, 0.12), LW_DETAIL
        ),
        *_laced(eyes, (13, -17), lace),
        *_bow(131, 18, lace),
        _path(_WELT, edge, 2.4, ' class="sole"'),
        _line(
            "M16,131 L106,132 C130,133 150,139 200,141 C260,143 310,139 350,132",
            1.4,
            ' stroke-dasharray="4 3"',
            _tint(edge, 0.55),
        ),
    ]


def leather(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "brogue",
    material: str = "leather",
    closure: str = "Lace-Up",
    lace: str = "",
) -> list[str]:
    """A pair of wing-tip brogues in polished leather: punched seams, a toe medallion, waxed laces,
    a stitched welt and a stacked heel."""
    laces = lace or ("#e8e2d6" if _dark(fill.base) else "#3b2f27")
    return [
        _light("leather-light", 0.3, 0.34),
        _shadow(200, 353, 150),
        *_pair(_brogue(paint, fill, laces), 0.96, (39, 200)),
    ]


# --------------------------------------------------------------------------
# Running shoe
# --------------------------------------------------------------------------

_RUNNER = (
    "M30,116 C16,92 12,62 22,28 Q28,14 42,20 C58,38 88,44 108,32 Q118,20 122,4 L144,0 "
    "C158,26 190,42 222,54 C266,64 318,74 344,102 Q354,114 352,128 C300,136 220,132 150,126 Z"
)
_MIDSOLE = (
    "M14,108 Q22,102 34,108 C90,116 150,122 210,126 C270,130 320,128 352,116 Q364,116 358,128 "
    "C344,138 326,145 300,146 L9,142 Q6,116 14,108 Z"
)
_OUTSOLE = (
    "M9,142 L300,146 C326,145 344,138 356,128 C350,148 326,160 296,160 L30,160 Q12,160 9,142 Z"
)
_TOE_GUARD = "M352,128 C354,114 344,100 328,90 C312,92 296,106 292,132 C314,132 334,131 352,128 Z"
_HEEL_CUP = "M30,116 C17,94 13,70 17,46 C38,54 64,78 74,121 Z"
_STAY = "M116,30 C134,54 168,70 214,78 L230,57 C196,46 160,30 144,2 L124,6 Q120,20 116,30 Z"
_SWEEP = "M84,120 C120,110 160,96 186,68 L210,76 C188,106 156,122 122,125 Z"


@functools.cache
def _mesh() -> str:
    """The holes of the knitted mesh: staggered dots over the upper, clear of its edge."""
    dots = []
    for row, y in enumerate(range(18, 128, 7)):
        ys = _crossings(_RUNNER, y, 1)
        lo, hi = min(ys) + 6, max(ys) - 7
        for x in range(int(lo) + 4 * (row % 2), int(hi), 8):
            over = _crossings(_RUNNER, x, 0)
            if over and min(over) + 6 < y < max(over) - 5:
                dots.append(f"M{x},{y} h.1")
    return " ".join(dots)


def _runner(paint: str, fill: Fill, lace: str) -> list[str]:
    base = fill.base
    dark = _dark(base)
    hole = _tint(base, 0.32) if dark else _shade(base, 0.34)
    flash = _tint(base, 0.72) if dark else _shade(base, 0.45)
    eyes = [(134.0, 40.0), (150.0, 52.0), (168.0, 61.0), (188.0, 68.0), (208.0, 72.0)]
    tread = " ".join(f"M{x},159 L{x + 7},150" for x in range(24, 300, 16))
    return [
        # the padded collar's far side
        _path("M24,26 C46,8 88,8 122,6 Q118,22 108,33 C88,45 58,39 42,20 Z", "#d9d5cc", LW_DETAIL),
        _dim("M28,24 C50,14 88,14 120,12 Q117,22 108,33 C88,45 58,39 42,20 Z", 0.28),
        *_shaded(_RUNNER, paint, "mesh-light"),
        _line(_mesh(), 3, ' stroke-opacity=".75"', hole),
        # folds of the mesh over the ball of the foot
        _dim("M250,66 Q246,92 226,112 Q252,98 260,68 Z", 0.13),
        _dim("M272,70 Q270,92 254,112 Q276,98 282,73 Z", 0.1),
        _highlight("M236,68 C268,74 300,82 318,94", 7, 0.3),
        # the welded overlays: toe guard, heel cup, flash and eyestay
        *_shaded(_TOE_GUARD, _trim(base, 0.2), "mesh-light", 1.6),
        *_shaded(_HEEL_CUP, _trim(base, 0.3), "mesh-light", 1.6),
        _highlight("M24,60 C24,80 30,96 38,108", 4, 0.4),
        _path(_SWEEP, flash, 1.6),
        _lit("M96,118 C128,108 164,94 188,70 L194,72 C172,98 136,114 104,121 Z", 0.35),
        _path(_STAY, _trim(base, 0.14), 1.6),
        _line("M122,31 C140,52 172,65 212,73", 1, ' stroke-dasharray="3 2.4"', _detail(base)),
        # the tongue over the laces' top, the collar's rolled edge, the pull tab
        _path("M118,14 L122,-2 Q134,-8 146,-2 L150,10 L128,22 Z", _trim(base, 0.24), LW_DETAIL),
        _line(
            "M42,20 C58,38 88,44 108,32",
            6,
            "",
            _shade(base, 0.35) if not dark else _tint(base, 0.18),
        ),
        _path("M18,34 L16,10 Q24,2 32,10 L32,30 Z", "#e25b2a", LW_DETAIL),
        *_laced(eyes, (15, -19), lace),
        *_bow(142, 14, lace),
        _dim(
            "M30,116 L150,126 C220,132 300,136 352,128 L352,120 C300,127 220,123 150,117 L26,106 Z",
            0.16,
        ),
        # the foam midsole, its cushion unit and the rubber under it
        _path(_MIDSOLE, FOAM, 2.4, ' class="sole"'),
        _path(
            "M20,122 Q22,114 34,116 L96,122 Q106,124 104,134 Q102,142 92,142 L30,141 Q18,138 20,122 Z",
            "#cfe0ee",
            1.6,
        ),
        _line(
            " ".join(f"M{x},{119 + (x - 32) * 0.08:.1f} L{x},140" for x in range(32, 100, 10)),
            2.4,
            "",
            "#8fb0cc",
        ),
        _line("M116,130 C180,140 270,142 340,130", 1.6, ' stroke-opacity=".55"'),
        _highlight("M120,126 C190,133 270,136 338,126", 2.4, 0.8),
        _path(_OUTSOLE, "#3b3d44", LW_DETAIL),
        _line(tread, 1.8, "", "#7a7d86"),
    ]


def mesh(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "running",
    material: str = "mesh",
    closure: str = "Lace-Up",
    lace: str = "",
) -> list[str]:
    """A pair of running shoes: a knitted mesh upper under welded overlays, on a foam midsole with a
    cushion unit in its heel."""
    laces = lace or ("#ffffff" if _dark(fill.base) else "#f1efe8")
    return [
        _light("mesh-light", 0.3, 0.3),
        _shadow(200, 353, 150),
        *_pair(_runner(paint, fill, laces), 0.93, (45, 205)),
    ]


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"leather": leather, "mesh": mesh}
