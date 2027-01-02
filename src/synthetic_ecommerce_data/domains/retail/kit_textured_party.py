"""The textured drawings of a balloon, a length of bunting and a sheet of stickers (gen#1194).

:mod:`kit_party` registers the first two and ``type_specs/stickers.py`` the third; they say what
each param draws. A balloon is a taut round skin with the finish it states, bunting hangs in four
swags of large flags that overlap as they do when it is strung up, and the stickers are glossy
die-cuts on their backing sheet. Each fills at least half of the product area at every pack and
length sold (``tests/test_textured_gifts_party_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_presents import (
    _ball,
    _heart,
    _lit_ell,
    _star,
)

#: A balloon's ribbon and a bunting's cord.
CORD = "#8a8f98"
#: A foil balloon's filling tab and a clear balloon's skin.
SILVER = "#d9dde3"
CLEAR = "#e6eef5"

# --------------------------------------------------------------------------
# Balloon
# --------------------------------------------------------------------------

_SKIN = "M200,22 C284,22 326,84 322,150 C318,216 250,262 213,296 L187,296 C150,262 82,216 78,150 C74,84 116,22 200,22 Z"
_KNOT = "M188,294 L212,294 L207,306 L222,322 Q200,331 178,322 L193,306 Z"
#: finish -> the strength of its light, and of its shade at the far edge.
SHEEN = {"matte": (0.3, 0.34), "pearl": (0.6, 0.3), "metallic": (0.8, 0.48), "clear": (0.7, 0.2)}
#: How many pieces of confetti a clear balloon holds.
CONFETTI = 46


def _confetti(paint: str, tint: str) -> list[str]:
    """Round paper confetti clinging to the inside of a clear balloon, thicker toward its foot."""
    out = []
    for i in range(CONFETTI):
        turn, far = i * 2.39996, math.sqrt((i + 0.5) / CONFETTI)
        x, y = 200 + 100 * far * math.cos(turn), 158 + 104 * far * math.sin(turn)
        r = 5.5 + i % 4 + (2 if y > 180 else 0)
        out.append(_ell(x, y, r, r * (0.7 + 0.1 * (i % 4)), tint if i % 3 == 0 else paint, 1))
    return out


def _foil(paint: str, fill: Fill) -> list[str]:
    """A round foil balloon: a crimped seal round two mirror-bright faces, puckered at the seam."""
    turns = [math.radians(a) for a in range(0, 360, 12)]
    seal = "M" + " L".join(
        f"{200 + r * math.cos(t):.1f},{160 + r * math.sin(t):.1f}"
        for a in range(0, 360, 6)
        for t, r in ((math.radians(a), 136 if a % 12 else 131),)
    )
    puckers = " ".join(
        f"M{200 + 119 * math.cos(t):.1f},{160 + 119 * math.sin(t):.1f} L{200 + r * math.cos(t):.1f},{160 + r * math.sin(t):.1f}"
        for i, t in enumerate(turns)
        for r in (96 if i % 2 else 106,)
    )
    return [
        _path("M186,288 L214,288 L210,326 L190,326 Z", SILVER, 2.4),
        _line("M194,300 L206,300 M194,308 L206,308", 1.2),
        *_shaded(f"{seal} Z", paint, "balloon-seal"),
        *_lit_ell(200, 160, 119, 119, paint, "balloon-ball", 2),
        _line(puckers, 2, ' stroke-opacity=".4"', _shade(fill.base, 0.5)),
        # the room mirrored in the foil: a bright window, a dark floor and a rim of light
        _lit("M116,120 Q136,74 184,60 Q168,86 160,122 Q138,130 114,150 Q112,134 116,120 Z", 0.6),
        _lit("M196,58 Q216,56 232,62 Q212,82 204,112 Q190,112 176,118 Q180,82 196,58 Z", 0.4),
        _dim("M112,196 Q160,176 204,196 Q250,214 300,186 Q282,250 214,266 Q138,262 112,196 Z", 0.16),
        _highlight("M222,262 Q276,244 294,194", 6, 0.5),
    ]  # fmt: skip


def balloon(
    paint: str,
    fill: Fill,
    label: str | None,
    style: str = "latex",
    finish: str = "matte",
) -> list[str]:
    """A blown-up balloon on its ribbon: ``latex`` with a rolled knot, a round ``foil`` one with a
    crimped seal and a filling tab, or a clear one of ``confetti``. ``finish`` sets its sheen."""
    lit, dark = SHEEN.get(finish, SHEEN["matte"])
    ribbon = "M200,312 Q190,320 200,326 Q210,332 199,338"
    out = [
        _ball("balloon-ball", lit, dark),
        _light("balloon-seal", 0.4, 0.4),
        _line(ribbon, 5),
        _line(ribbon, 2.6, "", CORD),
    ]
    if style == "foil":
        return _label([*out, *_foil(paint, fill)], label)
    confetti = style == "confetti"
    skin = CLEAR if confetti else paint
    out += [
        *_shaded(_KNOT, skin, "balloon-seal", 2.4),
        *([_path(_SKIN, skin), *_confetti(paint, _tint(fill.base, 0.45)), f'<path d="{_SKIN}" fill="url(#balloon-ball)"/>'] if confetti else _shaded(_SKIN, paint, "balloon-ball")),
        # the skin gathers into the neck, and light comes back off the floor at the far edge
        _line("M194,294 Q188,280 176,268 M200,294 L200,274 M206,294 Q212,280 224,268", 1.6, ' stroke-opacity=".45"', _shade(fill.base, 0.5)),
        _highlight("M248,254 Q304,206 308,146", 5, 0.12 if finish == "matte" else 0.32),
    ]  # fmt: skip
    if finish == "matte":  # a soft glow, no gloss
        out.append(_highlight("M116,122 Q124,76 164,52", 20, 0.14))
    else:
        out += [
            _lit("M108,126 Q112,72 160,48 Q170,48 166,58 Q134,80 126,128 Q124,140 114,140 Q107,138 108,126 Z", 0.62),
            _ell(116, 162, 6, 10, "#ffffff", 0, ' fill-opacity=".5"'),
        ]  # fmt: skip
    if finish == "pearl":  # nacre: broad soft light down the shaded side
        out.append(_highlight("M286,92 Q306,170 246,236", 26, 0.13))
    return _label(out, label)


# --------------------------------------------------------------------------
# Bunting
# --------------------------------------------------------------------------

#: A flag's width and height, how far apart two flags hang, and each swag's height at its ends.
_FLAG_W, _FLAG_H, _PITCH = 60.0, 106.0, 62.0
_SWAGS = (22.0, 91.0, 160.0, 229.0)
#: The flags of one swag; every second swag hangs half a flag further along.
_FLAGS = 5
_SAG = 22.0


def _cord_y(x: float, top: float) -> float:
    """The height of a swag's cord at ``x``."""
    return top + _SAG * (1 - ((x - 200) / 172) ** 2)


def _flag(x0: float, x1: float, top: float, flag: str) -> str:
    """The outline of a flag from ``x0`` to ``x1`` on the cord of the swag at ``top``."""
    y0, y1 = _cord_y(x0, top), _cord_y(x1, top)
    mid, low = (x0 + x1) / 2, (y0 + y1) / 2 + _FLAG_H
    head = f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}"
    if flag == "square":
        return f"{head} L{x1 - 1:.1f},{low - 8:.1f} Q{mid:.1f},{low - 4:.1f} {x0 + 1:.1f},{low - 8:.1f} Z"  # fmt: skip
    if flag == "scalloped":
        return f"{head} L{x1:.1f},{low - 46:.1f} C{x1:.1f},{low + 14:.1f} {x0:.1f},{low + 14:.1f} {x0:.1f},{low - 46:.1f} Z"  # fmt: skip
    return f"{head} L{mid:.1f},{low:.1f} Z"


def _cloth(x0: float, x1: float, top: float, flag: str, material: str, color: str) -> list[str]:
    """What the material shows on one flag: paper's folded head and crease, fabric's stitched hem
    and soft folds, or felt's thick edge and blanket stitch."""
    y0, y1 = _cord_y(x0, top), _cord_y(x1, top)
    mid, y = (x0 + x1) / 2, (y0 + y1) / 2
    seam = _shade(color, 0.42)
    lean = _FLAG_W / 2 / _FLAG_H if flag == "pennant" else 0.0  # how fast its sides close in
    head = f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}"
    if material == "paper":
        return [
            _dim(f"{head} L{x1 - 5:.1f},{y1 + 13:.1f} L{x0 + 5:.1f},{y0 + 13:.1f} Z", 0.14),
            _line(f"M{x0 + 5:.1f},{y0 + 13:.1f} L{x1 - 5:.1f},{y1 + 13:.1f}", 1.2, ' stroke-opacity=".5"', seam),
            _lit(f"M{mid:.1f},{y + 14:.1f} L{x0 + 8:.1f},{y0 + 14:.1f} L{mid:.1f},{y + _FLAG_H - 14:.1f} Z", 0.2),
        ]  # fmt: skip
    if material == "fabric":
        return [
            _line(f"M{x0 + 7:.1f},{y0 + 9:.1f} L{x1 - 7:.1f},{y1 + 9:.1f}", 1.8, ' stroke-dasharray="5 3"', seam),
            _line(" ".join(f"M{x0 + 4 + d * lean:.1f},{y + d:.1f} L{x1 - 4 - d * lean:.1f},{y + d:.1f}" for d in range(16, 80, 5)), 0.8, ' stroke-opacity=".28"', seam),
            _dim(f"M{mid + 3:.1f},{y + 11:.1f} Q{mid + 9:.1f},{y + 44:.1f} {mid + 1:.1f},{y + 84:.1f} Q{mid + 18:.1f},{y + 46:.1f} {mid + 14:.1f},{y + 11:.1f} Z", 0.14),
            _lit(f"M{mid - 13:.1f},{y + 11:.1f} Q{mid - 8:.1f},{y + 40:.1f} {mid - 4:.1f},{y + 72:.1f} Q{mid - 13:.1f},{y + 44:.1f} {mid - 19:.1f},{y + 11:.1f} Z", 0.4),
        ]  # fmt: skip
    ticks = " ".join(f"M{x0 + t:.1f},{_cord_y(x0 + t, top) + 2:.1f} l0,10" for t in range(7, int(_FLAG_W), 8))  # fmt: skip
    fibers = " ".join(
        f"M{x0 + 14 + (i * 23) % 26:.1f},{y + 22 + (i * 17) % 40:.1f} q3,{-3 + i % 5} 7,{i % 3}"
        for i in range(12)
    )
    return [
        _line(f"{ticks} M{x0 + 5:.1f},{y0 + 12:.1f} L{x1 - 5:.1f},{y1 + 12:.1f}", 2, "", _tint(color, 0.7)),
        _line(fibers, 1.4, ' stroke-opacity=".4"', seam),
        _dim(_flag(x0, x1, top, flag), 0.05),
    ]  # fmt: skip


def bunting(
    paint: str,
    fill: Fill,
    label: str | None,
    flag: str = "pennant",
    material: str = "paper",
) -> list[str]:
    """Bunting strung in four swags, every second flag a tint of the color; each swag hangs before
    the one below it, whose flags show between its own."""
    out = [_light("flag-light", 0.3, 0.24), _shadow(200, 354, 150)]
    tint = _tint(fill.base, 0.5)
    for row in reversed(range(len(_SWAGS))):
        top = _SWAGS[row]
        first = 200 - _FLAGS * _PITCH / 2 + (_PITCH / 4 if row % 2 else -_PITCH / 4)
        for i in range(_FLAGS):
            x0 = first + i * _PITCH + 1
            x1 = x0 + _FLAG_W
            even = (i + row // 2) % 2 == 0
            outline = _flag(x0, x1, top, flag)
            if row < len(_SWAGS) - 1:  # its shadow on the flags behind
                out.append(f'<g transform="translate(4 6)">{_dim(outline, 0.18)}</g>')
            out += _shaded(
                outline, paint if even else tint, "flag-light", 4 if material == "felt" else 2.6
            )
            out += _cloth(x0, x1, top, flag, material, fill.base if even else tint)
        cord = f"M24,{top - 8:g} Q30,{top - 2:g} 36,{_cord_y(36, top):.1f} Q200,{top + 2 * _SAG - 1:.1f} 364,{_cord_y(364, top):.1f} Q370,{top - 2:g} 376,{top - 8:g}"
        out += [
            _line(cord, 6),
            _line(cord, 3.6, "", "#e9e2d0"),
            _line(cord, 3.6, ' stroke-dasharray="2 4" stroke-opacity=".5"', CORD),
        ]
    return _label(out, label)  # fmt: skip


# --------------------------------------------------------------------------
# Stickers
# --------------------------------------------------------------------------

_YELLOW, _ROSE, _LEAF, _SKY = "#f2c230", "#e8607a", "#5f9a4a", "#6db3dc"
_CUT = "#c9c6bd"
_PAGE = "M68,30 L332,30 L332,296 L272,354 L68,354 Z"


def _die_cut(d: str, color: str) -> list[str]:
    """A glossy sticker: the white border it is cut with, its shadow on the sheet, its color."""
    cast = _line(d, 13, ' stroke-opacity=".16"', "#000000")
    return [
        f'<g transform="translate(3 4)">{cast}</g>',
        _path(d, _CUT, 14, "", _CUT),
        _path(d, "#ffffff", 11.6, "", "#ffffff"),
        *_shaded(d, color, "sticker-gloss", 2),
    ]


def _circle(cx: float, cy: float, r: float) -> str:
    return f"M{cx - r:g},{cy:g} A{r:g},{r:g} 0 1 1 {cx + r:g},{cy:g} A{r:g},{r:g} 0 1 1 {cx - r:g},{cy:g} Z"


def sticker_sheet(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Sheets of glossy die-cut stickers, the top one's corner peeling: a big round smile in the
    row's color, a star, a heart, a leaf, a cloud and dots, each inside its white cut line."""
    del label
    leaf = "M222,282 C212,232 240,208 282,204 C284,246 266,278 222,282 Z"
    cloud = "M224,186 C206,186 204,162 222,160 C222,138 252,132 260,150 C274,140 292,150 288,164 C306,166 304,186 288,186 Z"
    return [
        _light("sheet-light", 0.4, 0.14),
        _ball("sticker-gloss", 0.5, 0.26),
        _shadow(204, 356, 142),
        # the pack's other sheets, under the top one
        _path("M92,44 L344,40 L348,350 L96,356 Z", _shade(PAPER, 0.1), 2),
        _path("M80,38 L338,36 L340,350 L82,356 Z", _shade(PAPER, 0.04), 2),
        *_shaded(_PAGE, "#ffffff", "sheet-light"),
        *_die_cut(_circle(146, 116, 54), paint),
        *[_ell(x, 104, 6, 9, INK, 0) for x in (128, 164)],
        _line("M118,128 Q146,162 174,128", 5),
        *_die_cut(_star(266, 90, 40), _YELLOW),
        *_die_cut(cloud, _SKY),
        *_die_cut(_heart(136, 236, 40), _ROSE),
        *_die_cut(leaf, _LEAF),
        _line("M226,278 Q250,248 276,210 M242,258 L240,238 M252,246 L270,246", 2, "", _shade(_LEAF, 0.4)),
        *_die_cut(_circle(96, 316, 13), paint),
        *_die_cut(_circle(142, 320, 13), _YELLOW),
        *_die_cut(_circle(188, 316, 13), _ROSE),
        # the light on each gloss face
        _highlight("M106,102 Q112,82 130,74 M104,222 Q106,208 118,208 M248,84 L258,68 M230,166 Q234,152 246,152", 5, 0.75),
        # the peeling corner, its shadow and its silicone back
        _dim("M332,284 L262,354 L272,354 L332,296 Z", 0.2),
        *_shaded("M332,296 L272,354 Q276,318 268,298 Q304,306 332,296 Z", "#dfe6ea", "sheet-light", 2.4),
    ]  # fmt: skip
