"""Desk tools for the retail drawing kit (gen#1450): scissors, hole punches, erasers, pencil
sharpeners, markers, highlighters, cutting mats and magnetic boards.

================  ================================================  ===========================
shape             draws                                             params
================  ================================================  ===========================
scissors          a pair on the hang card it is sold on, by         style (:data:`SCISSORS`)
                  ``style`` its blades and its handles
hole_punch        a desk punch from the front, by ``style`` its     style (:data:`PUNCHES`)
                  heads and its lever
eraser            by ``style`` a sleeved block, a beveled art gum   style (:data:`ERASERS`)
                  block, a pencil cap or a kneaded eraser in its
                  case
pencil_sharpener  by ``style`` a handheld block, a two-hole one     style (:data:`SHARPENERS`)
                  with its shavings box, an electric one or a
                  crank one clamped to its base
marker            a marker at a slant, or upright on its card, by   nib (:data:`MARKER_TIPS`)
                  ``nib`` its nib
highlighter_pen   a highlighter at a slant, or upright on its       nib (:data:`HIGHLIGHTER_TIPS`)
                  card, by ``nib`` its nib, caps and button
cutting_mat       a mat from above, by ``style`` its outline, its   style (:data:`MATS`)
                  grid and its reverse
magnetic_board    a board on the wall, by ``surface`` what it is    surface (:data:`BOARDS`)
                  written on and its frame
================  ================================================  ===========================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color; steel blades, a punch's heads, a sharpener's blade and a board's writing keep their
own. A thin tool alone does not fill half its picture, so scissors are drawn on their hang card and
a pack of markers or highlighters stands on its card (``pack_copies.CARDED``), as pens do (gen#1210).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    PAPER,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_office import _laid
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

STEEL = "#c3c7cd"
HOLE = "#4a4c52"
#: A sharpener's shaving box and a kneaded eraser's case: clear plastic.
CLEAR = "#e4edf2"
#: What is written on a dry erase board, and the chalk on a chalkboard.
WRITING = "#3f6fb5"
SLATE = "#2f3b36"
CHALK = "#eef0ea"

Draw = Callable[[str, str], list[str]]


# --------------------------------------------------------------------------
# Scissors
# --------------------------------------------------------------------------


def _card(base: str) -> list[str]:
    """The hang card a pair of scissors is sold on: a light tint of its color, with a hang hole."""
    return [
        *_face(_rr(68, 18, 264, 364, 16), _tint(base, 0.82), LW),
        _rect(176, 34, 48, 14, PAPER, 7, LW_DETAIL),
    ]


def _loop(cx: float, cy: float, rx: float, ry: float, paint: str, hole: str) -> list[str]:
    """A handle: a ring in the handle's color around its finger hole."""
    return [_ell(cx, cy, rx, ry, paint), _ell(cx, cy, rx * 0.6, ry * 0.52, hole, LW_DETAIL)]


def _blades(left: str, right: str) -> list[str]:
    return [_path(left, STEEL), _path(right, STEEL), _line("M200,200 L200,120", 1.0)]


def _necks(paint: str, ends: tuple[tuple[float, float], tuple[float, float]]) -> list[str]:
    (lx, ly), (rx, ry) = ends
    d = f"M206,206 L{lx},{ly} M194,206 L{rx},{ry}"
    return [_line(d, 30 + 2 * LW), _line(d, 30, stroke=paint)]


def _office_scissors(paint: str, base: str) -> list[str]:
    """Long straight blades with sharp points, and two equal handles."""
    hole = _tint(base, 0.82)
    return [
        *_blades("M214,214 L180,196 L164,42 Q170,34 178,44 Z", "M186,214 L220,196 L236,42 Q230,34 222,44 Z"),
        *_necks(paint, ((150, 268), (250, 268))),
        *_loop(146, 296, 62, 50, paint, hole),
        *_loop(254, 296, 62, 50, paint, hole),
        _ell(200, 206, 10, 10, STEEL),
    ]


def _kids_scissors(paint: str, base: str) -> list[str]:
    """Short blades with round blunt tips, and big round handles."""
    hole = _tint(base, 0.82)
    return [
        *_blades("M214,214 L178,196 L170,118 Q178,96 194,116 Z", "M186,214 L222,196 L230,118 Q222,96 206,116 Z"),
        *_necks(paint, ((146, 272), (254, 272))),
        *_loop(140, 300, 68, 62, paint, hole),
        *_loop(260, 300, 68, 62, paint, hole),
        _ell(200, 206, 11, 11, STEEL),
    ]


def _fabric_scissors(paint: str, base: str) -> list[str]:
    """Long bent shears: a small thumb loop, and a long loop for three fingers."""
    hole = _tint(base, 0.82)
    return [
        *_blades("M214,214 L176,190 L156,30 Q164,22 172,32 Z", "M188,214 L222,192 L232,30 Q226,22 218,32 Z"),
        *_necks(paint, ((150, 262), (262, 286))),
        *_loop(142, 282, 46, 40, paint, hole),
        *_loop(266, 316, 64, 52, paint, hole),
        _ell(200, 206, 10, 10, STEEL),
    ]


def _zigzag(x0: float, x1: float, top: float, bottom: float, out: float) -> str:
    """One blade's cutting edge, a zigzag from its pivot up to its tip."""
    steps = 9
    pts = [(x0 + (x1 - x0) * k / steps + (out if k % 2 else 0), bottom - (bottom - top) * k / steps)
           for k in range(steps + 1)]  # fmt: skip
    return " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts)


def _pinking_scissors(paint: str, base: str) -> list[str]:
    """Pinking shears: wide blades with a zigzag edge, and two equal handles."""
    hole = _tint(base, 0.82)
    left = f"M214,214 L170,196 L160,52 {_zigzag(186, 206, 52, 196, -10)} Z"
    right = f"M186,214 L230,196 L240,52 {_zigzag(214, 194, 52, 196, 10)} Z"
    return [
        *_blades(left, right),
        *_necks(paint, ((150, 268), (250, 268))),
        *_loop(146, 296, 62, 50, paint, hole),
        *_loop(254, 296, 62, 50, paint, hole),
        _ell(200, 210, 12, 12, STEEL),
    ]


SCISSORS: dict[str, Draw] = {
    "office": _office_scissors, "kids": _kids_scissors, "fabric": _fabric_scissors,
    "pinking": _pinking_scissors,
}  # fmt: skip


def scissors(paint: str, fill: kit.Fill, label: str | None, style: str = "office") -> list[str]:
    """A pair of scissors on its hang card, by ``style``."""
    return _label([*_card(fill.base), *SCISSORS[style](paint, fill.base)], label)


# --------------------------------------------------------------------------
# Hole punches
# --------------------------------------------------------------------------


def _punch_body(paint: str, base: str, heads: tuple[float, ...]) -> list[str]:
    """The base plate, the body and the steel heads above it, one for each hole it punches."""
    out = [
        _shadow(200, 360, 170),
        *_face(_poly((40, 300), (360, 300), (372, 352), (28, 352)), _shade(base, 0.25), LW),
        _rect(60, 312, 280, 10, HOLE, 3, LW_DETAIL),
    ]
    for x in heads:
        out += _face(_rr(x - 20, 140, 40, 60, 6), STEEL)
    out += _face(_rr(48, 180, 304, 132, 18), paint, LW)
    out.append(_highlight("M70,200 L330,200", 6, 0.5))
    return out


def _single_punch(paint: str, base: str) -> list[str]:
    """One head under a low domed lever."""
    return [
        *_punch_body(paint, base, (200,)),
        *_face("M70,150 Q200,70 330,150 L330,176 L70,176 Z", _shade(base, 0.12), LW),
    ]


def _two_punch(paint: str, base: str) -> list[str]:
    return [
        *_punch_body(paint, base, (120, 280)),
        *_face(_rr(60, 112, 280, 46, 14), _shade(base, 0.12), LW),
    ]


def _three_punch(paint: str, base: str) -> list[str]:
    """Three heads, and a paper guide that slides along the base."""
    return [
        *_punch_body(paint, base, (100, 200, 300)),
        *_face(_rr(56, 104, 288, 46, 14), _shade(base, 0.12), LW),
        _rect(250, 290, 70, 18, STEEL, 4, LW_DETAIL),
    ]


def _heavy_punch(paint: str, base: str) -> list[str]:
    """Two big heads under a long lever that rises to a grip."""
    return [
        *_punch_body(paint, base, (130, 270)),
        *_face("M60,170 L80,130 L350,40 L372,70 L120,170 Z", _shade(base, 0.12), LW),
        *_face(_rr(318, 30, 58, 50, 14), _shade(base, 0.4), LW),
    ]


PUNCHES: dict[str, Draw] = {
    "single-hole": _single_punch, "two-hole": _two_punch, "three-hole": _three_punch,
    "heavy-duty": _heavy_punch,
}  # fmt: skip


def hole_punch(paint: str, fill: kit.Fill, label: str | None, style: str = "two-hole") -> list[str]:
    """A desk hole punch from the front, by ``style``."""
    return _label(PUNCHES[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Erasers
# --------------------------------------------------------------------------


def _block(front: str, top: str, side: str, paint: str, base: str) -> list[str]:
    return [
        _shadow(210, 350, 160),
        *_face(top, _tint(base, 0.2), LW),
        *_face(side, _shade(base, 0.2), LW),
        *_face(front, paint, LW),
    ]


def _block_eraser(paint: str, base: str) -> list[str]:
    """A block with a paper sleeve around its middle."""
    return [
        *_block(_poly((40, 170), (304, 170), (304, 334), (40, 334)), _poly((40, 170), (104, 106), (368, 106), (304, 170)),
                _poly((304, 170), (368, 106), (368, 270), (304, 334)), paint, base),
        *_face(_poly((128, 170), (232, 170), (232, 334), (128, 334)), PAPER),
        _path(_poly((128, 170), (192, 106), (296, 106), (232, 170)), _shade(PAPER, 0.06), LW_DETAIL),
        _line("M146,214 L214,214 M146,232 L200,232", 3.0),
    ]


def _art_gum(paint: str, base: str) -> list[str]:
    """A beveled block, no sleeve, with the specks of its crumbly gum."""
    specks = [_ell(x, y, 3, 3, _shade(base, 0.25), 0.0) for x, y in ((80, 220), (150, 260), (220, 200), (270, 290), (110, 300), (250, 236), (180, 310))]
    return [
        *_block("M40,190 L60,170 L284,170 L304,190 L304,314 L284,334 L60,334 L40,314 Z",
                _poly((60, 170), (120, 110), (346, 110), (284, 170)),
                _poly((304, 190), (366, 128), (366, 254), (304, 314)), _tint(base, 0.15), base),
        *specks,
    ]


def _cap_eraser(paint: str, base: str) -> list[str]:
    """A pencil cap: a wedge over the socket a pencil's end fits in."""
    return [
        _shadow(200, 366, 120),
        *_face("M100,360 L300,360 L350,200 L210,28 Q200,20 190,28 L50,200 Z", paint, LW),
        _line("M50,200 L350,200", 3.0, stroke=_shade(base, 0.35)),
        _ell(200, 346, 52, 12, _shade(base, 0.5), LW_DETAIL),
        _highlight("M90,196 L196,52", 8, 0.5),
    ]


def _kneaded_eraser(paint: str, base: str) -> list[str]:
    """A soft putty blob in its clear case."""
    return [
        _shadow(200, 346, 170),
        *_face(_rr(30, 84, 340, 256, 42), CLEAR, LW),
        _line("M34,136 L366,136", LW_DETAIL),
        *_face("M90,250 C70,180 150,160 200,180 C260,150 330,190 310,260 C300,310 220,316 180,300 C130,320 100,300 90,250 Z", paint, LW),
        _line("M140,230 Q170,214 200,232 M220,260 Q250,244 270,262", 2.0, stroke=_shade(base, 0.3)),
        _highlight("M54,110 L346,110", 6, 0.6),
    ]


ERASERS: dict[str, Draw] = {
    "block": _block_eraser, "art gum": _art_gum, "pencil cap": _cap_eraser, "kneaded": _kneaded_eraser,
}  # fmt: skip


def eraser(paint: str, fill: kit.Fill, label: str | None, style: str = "block") -> list[str]:
    """An eraser, by ``style``."""
    return _label(ERASERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Pencil sharpeners
# --------------------------------------------------------------------------


def _bore(cx: float, cy: float, r: float) -> list[str]:
    """A sharpener's hole: its cone, and the blade across its side."""
    return [
        _ell(cx, cy, r, r, HOLE),
        _ell(cx, cy, r * 0.45, r * 0.45, _shade(HOLE, 0.4), LW_DETAIL),
        _rect(cx - r - 6, cy - r - 22, 2 * r + 12, 14, STEEL, 2, LW_DETAIL),
    ]


def _handheld(paint: str, base: str) -> list[str]:
    return [
        *_block(_poly((40, 150), (300, 150), (300, 340), (40, 340)), _poly((40, 150), (104, 86), (364, 86), (300, 150)),
                _poly((300, 150), (364, 86), (364, 276), (300, 340)), paint, base),
        *_bore(170, 250, 54),
        _ell(170, 214, 6, 6, STEEL, LW_DETAIL),
    ]


def _double(paint: str, base: str) -> list[str]:
    """Two holes, a big and a small, over a clear box that catches the shavings."""
    return [
        _shadow(200, 360, 170),
        *_face(_rr(30, 214, 340, 136, 18), CLEAR, LW),
        _path("M50,300 Q120,270 200,296 Q280,272 350,300 L350,330 L50,330 Z", "#c9a477", LW_DETAIL),
        *_face(_rr(40, 50, 320, 170, 22), paint, LW),
        *_bore(130, 140, 46),
        *_bore(278, 146, 30),
    ]


def _electric(paint: str, base: str) -> list[str]:
    """A desk unit: a hole on its front, a power light, and the window of its shavings bin."""
    return [
        _shadow(200, 364, 160),
        *_face(_rr(50, 40, 300, 320, 40), paint, LW),
        *_face(_rr(50, 40, 300, 60, 30), _shade(base, 0.2), LW),
        *_bore(200, 160, 36),
        _ell(300, 160, 10, 10, "#68c46a", LW_DETAIL),
        _rect(90, 236, 220, 96, _tint(CLEAR, 0.2), 14, LW_DETAIL),
        _path("M96,300 Q150,280 200,300 Q250,282 304,300 L304,326 L96,326 Z", "#c9a477", LW_DETAIL),
        _highlight("M74,120 L74,320", 7, 0.5),
    ]


def _crank(paint: str, base: str) -> list[str]:
    """A body clamped to a base, a crank at its side and a rod that feeds the pencil in."""
    return [
        _shadow(200, 362, 170),
        *_face(_rr(30, 316, 320, 40, 8), _shade(base, 0.3), LW),
        *_face(_rr(60, 90, 230, 230, 30), paint, LW),
        _line("M60,206 L20,206", 16, stroke=STEEL),
        *_bore(150, 206, 34),
        _line("M290,206 L344,206 L344,96", 14 + 2 * LW),
        _line("M290,206 L344,206 L344,96", 14, stroke=STEEL),
        *_face(_rr(326, 40, 36, 62, 14), _shade(base, 0.4), LW),
    ]


SHARPENERS: dict[str, Draw] = {
    "handheld": _handheld, "double-hole": _double, "electric": _electric, "crank": _crank,
}  # fmt: skip


def pencil_sharpener(paint: str, fill: kit.Fill, label: str | None, style: str = "handheld") -> list[str]:
    """A pencil sharpener, by ``style``."""
    return _label(SHARPENERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Markers and highlighters
# --------------------------------------------------------------------------


def _bullet(paint: str, x0: float, x1: float) -> list[str]:
    return [
        *_face(_poly((x0, 300), (x1, 300), (214, 326), (186, 326)), STEEL),
        _path("M186,326 L214,326 L214,340 Q200,362 186,340 Z", paint),
    ]


def _chisel(paint: str, x0: float, x1: float) -> list[str]:
    return [
        *_face(_poly((x0, 300), (x1, 300), (218, 326), (182, 326)), STEEL),
        _path("M184,326 L216,326 L216,334 L184,358 Z", paint),
    ]


def _fine(paint: str, x0: float, x1: float) -> list[str]:
    return [
        *_face(_poly((x0, 300), (x1, 300), (206, 336), (194, 336)), STEEL),
        _path("M196,336 L204,336 L203,362 L197,362 Z", paint, LW_DETAIL),
    ]


def _brush(paint: str, x0: float, x1: float) -> list[str]:
    return [
        *_face(_poly((x0, 300), (x1, 300), (214, 320), (186, 320)), STEEL),
        _path("M186,320 L214,320 Q214,346 200,370 Q188,346 186,320 Z", paint),
    ]


MARKER_TIPS: dict[str, Callable[[str, float, float], list[str]]] = {
    "bullet": _bullet, "chisel": _chisel, "fine": _fine, "brush": _brush,
}  # fmt: skip


def marker(paint: str, fill: kit.Fill, label: str | None, nib: str = "bullet", upright: str = "0") -> list[str]:
    """A marker: a pale barrel with a band in its ink's color, its cap and, by ``nib``, its nib."""
    x0, x1 = 170, 230
    out = [
        *_face(_rr(x0, 80, 60, 222, 14), _tint(fill.base, 0.82), LW),
        *MARKER_TIPS[nib](paint, x0, x1),
        _rect(x0, 210, 60, 40, paint, 2, LW_DETAIL),
        *_face(_rr(x0 - 4, 28, 68, 110, 18), paint, LW),
        _rect(x1 - 2, 40, 12, 80, _shade(fill.base, 0.2), 4, LW_DETAIL),
        _highlight(f"M{x0 + 12},150 L{x0 + 12},290", 6, 0.55),
    ]
    return _label(_laid(out, upright), label)


def _hi_chisel(paint: str, base: str) -> list[str]:
    """A wide flat barrel, a cap on top and the chisel nib below."""
    return [
        *_face(_poly((172, 300), (228, 300), (218, 324), (182, 324)), _shade(base, 0.25)),
        _path("M184,324 L216,324 L216,332 L184,354 Z", _tint(base, 0.3)),
        *_face(_rr(162, 30, 76, 110, 16), _shade(base, 0.1), LW),
    ]


def _hi_dual(paint: str, base: str) -> list[str]:
    """A cap at each end: a broad nib under one, a fine one under the other."""
    return [
        *_face(_rr(162, 30, 76, 96, 16), _shade(base, 0.1), LW),
        *_face(_rr(166, 272, 68, 84, 14), _shade(base, 0.3), LW),
    ]


def _hi_gel(paint: str, base: str) -> list[str]:
    """A twist-up gel stick: the crayon of gel standing out of the barrel's end."""
    return [
        _path("M176,300 L224,300 L224,344 Q200,364 176,344 Z", _tint(base, 0.35), LW),
        _rect(166, 284, 68, 18, _shade(base, 0.35), 4, LW_DETAIL),
        *_face(_rr(162, 30, 76, 90, 34), _shade(base, 0.1), LW),
    ]


def _hi_retractable(paint: str, base: str) -> list[str]:
    """A click button on top, a clip, and the nib out at the bottom."""
    return [
        *_face(_poly((172, 300), (228, 300), (212, 326), (188, 326)), _shade(base, 0.25)),
        _path("M190,326 L210,326 L210,334 L190,346 Z", _tint(base, 0.3)),
        _rect(184, 28, 32, 46, _shade(base, 0.35), 8),
        _rect(230, 80, 14, 110, STEEL, 5, LW_DETAIL),
    ]


HIGHLIGHTER_TIPS: dict[str, Draw] = {
    "chisel": _hi_chisel, "dual": _hi_dual, "gel": _hi_gel, "retractable": _hi_retractable,
}  # fmt: skip


def highlighter_pen(paint: str, fill: kit.Fill, label: str | None, nib: str = "chisel", upright: str = "0") -> list[str]:
    """A highlighter: a wide barrel in its ink's color with a window of ink, and by ``nib`` its
    nib, its caps or its button."""
    out = [
        *_face(_rr(166, 64, 68, 240, 12), paint, LW),
        _rect(184, 170, 32, 100, _tint(fill.base, 0.5), 10, LW_DETAIL),
        *HIGHLIGHTER_TIPS[nib](paint, fill.base),
        _highlight("M178,150 L178,290", 6, 0.55),
    ]
    return _label(_laid(out, upright), label)


# --------------------------------------------------------------------------
# Cutting mats
# --------------------------------------------------------------------------


def _grid(x0: float, y0: float, x1: float, y1: float, base: str, step: float = 24) -> list[str]:
    """The printed grid: a light line every step, and a bolder one every fifth."""
    color = _tint(base, 0.55)
    out = []
    for k in range(int((x1 - x0) // step) + 1):
        out.append(_line(f"M{x0 + k * step:.1f},{y0} L{x0 + k * step:.1f},{y1}", 2.0 if k % 5 == 0 else 1.0, stroke=color))
    for k in range(int((y1 - y0) // step) + 1):
        out.append(_line(f"M{x0},{y0 + k * step:.1f} L{x1},{y0 + k * step:.1f}", 2.0 if k % 5 == 0 else 1.0, stroke=color))
    return out


def _self_healing(paint: str, base: str) -> list[str]:
    """A green-board style mat: its grid, the 45 and 60 degree guides and rulers on two edges."""
    return [
        *_face(_rr(28, 62, 344, 276, 8), paint, LW),
        *_grid(52, 84, 352, 318, base),
        _line("M52,318 L286,84 M52,318 L187,84", 2.0, stroke=_tint(base, 0.7)),
        _line(" ".join(f"M{x},64 L{x},{74 if x % 24 else 80}" for x in range(52, 360, 12)), 1.2, stroke=_tint(base, 0.8)),
    ]


def _double_sided(paint: str, base: str) -> list[str]:
    """Its corner turned up, showing the reverse in a darker tone."""
    return [
        *_face("M28,70 Q28,62 36,62 L364,62 Q372,62 372,70 L372,250 L284,338 L36,338 Q28,338 28,330 Z", paint, LW),
        *_grid(52, 84, 340, 318, base),
        *_face("M372,250 L284,338 L300,240 Z", _shade(base, 0.45), LW),
    ]


def _rotating(paint: str, base: str) -> list[str]:
    """A round mat that turns on a square base, with its turn arrows."""
    return [
        *_face(_rr(36, 36, 328, 328, 20), _shade(base, 0.45), LW),
        _ell(200, 200, 156, 156, paint),
        *_grid(110, 110, 290, 290, base, 30),
        _line("M80,150 A130,130 0 0 1 150,80 M320,250 A130,130 0 0 1 250,320", 4.0, stroke=_tint(base, 0.7)),
    ]


def _glass(paint: str, base: str) -> list[str]:
    """A tempered glass mat: a tint of its color, a gloss and rubber feet at its corners."""
    feet = [_ell(x, y, 10, 10, HOLE, LW_DETAIL) for x, y in ((46, 80), (354, 80), (46, 320), (354, 320))]
    return [
        *_face(_rr(28, 62, 344, 276, 14), _tint(base, 0.45), LW),
        *_grid(64, 98, 336, 302, base, 34),
        *feet,
        _highlight("M70,300 L190,90 M110,320 L240,94", 10, 0.6),
    ]


MATS: dict[str, Draw] = {
    "self-healing": _self_healing, "double-sided": _double_sided, "rotating": _rotating, "glass": _glass,
}  # fmt: skip


def cutting_mat(paint: str, fill: kit.Fill, label: str | None, style: str = "self-healing") -> list[str]:
    """A cutting mat from above, by ``style``."""
    return _label(MATS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Magnetic boards
# --------------------------------------------------------------------------


def _magnets(base: str) -> list[str]:
    return [_ell(x, y, 13, 13, c) for (x, y), c in (((96, 104), "#c8312e"), ((300, 112), "#f2c230"), ((268, 236), "#4f8a3a"))]


def _framed(paint: str, base: str, surface: str) -> list[str]:
    """A frame in the board's color around its surface, and a tray along its foot."""
    return [
        *_face(_rr(28, 46, 344, 290, 12), paint, LW),
        _rect(46, 64, 308, 252, surface, 4, LW_DETAIL),
        *_face(_rr(60, 330, 280, 22, 6), _shade(base, 0.2), LW),
    ]


def _dry_erase(paint: str, base: str) -> list[str]:
    return [
        *_framed(paint, base, "#fbfbf8"),
        _line("M84,150 h120 M84,180 h160 M84,210 h90 M220,270 l60,-40", 4.0, stroke=WRITING),
        *_magnets(base),
        _rect(120, 324, 70, 14, WRITING, 6, LW_DETAIL),
    ]


def _chalkboard(paint: str, base: str) -> list[str]:
    return [
        *_framed(paint, base, SLATE),
        _line("M84,150 h120 M84,184 h70 M230,260 q30,-50 60,0 q30,50 60,0", 4.0, stroke=CHALK),
        *_magnets(base),
        _rect(130, 326, 54, 12, CHALK, 5, LW_DETAIL),
    ]


def _glass_board(paint: str, base: str) -> list[str]:
    """Frameless tinted glass held off the wall by a steel stand-off at each corner."""
    mounts = [_ell(x, y, 12, 12, STEEL) for x, y in ((56, 74), (344, 74), (56, 318), (344, 318))]
    return [
        *_face(_rr(28, 46, 344, 300, 6), _tint(base, 0.35), LW),
        *mounts,
        _highlight("M90,310 L230,64 M140,320 L284,70", 12, 0.5),
        *_magnets(base),
    ]


def _fabric_board(paint: str, base: str) -> list[str]:
    """Linen over the steel, in the board's color, with a crossed weave."""
    weave = " ".join(f"M46,{y} L354,{y}" for y in range(76, 316, 12))
    return [
        *_face(_rr(28, 46, 344, 290, 12), _shade(base, 0.35), LW),
        _rect(46, 64, 308, 252, paint, 4, LW_DETAIL),
        _line(weave, 1.0, stroke=_shade(base, 0.15)),
        *_magnets(base),
        *_face(_rr(60, 330, 280, 22, 6), _shade(base, 0.2), LW),
    ]


BOARDS: dict[str, Draw] = {
    "dry erase": _dry_erase, "chalkboard": _chalkboard, "glass": _glass_board, "fabric": _fabric_board,
}  # fmt: skip


def magnetic_board(paint: str, fill: kit.Fill, label: str | None, surface: str = "dry erase") -> list[str]:
    """A magnetic board, by ``surface``."""
    return _label(BOARDS[surface](paint, fill.base), label)


SHAPES = {
    "scissors": scissors,
    "hole_punch": hole_punch,
    "eraser": eraser,
    "pencil_sharpener": pencil_sharpener,
    "marker": marker,
    "highlighter_pen": highlighter_pen,
    "cutting_mat": cutting_mat,
    "magnetic_board": magnetic_board,
}
kit.register(SHAPES)
