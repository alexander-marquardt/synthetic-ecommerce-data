"""The textured drawings of curtains, a shower curtain, a window blind, a duvet, a duvet cover, a
pillowcase and a rolled beach towel (gen#1191, slice 2).

:mod:`textured_looks` says which categories are drawn with :data:`DRAWINGS`; the plain drawings of
:mod:`kit_home` and :mod:`kit_softfurn` stay for every other use of the shapes (a Duvet Set, a
Pillow Protector). Each is lit from the upper left by a gradient over the record's paint, so a
print's pattern still shows, and hung cloth carries a second gradient of its folds. Each keeps the
params of the drawing it replaces (a curtain's heading and lining, a shower curtain's hem, a
blind's kind, a duvet's tog), and its counted parts (rings, pleats, tabs, clips, weights, slats,
louvres). Each fills at least half of the product area at every size sold, inside the product
area (``tests/test_textured_linens_1191.py``). A Pillow of the ``pillow`` shape, sold in pairs, is
drawn as a bed pillow is (:func:`kit_textured_bedding.plump`), a little narrower (:func:`paired`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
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
from synthetic_ecommerce_data.domains.retail.kit_home import _text
from synthetic_ecommerce_data.domains.retail.kit_softfurn import (
    CLIPS,
    FRAME,
    LINING,
    LOUVRES,
    POLE,
    RINGS,
    SLATS,
    WEIGHTS,
    _ell,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_bedding import plump
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round


def _folds(gid: str, n: int, lit: float = 0.24, dark: float = 0.22) -> str:
    """The gradient ``gid`` of cloth hung in ``n`` folds across its width: each fold lit on its
    left and in shade on its right."""
    stops = []
    for i in range(n):
        a = i / n
        stops += [
            f'<stop offset="{a:.3f}" stop-color="#000000" stop-opacity="{dark / 2:g}"/>',
            f'<stop offset="{a + 0.3 / n:.3f}" stop-color="#ffffff" stop-opacity="{lit:g}"/>',
            f'<stop offset="{a + 0.75 / n:.3f}" stop-color="#000000" stop-opacity="{dark:g}"/>',
        ]
    stops.append(f'<stop offset="1" stop-color="#000000" stop-opacity="{dark / 2:g}"/>')
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">{"".join(stops)}</linearGradient>'
    )


def _hung(x0: float, x1: float, top: float, bot: float, n: int) -> str:
    """A hung panel from ``x0`` to ``x1``: a straight head at ``top`` and a hem at ``bot`` that
    dips at each of its ``n`` folds."""
    w = (x1 - x0) / n
    hem = " ".join(
        f"Q{x1 - w * (i + 0.5):.1f},{bot + 8} {x1 - w * (i + 1):.1f},{bot}" for i in range(n)
    )
    return f"M{x0},{top} L{x1},{top} L{x1},{bot} {hem} Z"


def _cloth(d: str, paint: str, folds: str, light: str) -> list[str]:
    return [
        _path(d, paint, 2.8),
        f'<path d="{d}" fill="url(#{folds})"/>',
        f'<path d="{d}" fill="url(#{light})"/>',
    ]


def _fold_lines(x0: float, x1: float, top: float, bot: float, n: int, dark: str) -> list[str]:
    w = (x1 - x0) / n
    seams = " ".join(
        f"M{x0 + w * i:.1f},{top + 10} Q{x0 + w * i + 4:.1f},{(top + bot) / 2:.1f} {x0 + w * i:.1f},{bot}"
        for i in range(1, n)
    )
    gloss = " ".join(
        f"M{x0 + w * (i + 0.3):.1f},{top + 34} L{x0 + w * (i + 0.32):.1f},{bot - 30}"
        for i in range(n)
    )
    return [_line(seams, 1.2, ' stroke-opacity=".4"', dark), _highlight(gloss, 3, 0.22)]


# --------------------------------------------------------------------------
# Curtains
# --------------------------------------------------------------------------

#: The two panels of a pair, left and right.
_PANELS = ((42, 198), (202, 358))


def pleated(
    paint: str, fill: Fill, label: str | None, heading: str = "eyelet", lined: str = "no"
) -> list[str]:
    """A pair of curtains hung full from a pole, each panel in six lit folds with a hem that dips
    at each fold. ``heading`` is ``eyelet`` (the pole through ringed eyelets), ``pencil`` (a
    gathered tape with its pleats) or ``tab`` (cloth loops over the pole); ``lined`` ``yes`` turns
    the lining out at the leading edge of each panel."""
    head = heading.lower()
    dark = _shade(fill.base, 0.3)
    top = {"pencil": 60, "tab": 66}.get(head, 38)
    bot = 338
    out = [_light("curtain-light", 0.3, 0.26), _folds("curtain-folds", 6)]
    for x0, x1 in _PANELS:
        out += _cloth(_hung(x0, x1, top, bot, 6), paint, "curtain-folds", "curtain-light")
        out += _fold_lines(x0, x1, top, bot, 6, dark)
    if lined.lower() == "yes":
        for edge, step in ((198, -1), (202, 1)):
            d = f"M{edge},{top + 4} L{edge},{bot} Q{edge + 8 * step},{bot + 6} {edge + 14 * step},{bot + 2} Q{edge + 4 * step},{(top + bot) / 2:g} {edge + 12 * step},{top + 4} Z"
            out += [_path(d, LINING, 2, ' class="lining"'), _dim(d, 0.12)]
    out += [
        _line("M36,48 L364,48", 10),
        _line("M36,48 L364,48", 6, stroke=POLE),
        _highlight("M40,46 L360,46", 1.6, 0.6),
        _ell(38, 48, 8, 8, POLE, 2.4),
        _ell(362, 48, 8, 8, POLE, 2.4),
    ]
    if head == "pencil":
        for x0, x1 in _PANELS:
            out += [
                _rect(x0, top, x1 - x0, 22, _tint(fill.base, 0.2), 2, 2.4),
                _lit(f"M{x0},{top} L{x1},{top} L{x1},{top + 8} L{x0},{top + 8} Z", 0.2),
            ]
            out += [
                _line(f"M{x0 + 12 + 20 * i},50 L{x0 + 14 + 20 * i},{top + 4}", 1.6)
                for i in range(7)
            ]
            out += [
                f'<g class="pleat">{_line(f"M{x - 4:.1f},{top + 2} Q{x:.1f},{top + 11} {x - 4:.1f},{top + 20} M{x + 4:.1f},{top + 2} Q{x + 8:.1f},{top + 11} {x + 4:.1f},{top + 20}", 1.6, stroke=dark)}</g>'
                for x in (x0 + (x1 - x0) * i / 8 for i in range(1, 8))
            ]
    elif head == "tab":
        for x0, x1 in _PANELS:
            for i in range(RINGS // 2 + 1):
                x = x0 + 4 + (x1 - x0 - 26) * i / (RINGS // 2)
                out += [
                    f'<g class="tab">{_rect(x, 36, 18, top - 30, paint, 3, 2.6)}</g>',
                    _dim(
                        f"M{x + 11},37 L{x + 17},37 L{x + 17},{top + 5} L{x + 11},{top + 5} Z", 0.16
                    ),
                ]
    else:
        for x0, x1 in _PANELS:
            for i in range(RINGS // 2 + 1):
                x = x0 + 12 + (x1 - x0 - 24) * i / (RINGS // 2)
                out.append(_ell(x, 48, 7, 10, "none", 3.2, "ring"))
    return out


# --------------------------------------------------------------------------
# Shower curtain
# --------------------------------------------------------------------------


def hung(paint: str, fill: Fill, label: str | None, hem: str = "plain") -> list[str]:
    """A shower curtain on :data:`CLIPS` ring clips from a rail, in nine lit folds, with a
    reinforced header punched for the clips. ``hem`` is ``plain`` (a stitched hem) or
    ``weighted`` (:data:`WEIGHTS` weights sewn into the hem)."""
    dark = _shade(fill.base, 0.3)
    top, bot = 60, 338
    d = _hung(46, 354, top, bot, 9)
    xs = [54 + i * 292 / (CLIPS - 1) for i in range(CLIPS)]
    out = [
        _light("shower-light", 0.32, 0.24),
        _folds("shower-folds", 9, 0.2, 0.18),
        *_cloth(d, paint, "shower-folds", "shower-light"),
        *_fold_lines(46, 354, top + 16, bot, 9, dark),
        _lit(f"M46,{top} L354,{top} L354,{top + 16} L46,{top + 16} Z", 0.3),
        _line(f"M46,{top + 16} L354,{top + 16}", 1.2, ' stroke-dasharray="4 3"', dark),
        *(
            f'<circle cx="{x:.1f}" cy="{top + 8}" r="4" fill="#f4f6f8" stroke="{INK}" stroke-width="1.6"/>'
            for x in xs
        ),
        _line("M34,44 L366,44", 9),
        _line("M34,44 L366,44", 5, stroke=POLE),
        _highlight("M38,42 L362,42", 1.6, 0.6),
        _ell(36, 44, 6, 6, POLE, 2.2),
        _ell(364, 44, 6, 6, POLE, 2.2),
        *(f'<g class="clip">{_ell(x, 54, 6, 12, "none", 2.6)}</g>' for x in xs),
    ]
    if hem.lower() == "weighted":
        out.append(_line(f"M46,{bot - 28} L354,{bot - 28}", 2.4, stroke=dark))
        out += [_ell(66 + i * 38.3, bot - 15, 8, 7, POLE, 2.2, "weight") for i in range(WEIGHTS)]
    else:
        out.append(_line(f"M46,{bot - 18} L354,{bot - 18}", 1.4, ' stroke-dasharray="5 3"', dark))
    return out


# --------------------------------------------------------------------------
# Blind
# --------------------------------------------------------------------------

_GLASS = "M58,54 L342,54 L342,318 L58,318 Z"


def fitted(paint: str, fill: Fill, label: str | None, kind: str = "roller") -> list[str]:
    """A window with a blind fitted in its recess: a lit frame and sill, sky in the glass, and
    the blind of ``kind``: ``roller`` (a drop from a roller tube, a bottom bar and a bead chain),
    ``roman`` (a flat drop gathered into soft folds at its foot), ``venetian`` (:data:`SLATS`
    slats on ladder cords) or ``vertical`` (:data:`LOUVRES` hanging louvres)."""
    k = kind.lower()
    dark = _shade(fill.base, 0.3)
    out = [
        _light("blind-light", 0.32, 0.26),
        _round("blind-round", 0.4, 0.3).replace('x2="1" y2="0"', 'x2="0" y2="1"'),
        _round("louvre-round", 0.34, 0.3),
        *_shaded("M38,36 L362,36 L362,336 L38,336 Z", FRAME, "blind-light"),
        _path(_GLASS, "#cfe3ee", 2.4),
        _lit("M58,54 L200,54 L120,318 L58,318 Z", 0.35),
        _dim("M58,54 L342,54 L342,62 L66,62 L66,318 L58,318 Z", 0.14),
        _line("M200,54 L200,318", 6, stroke=FRAME),
        _line("M200,54 L200,318", 1.4),
    ]
    if k == "venetian":
        out.append(_rect(54, 54, 292, 14, POLE, 2, 2.4))
        for i in range(SLATS):
            y = 72 + i * 19.5
            s = f"M60,{y:.1f} L340,{y:.1f} Q342,{y + 7:.1f} 340,{y + 14:.1f} L60,{y + 14:.1f} Q58,{y + 7:.1f} 60,{y:.1f} Z"
            out.append(
                f'<g class="slat">{_path(s, paint, 2.2)}<path d="{s}" fill="url(#blind-round)"/></g>'
            )
        out += [
            _line("M100,68 L100,312 M300,68 L300,312", 1.6),
            _rect(56, 304, 288, 12, _shade(fill.base, 0.2), 2, 2.4),
        ]
    elif k == "vertical":
        out.append(_rect(54, 54, 292, 14, POLE, 2, 2.4))
        w = 284 / LOUVRES
        for i in range(LOUVRES):
            x = 58 + i * w
            s = f"M{x + 2:.1f},68 L{x + w - 2:.1f},68 L{x + w - 4:.1f},314 L{x + 4:.1f},314 Z"
            out.append(
                f'<g class="louvre">{_path(s, paint, 2.2)}<path d="{s}" fill="url(#louvre-round)"/></g>'
            )
        out.append(_line("M62,306 L338,306", 1.4, ' stroke-dasharray="2 3"'))
    elif k == "roman":
        out.append(_rect(54, 54, 292, 14, POLE, 2, 2.4))
        out += _shaded("M60,68 L340,68 L340,236 L60,236 Z", paint, "blind-light")
        for y in (228, 252, 276):
            s = f"M60,{y} L340,{y} Q348,{y + 16} 340,{y + 30} Q200,{y + 38} 60,{y + 30} Q52,{y + 16} 60,{y} Z"
            out += [
                _path(s, paint, 2.4),
                f'<path d="{s}" fill="url(#blind-round)"/>',
                _highlight(f"M74,{y + 8} Q200,{y + 14} 326,{y + 8}", 2.5, 0.35),
            ]
        out.append(
            _line(
                "M64,120 L336,120 M64,176 L336,176",
                1.0,
                ' stroke-dasharray="3 4" stroke-opacity=".5"',
                dark,
            )
        )
    else:
        tube = "M52,52 L348,52 Q352,61 348,70 L52,70 Q48,61 52,52 Z"
        out += [
            *_shaded("M60,70 L340,70 L340,256 L60,256 Z", paint, "blind-light"),
            _line(
                " ".join(f"M62,{y} L338,{y}" for y in range(84, 252, 12)),
                0.8,
                ' stroke-opacity=".18"',
                dark,
            ),
            _path(tube, _tint(fill.base, 0.3), 2.4),
            f'<path d="{tube}" fill="url(#blind-round)"/>',
            _path(
                "M56,254 L344,254 Q348,261 344,268 L56,268 Q52,261 56,254 Z",
                _shade(fill.base, 0.35),
                2.4,
            ),
            _line("M326,70 L326,300", 2.4, ' stroke-dasharray="1 4"'),
            _ell(326, 304, 5, 6, POLE, 2),
        ]
    out += [
        *_shaded("M30,320 L370,320 L370,346 L30,346 Z", FRAME, "blind-light"),
        _dim("M30,336 L370,336 L370,346 L30,346 Z", 0.16),
        _highlight("M36,324 L364,324", 2.5, 0.7),
        _highlight("M44,42 L356,42", 2.5, 0.6),
    ]
    return out


# --------------------------------------------------------------------------
# Duvet and duvet cover
# --------------------------------------------------------------------------

#: The fold of a duvet's turned-back corner, and the corner it folds.
_FOLD = ((250.0, 344.0), (360.0, 248.0))
_CORNER = (360.0, 344.0)


def _flap() -> tuple[float, float]:
    """The tip of the turned-back corner: the corner reflected across the fold."""
    (ax, ay), (bx, by) = _FOLD
    dx, dy = bx - ax, by - ay
    t = ((_CORNER[0] - ax) * dx + (_CORNER[1] - ay) * dy) / (dx * dx + dy * dy)
    fx, fy = ax + t * dx, ay + t * dy
    return 2 * fx - _CORNER[0], 2 * fy - _CORNER[1]


def _quilt_body() -> str:
    """A duvet laid flat, its edges puffed between the stitched boxes, its lower right corner
    turned back along :data:`_FOLD`."""
    (ax, ay), (bx, by) = _FOLD
    return (
        f"M40,50 Q93,40 147,50 Q200,40 253,50 Q306,40 360,50 Q370,100 360,150 Q370,200 360,{by:g} "
        f"L{ax:g},{ay:g} Q200,352 147,344 Q93,352 40,344 Q30,295 40,246 Q30,198 40,150 Q30,100 40,50 Z"
    )


def _turned(underside: str) -> list[str]:
    (ax, ay), (bx, by) = _FOLD
    tx, ty = _flap()
    d = f"M{ax:g},{ay:g} L{bx:g},{by:g} L{tx:.1f},{ty:.1f} Z"
    return [
        _dim(f"M{ax - 8:g},{ay:g} L{bx:g},{by - 8:g} L{tx - 6:.1f},{ty - 6:.1f} Z", 0.12),
        _path(d, underside, 2.4),
        _lit(d, 0.2),
        _line(f"M{ax + 8:g},{ay - 10:g} L{bx - 10:g},{by + 8:g}", 1.0, ' stroke-dasharray="4 3"'),
    ]


def lofted(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A duvet laid flat and box-stitched, each of its twelve boxes lofted (lit at its upper
    left, in shade at its lower right), its corner turned back to show its underside; ``label``
    is its tog, on a round sewn-in badge."""
    body = _quilt_body()
    out = [
        _light("duvet-light", 0.3, 0.28),
        _shadow(200, 344, 168),
        *_shaded(body, paint, "duvet-light"),
    ]
    for row in range(4):
        for col in range(3):
            x, y = 40 + col * 106.7, 50 + row * 73.5
            out.append(
                _lit(
                    f"M{x + 14:.1f},{y + 40:.1f} Q{x + 16:.1f},{y + 12:.1f} {x + 60:.1f},{y + 12:.1f} Q{x + 30:.1f},{y + 20:.1f} {x + 14:.1f},{y + 40:.1f} Z",
                    0.3,
                )
            )
            out.append(
                _dim(
                    f"M{x + 98:.1f},{y + 26:.1f} Q{x + 100:.1f},{y + 66:.1f} {x + 50:.1f},{y + 68:.1f} Q{x + 88:.1f},{y + 58:.1f} {x + 98:.1f},{y + 26:.1f} Z",
                    0.1,
                )
            )
    out += [
        _line(
            "M146.7,52 L146.7,342 M253.3,52 L253.3,330 M38,123.5 L362,123.5 M38,197 L362,197 M38,270.5 L330,270.5",
            1.4,
            ' stroke-dasharray="6 4" stroke-opacity=".7"',
            _shade(fill.base, 0.4),
        ),
        _path(
            body,
            "none",
            1.2,
            ' transform="translate(200 197) scale(.95) translate(-200 -197)" stroke-dasharray="3 3" stroke-opacity=".5"',
        ),
        *_turned(_tint(fill.base, 0.5)),
        _highlight("M62,70 Q120,60 190,66", 5, 0.4),
    ]
    if label:
        words = label.split()
        out += [
            f'<circle cx="94" cy="102" r="38" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
            _word(words[0], 94, 94, 56, 24),
            _text(94, 124, " ".join(words[1:]), 13),
        ]
    return out


def buttoned(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A filled duvet cover laid flat, its top turned down to show the reverse, soft creases
    across it, and its foot closed by a placket of six buttons."""
    reverse = _tint(fill.base, 0.55) if fill.pattern == "solid" else "#f7f5ef"
    body = "M40,64 L360,64 Q368,200 360,344 Q200,352 40,344 Q32,200 40,64 Z"
    band = "M34,44 Q200,36 366,44 L366,112 Q200,120 34,112 Z"
    out = [
        _light("cover-light", 0.3, 0.28),
        _shadow(200, 344, 168),
        *_shaded(body, paint, "cover-light"),
        _dim("M40,300 L360,300 Q362,322 360,344 Q200,352 40,344 Q38,322 40,300 Z", 0.1),
        _dim("M120,150 Q170,190 150,260 Q140,200 112,160 Z", 0.06),
        _dim("M250,140 Q300,200 286,280 Q276,210 240,150 Z", 0.06),
        _lit("M70,140 Q100,200 92,280 Q82,210 60,150 Z", 0.22),
        _lit("M190,140 Q220,200 214,270 Q204,210 182,150 Z", 0.18),
        _dim("M40,112 L360,112 L360,128 Q200,132 40,128 Z", 0.18),
        _path(band, reverse, 2.6),
        f'<path d="{band}" fill="url(#cover-light)"/>',
        _line("M38,100 Q200,108 362,100", 1.2, ' stroke-dasharray="4 3"', _shade(reverse, 0.35)),
        _highlight("M60,54 Q200,48 340,54", 4, 0.5),
        _line("M44,318 Q200,326 356,318", 1.8, "", _shade(fill.base, 0.35)),
    ]
    out += [
        f'<circle class="button" cx="{80 + 48 * i}" cy="{330}" r="6" fill="#f4f1ea" stroke="{INK}" stroke-width="1.8"/>'
        for i in range(6)
    ]
    return out


# --------------------------------------------------------------------------
# Pillowcases and pillows sold in pairs
# --------------------------------------------------------------------------

#: The scale a pillow sold in pairs is drawn at, so its pair of copies, stepped as
#: :mod:`pack_copies` steps them, stands inside the product area without being shrunk to fit.
PAIRED = 0.86


def cased(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pillowcase on its pillow, at :data:`PAIRED` of a bed pillow's size as a pair is sold: its
    open end at the right shows its hem band and the white pillow inside."""
    front = "M44,80 Q180,64 316,80 L316,332 Q180,348 44,332 Q28,206 44,80 Z"
    hem = "M272,76 L316,80 Q330,206 316,332 L272,336 Q284,206 272,76 Z"
    pillow = "M316,84 Q354,104 354,206 Q354,308 316,328 Q328,206 316,84 Z"
    seam = _shade(fill.base, 0.35)
    parts = [
        _light("case-light", 0.32, 0.28),
        _shadow(196, 340, 160),
        _path(pillow, "#fbfaf6", 2.4),
        _dim(pillow, 0.12),
        *_shaded(front, paint, "case-light"),
        _path(hem, _shade(fill.base, 0.06), 2.2),
        f'<path d="{hem}" fill="url(#case-light)"/>',
        _line("M280,80 Q292,206 280,332", 1.2, ' stroke-dasharray="4 3"', seam),
        _lit("M64,116 Q150,92 236,108 Q170,126 92,166 Z", 0.2),
        _dim("M60,296 Q160,316 250,302 L252,326 Q160,336 56,322 Z", 0.12),
        _line("M44,80 Q64,100 86,104 M44,332 Q64,312 86,308", 1.4, ' stroke-opacity=".6"'),
        _highlight("M76,102 Q140,84 200,84", 5, 0.4),
    ]
    move = f"translate(200 340) scale({PAIRED}) translate(-200 -340)"
    return [f'<g transform="{move}">', *parts, "</g>"]


def paired(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A bed pillow (:func:`kit_textured_bedding.plump`) at :data:`PAIRED` of its size, about the
    foot of its middle."""
    move = f"translate(200 340) scale({PAIRED}) translate(-200 -340)"
    return [f'<g transform="{move}">', *plump(paint, fill, label), "</g>"]


# --------------------------------------------------------------------------
# Beach towel
# --------------------------------------------------------------------------


def rolled(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A beach towel half unrolled: its fringed end laid flat with a woven band and rows of
    terry loops, the rest in a lit roll at its foot showing the spiral of its end."""
    flat = "M78,46 L322,46 L326,270 L74,270 Z"
    roll = (
        "M86,258 L314,258 Q334,258 334,300 Q334,342 314,342 L86,342 Q66,342 66,300 Q66,258 86,258 Z"
    )
    loops = _shade(fill.base, 0.25)
    band = _tint(fill.base, 0.4) if fill.pattern == "solid" else "#ffffff"
    return [
        _light("beach-light", 0.32, 0.26),
        _round("beach-roll", 0.36, 0.34).replace('x2="1" y2="0"', 'x2="0" y2="1"'),
        _shadow(200, 344, 152),
        _line(" ".join(f"M{x},46 L{x + 1},34" for x in range(84, 320, 8)), 1.6),
        *_shaded(flat, paint, "beach-light"),
        _path("M78,58 L322,58 L322,72 L78,72 Z", band, LW_DETAIL),
        _line(
            " ".join(f"M84,{y} L316,{y}" for y in range(86, 256, 10)),
            1.6,
            ' stroke-dasharray="1.5 3.5" stroke-opacity=".35"',
            loops,
        ),
        _highlight("M92,84 L92,240", 4, 0.3),
        _dim("M74,250 L326,250 L326,270 L74,270 Z", 0.16),
        _path(roll, paint, 2.8),
        f'<path d="{roll}" fill="url(#beach-roll)"/>',
        _highlight("M92,270 L300,270", 4, 0.45),
        _ell(318, 300, 16, 40, _tint(fill.base, 0.25), 2.6),
        _dim("M318,260 Q334,262 334,300 Q334,338 318,340 Q328,300 318,260 Z", 0.18),
        _line("M318,272 Q330,284 326,302 Q322,320 314,318 Q306,312 310,298 Q314,288 320,298", 1.4),
    ]


DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "pleated": pleated,
    "ringed": hung,
    "fitted": fitted,
    "lofted": lofted,
    "buttoned": buttoned,
    "cased": cased,
    "paired": paired,
    "rolled": rolled,
}
