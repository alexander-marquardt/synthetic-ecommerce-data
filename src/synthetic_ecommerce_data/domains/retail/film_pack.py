"""A soft film pack and the absorbent pad on its front, lit and shaded (gen#1547, slice 2).

``kit_health_feminine`` and ``kit_health_care`` draw their packs with it: :func:`pack` is the
glossy film with its crimped seal, its folds and its ground shadow, :func:`pad` the soft
quilted pad, :func:`drops` the absorbency steps and :func:`moon` the overnight mark. The light
comes from the upper left, as :data:`ground_shadow.LIGHT`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_beauty import _box
from synthetic_ecommerce_data.domains.retail.kit_household import _shadow

#: The white of a pad's cotton, the cool grey of its shade, the blue of a drop, a moon's yellow.
COTTON = "#fbfbf9"
COOL = "#5b6478"
DROP = "#5aa3d8"
MOON = "#f2d36b"
#: The light on film (across a pack, then down it) and on cotton. Bare, not in a ``<defs>``, as
#: ``kit_household._LIT_DEFS``.
DEFS = (
    '<linearGradient id="film-across" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".26"/>'
    '<stop offset=".07" stop-color="#ffffff" stop-opacity=".12"/>'
    '<stop offset=".17" stop-color="#ffffff" stop-opacity=".42"/>'
    '<stop offset=".34" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset=".78" stop-color="#000000" stop-opacity=".06"/>'
    '<stop offset=".92" stop-color="#ffffff" stop-opacity=".16"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
    '<linearGradient id="film-down" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".3"/>'
    '<stop offset=".2" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".72" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></linearGradient>'
    '<radialGradient id="film-cotton" cx=".42" cy=".4" r=".68">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".9"/>'
    '<stop offset=".6" stop-color="#ffffff" stop-opacity=".1"/>'
    '<stop offset="1" stop-color="#5b6478" stop-opacity=".42"/></radialGradient>'
)
#: A filled pack's outline: film pulled in between the pads it holds.
BODY = (
    "M80,84 Q200,77 320,84 Q331,86 332,98 Q326,150 333,214 Q330,270 337,322 Q338,346 312,350 "
    "Q200,357 88,350 Q62,346 63,322 Q70,270 67,214 Q74,150 68,98 Q69,86 80,84 Z"
)
#: The creases the film gathers in: from the seal, and at the corners where it is tucked under.
FOLDS = (
    "M112,86 Q118,98 110,112",
    "M150,84 Q148,92 153,101",
    "M252,84 Q256,92 250,102",
    "M290,86 Q284,100 294,116",
    "M69,120 Q80,128 77,146",
    "M331,176 Q318,186 322,206",
    "M66,300 Q88,304 98,350",
    "M334,296 Q312,304 302,350",
    "M128,352 Q126,344 131,338",
    "M270,352 Q274,344 268,338",
)
#: A pad's outline and the channel pressed into its top, both an hourglass.
PAD = (
    "M150,120 Q200,104 250,120 Q262,180 246,226 Q262,272 250,318 Q200,334 150,318 "
    "Q138,272 154,226 Q138,180 150,120 Z"
)
CHANNEL = (
    "M178,150 Q200,142 222,150 Q230,190 220,226 Q230,262 222,302 Q200,310 178,302 "
    "Q170,262 180,226 Q170,190 178,150 Z"
)


def wash(d: str, light: str) -> str:
    """The light ``light`` of :data:`DEFS` laid over the face ``d``."""
    return f'<path d="{d}" fill="url(#{light})" stroke="none"/>'


def cast(d: str, dx: float = 5, dy: float = 7) -> str:
    """The shadow the piece ``d`` casts on the pack behind it."""
    return (
        f'<path class="cast" transform="translate({dx:g} {dy:g})" d="{d}" fill="#000000" '
        'fill-opacity=".24" stroke="none"/>'
    )


def folds(creases: tuple[str, ...]) -> list[str]:
    """Creases in film: each a dark valley with the light on the ridge beside it."""
    d = " ".join(creases)
    return [
        f'<g class="folds" transform="translate(2.4 1)">{_highlight(d, 2.6, 0.6)}</g>',
        _line(d, 1.8, ' stroke-opacity=".5"'),
    ]


def pack(paint: str, fill: Fill) -> list[str]:
    """A filled film pack on its ground shadow: its crimped seal, its body and its folds."""
    teeth = " ".join(f"L{84 + 232 * i / 28:.1f},{58 if i % 2 else 53}" for i in range(29))
    seal = f"M84,86 {teeth} L316,86 Z"
    ribs = " ".join(f"M{x},60 L{x},80" for x in range(92, 312, 7))
    return [
        DEFS,
        _shadow(200, 354, 150),
        _path(seal, _shade(fill.base, 0.14)),
        wash(seal, "film-across"),
        _line(ribs, 1.0, ' stroke-opacity=".35"'),
        _path(BODY, paint),
        wash(BODY, "film-across"),
        wash(BODY, "film-down"),
        *folds(FOLDS),
        # the window's light in the gloss: a long streak and a short one under it
        '<path class="gloss" d="M284,122 Q302,128 304,168 Q306,230 300,276 Q296,226 294,184 '
        'Q293,146 284,122 Z" fill="#ffffff" fill-opacity=".34" stroke="none"/>',
    ]


def quilting(half: float, cx: float, y0: int, y1: int) -> list[str]:
    """Rows of dimples pressed in cotton from ``y0`` to ``y1``, within ``half`` of ``cx``."""
    spots = [
        (cx + x, y)
        for row, y in enumerate(range(y0, y1 + 1, 11))
        for x in range(-72 + 6 * (row % 2), 73, 12)
        if abs(x) <= half
    ]
    dark = " ".join(f"M{x - 2.4:g},{y} q2.4,-2.6 4.8,0" for x, y in spots)
    light = " ".join(f"M{x - 2.4:g},{y + 1.6:g} q2.4,2.6 4.8,0" for x, y in spots)
    return [
        _line(dark, 1.2, ' class="quilting" stroke-opacity=".55"', COOL),
        _highlight(light, 1.2, 0.95),
    ]


def channel(d: str, tint: str) -> list[str]:
    """The channel ``d`` pressed round a pad's core: its ``tint``, a groove and a lit lip."""
    return [
        _path(d, tint, 2.2, ' stroke-opacity=".5"', COOL),
        f'<g transform="translate(1.6 1.8)">{_highlight(d, 1.6, 0.9)}</g>',
    ]


def pad(fill: Fill, edge: int = 5, wings: bool = False, guards: bool = False) -> list[str]:
    """A quilted pad on the pack's front, ``edge`` thick: its two ``wings`` out, or the ``guards``
    of an incontinence pad gathered along its sides."""
    under = f'<g transform="translate(0 {edge})">{_path(PAD, _shade(COTTON, 0.16), LW_DETAIL)}</g>'
    out = [cast(PAD, 5, edge + 6)]
    if wings:
        for side in (-1, 1):  # a tab each side, folded where it meets the pad
            x = [200 + side * n for n in (46, 84, 91, 84, 63)]
            tab = f"M{x[0]},194 L{x[1]},184 Q{x[2]},226 {x[1]},268 L{x[0]},258 Z"
            out += [
                cast(tab, 4, 6),
                _path(tab, COTTON, LW_DETAIL),
                wash(tab, "film-cotton"),
                _line(
                    f"M{x[4]},194 Q{x[4] + side * 3},226 {x[4]},258",
                    1.4,
                    ' stroke-opacity=".5"',
                    COOL,
                ),
            ]
    out += [
        under,
        _path(PAD, COTTON, 2.2),
        wash(PAD, "film-cotton"),
        *channel(CHANNEL, _tint(fill.base, 0.78)),
        *quilting(17, 200, 160, 296),
    ]
    if guards:  # elastic gathers the cotton into a ruffle down each side
        ruffle = " ".join(
            f"M{200 + side * 53},{y} q{-side * 6},3 {-side * 11},1"
            for side in (-1, 1)
            for y in (*range(136, 190, 9), *range(262, 312, 9))
        )
        out.append(_line(ruffle, 1.5, ' class="guards" stroke-opacity=".6"', COOL))
    return out


def drops(count: int, step: int) -> list[str]:
    """The absorbency: ``count`` drops, ``step`` apart, on a pale strip down the pack's left."""
    strip = _box(77, 102, 107, 114 + count * step, 13)
    out = [_path(strip, PAPER, LW_DETAIL)]
    for i in range(count):
        y = 128 + i * step
        d = f"M92,{y - 18} Q101,{y - 3} 100,{y + 2} A8,8 0 0 1 84,{y + 2} Q83,{y - 3} 92,{y - 18} Z"
        out += [
            _path(d, DROP, LW_DETAIL, ' class="drop"'),
            _highlight(f"M88,{y - 1} Q87,{y + 4} 91,{y + 6}", 2, 0.85),
        ]
    return out


def moon() -> list[str]:
    """A crescent moon, its inner edge in shade: the pack is for the night."""
    d = "M300,104 A22,22 0 1 0 300,148 A26,26 0 0 1 300,104 Z"
    return [
        cast(d, 2, 3),
        _path(d, MOON, LW_DETAIL),
        _highlight("M284,118 Q281,126 284,134", 2.2, 0.8),
    ]
