"""The textured drawings of a lipstick and a paper gift bag (gen#1559).

:mod:`textured_looks` says which categories are drawn with them; the shapes' other types keep the
plain drawings of :mod:`kit_home` and :mod:`kit_round4`. Each fills at least half of the product
area at every size sold (``tests/test_textured_looks_1559_shoes_gifts.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_home as home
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
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded


def _round(gid: str, lit: float, dark: float) -> str:
    """The gradient ``gid`` of an upright cylinder: a band of light at its left, shade at its right."""
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000000" stop-opacity="{dark * 0.6:g}"/>'
        f'<stop offset=".24" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".5" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient>'
    )


def _rect(x: float, y: float, w: float, h: float) -> str:
    return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"


# --------------------------------------------------------------------------
# Lipstick
# --------------------------------------------------------------------------


def _case(shape: str, x: float, top: float, width: float, foot: float, color: str) -> list[str]:
    """``kit_home``'s case, lit as the round (or, ``square``, the flat-sided) metal it is."""
    drawn = home._lipstick_case(shape, x, top, width, foot, color)
    outline = drawn[0].split(' d="')[1].split('"')[0]
    return [
        drawn[0],
        f'<path d="{outline}" fill="url(#case-light)"/>',
        *drawn[1:],
        _highlight(
            f"M{x + width * 0.2:g},{top + 30:g} L{x + width * 0.2:g},{foot - 14:g}", 5, 0.45
        ),
    ]


def satin(
    paint: str,
    fill: Fill,
    label: str | None,
    case: str = "slim",
    case_color: str | None = None,
    collar: str = home.GOLD,
    bullet: str = "slant",
    emblem: str = "none",
    finish: str = "satin",
) -> list[str]:
    """An open lipstick between the carton it is sold in and its cap. The case, collar, bullet,
    emblem and finish are its line's, as in ``kit_home.lipstick``."""
    color = case_color or fill.accent
    opacity, gloss, shade = home.LIPSTICK_FINISHES[finish]
    outline = home.LIPSTICK_BULLETS[bullet]
    card = _tint(color, 0.74)
    stick = [
        _path(outline, paint, 1.6, f' fill-opacity="{opacity:g}"' if opacity < 1 else ""),
        f'<path d="{outline}" fill="url(#bullet-light)"/>',
        *([_highlight(*gloss)] if gloss else []),
        *([_line(shade, 7, ' stroke-opacity=".28"', "#000000")] if shade else []),
    ]
    return [
        _round("case-light", 0.42, 0.42),
        _round("bullet-light", 0.2, 0.3),
        _light("card-light", 0.45, 0.2),
        _shadow(200, 353, 150),
        # the carton: its lid's side, its foil bands and a window of the shade
        _path("M46,72 L58,54 L148,54 L160,72 Z", _shade(card, 0.14), LW_DETAIL),
        *_shaded(_rect(46, 72, 114, 280), card, "card-light"),
        _path(_rect(46, 96, 114, 9), collar, LW_DETAIL),
        _path(_rect(46, 326, 114, 9), collar, LW_DETAIL),
        _path(_rect(62, 124, 50, 74), paint, LW_DETAIL),
        _lit("M64,126 L84,126 L64,172 Z", 0.4),
        _line("M62,216 L112,216 M62,228 L98,228", 2.4, ' stroke-opacity=".5"', _shade(color, 0.2)),
        *home._lipstick_emblem(emblem, 88, 280, collar),
        _dim("M132,352 L132,146 Q146,136 160,140 L160,352 Z", 0.12),
        # the open lipstick: the bullet, its sleeve, the collar and the base
        f'<g transform="translate(-164 -58) scale(1.5)">{"".join(stick)}</g>',
        *_shaded(_rect(158, 172, 80, 58), home.METAL, "case-light", 2),
        _line("M158,182 L238,182 M158,188 L238,188", 1, ' stroke-opacity=".45"'),
        *_case(case, 150, 242, 96, 352, color),
        *_shaded(_rect(148, 224, 100, 20), collar, "case-light", 2),
        *home._lipstick_emblem(emblem, 198, 298, collar),
        # its cap
        *_case(case, 262, 150, 86, 334, color),
        *_shaded(_rect(262 - 6, 332, 98, 20), collar, "case-light", 2),
        *home._lipstick_emblem(emblem, 305, 240, collar),
    ]


# --------------------------------------------------------------------------
# Gift bag
# --------------------------------------------------------------------------


def _rope(d: str, color: str) -> list[str]:
    """A twisted paper cord along ``d``."""
    return [
        _line(d, 9),
        _line(d, 6.4, "", color),
        _line(d, 6.4, ' stroke-opacity=".3" stroke-dasharray="2 5"', "#000000"),
        _highlight(d, 1.6, 0.4),
    ]


def paper(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A paper carrier: twisted cord handles through eyelets, a turned top, a creased gusset and a
    folded foot; ``label`` goes on its tag, and a bag with none has no tag."""
    cord = _shade(fill.accent, 0.1)
    front = _rect(72, 122, 236, 232)
    tag = []
    if label:
        tag = [_line("M242,133 L236,228", 1.4), *_panel(134, 226, 112, 56, label, 26, rx=10)]
    side = "M308,122 L350,104 L350,332 L308,354 Z"
    return [
        _light("paper-light", 0.34, 0.24),
        _shadow(212, 353, 142),
        # the far handle, then the mouth of the bag over its foot
        *_rope("M160,112 C158,30 262,30 260,110", _shade(cord, 0.2)),
        _path("M72,122 L116,104 L350,104 L308,122 Z", _shade(fill.base, 0.42)),
        _path(side, paint),
        _dim(side, 0.3),
        # the gusset's fold
        _dim("M308,122 L330,113 L326,308 L308,354 Z", 0.16),
        _line("M330,113 L326,308 M326,308 L308,354 M326,308 L350,332", 1.4, ' stroke-opacity=".6"'),
        *_shaded(front, paint, "paper-light"),
        # the turned top, the folded foot, and the creases the flat bag was packed with
        _lit(_rect(73, 123, 234, 20), 0.22),
        _line("M72,144 L308,144", 1.2, ' stroke-opacity=".5"'),
        _dim(_rect(73, 318, 234, 35), 0.1),
        _line("M72,318 L308,318", 1.2, ' stroke-opacity=".45"'),
        _dim("M73,318 L112,353 L73,353 Z", 0.1),
        _dim("M307,318 L268,353 L307,353 Z", 0.1),
        _dim("M250,144 Q262,230 246,318 Q270,230 262,144 Z", 0.1),
        _lit("M100,144 Q110,226 98,318 L88,318 Q98,226 90,144 Z", 0.3),
        _highlight("M80,150 L80,312", 4, 0.5),
        *[
            f'<circle cx="{x}" cy="133" r="6" fill="{home.METAL}" stroke="#25303b" stroke-width="{LW_DETAIL}"/>'
            for x in (138, 242)
        ],
        *_rope("M138,133 C134,34 246,34 242,133", cord),
        *tag,
    ]


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"satin": satin, "paper": paper}
