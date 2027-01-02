"""School uniform laid flat, folded or in its pack, lit and in its own cloth (gen#1204).

:mod:`kit_school` names the eight shapes and their params; this module draws them, with
:mod:`kit_school_skirts` for the skirts and pinafores and :mod:`kit_school_cloth` for the cloth. A garment
is drawn in units of its own: 0 across is its center line, 0 down is its top. A :class:`Lay` puts
those units on the sheet, so each garment keeps its proportions whatever size it is drawn at.

Every outline is in the kit's ink, which a house style redraws in its brand's own hand (gen#849).
A dark cloth hides that ink, so a fine light line runs inside it too. A garment is shown alone:
nothing is worn under it and nobody wears it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import pack_copies
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_school_cloth import (
    GOLD,
    SEWN,
    SIDES,
    Lay,
    Point,
    _button,
    _cloth,
    _defs,
    _g,
    _ground,
    _is_dark,
    _seam,
    _stitch,
    _tag,
)
from synthetic_ecommerce_data.domains.retail.kit_school_skirts import school_pinafore, school_skirt

# --------------------------------------------------------------------------
# Trousers: one pair folded over at the knee, a pack's pairs flat side by side
# --------------------------------------------------------------------------

#: fit -> the half-width of the waist and of the hip, and the leg's width at the hem.
FITS = {"regular": (58, 70, 53), "slim": (54, 64, 43), "plus": (69, 82, 62)}
#: length -> how long the trousers are, waist to hem: 2.4 times as long as the hips are wide.
LONG = {"regular": 334, "longer": 362}
BAND, CROTCH, INSEAM = 22, 104, 7
#: Where a single pair is folded, how far the fold leans in degrees, and the box it fills.
FOLD, LEAN = 185, 28
BOX = (32.0, 32.0, 368.0, 358.0)
#: How much of a pair is tucked under where its legs come out straight below the fold.
TUCK = 100


def _ease(a: float, b: float, t: float) -> float:
    return a + (b - a) * (1 - math.cos(math.pi * min(max(t, 0), 1))) / 2


def _outer(fit: str, long: float, v: float) -> float:
    """How far the side seam lies from the center line at ``v``."""
    waist, hip, leg = FITS[fit]
    if v <= CROTCH:
        return _ease(waist, hip, v / (CROTCH - 6))
    return _ease(hip, INSEAM + leg, (v - CROTCH) / (long - CROTCH) * 1.15)


def _inner(v: float) -> float:
    """How far the inside leg lies from the center line at ``v``."""
    return 0 if v <= CROTCH else min(INSEAM, (v - CROTCH) * 0.24)


def _leg(fit: str, long: float, top: float, end: float, side: int) -> list[Point]:
    """One leg's half of the trousers between ``top`` and ``end``, on ``side`` (-1 or 1)."""
    steps = [top + (end - top) * i / 18 for i in range(19)]
    down = [(side * _outer(fit, long, v), v) for v in steps]
    return down + [(side * _inner(v), v) for v in reversed(steps)]


def _cut(points: list[Point], at: float, lean: float, below: bool) -> list[Point]:
    """The part of a shape above, or ``below``, a fold through ``(0, at)`` that leans ``lean``
    degrees down to the right."""
    slope = math.tan(math.radians(lean))

    def past(p: Point) -> float:
        return (p[1] - at - p[0] * slope) * (1 if below else -1)

    out: list[Point] = []
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        if past(a) >= 0:
            out.append(a)
        if past(a) * past(b) < 0:
            t = past(a) / (past(a) - past(b))
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def _over(p: Point, at: float, lean: float) -> Point:
    """Where a point lands when the cloth is folded over at :func:`_cut`'s fold."""
    a = math.radians(lean) * 2
    x, y = p[0], p[1] - at
    return x * math.cos(a) + y * math.sin(a), at + x * math.sin(a) - y * math.cos(a)


def _along(points: list[Point]) -> str:
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in points)


def _closed(points: list[Point]) -> str:
    return _along(points) + " Z"


def _framed(pieces: list[list[Point]]) -> Lay:
    """The lay that draws ``pieces`` as large as :data:`BOX` holds them, in its middle."""
    xs = [x for piece in pieces for x, _ in piece]
    ys = [y for piece in pieces for _, y in piece]
    x0, y0, x1, y1 = BOX
    k = min((x1 - x0) / (max(xs) - min(xs)), (y1 - y0) / (max(ys) - min(ys)))
    return Lay(
        k,
        (y0 + y1) / 2 - k * (max(ys) + min(ys)) / 2,
        (x0 + x1) / 2 - k * (max(xs) + min(xs)) / 2,
    )


def _waistband(lay: Lay, paint: str, fill: Fill, half: float) -> str:
    """A trouser waistband: the inside of its back, belt loops, and a buttoned tab."""
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    band = f"M{-half},2 Q0,12 {half},2 L{half + 1},{BAND} Q0,{BAND + 9} {-half - 1},{BAND} Z"
    loops = "".join(
        _cloth(lay.d(f"M{u - 3},4 L{u + 3},4 L{u + 3},{BAND + 8} L{u - 3},{BAND + 8} Z"), paint, "twill", width=1.4)
        for u in (-half * 0.62, half * 0.62)
    )  # fmt: skip
    return "".join(
        (
            _path(lay.d(f"M{-half + 2},3 Q0,-7 {half - 2},3 Q0,13 {-half + 2},3 Z"), inside, LW_DETAIL),
            _tag(lay, -1, 9),
            _g(
                "waistband",
                _cloth(lay.d(band), paint, "twill", cls="part-waistband", width=2.4),
                _stitch(lay.d(f"M{-half + 2},{BAND - 4} Q0,{BAND + 5} {half - 2},{BAND - 4}"), fill.base, 1.0),
            ),
            loops,
            _line(lay.d(f"M13,7 L13,{BAND + 4}"), 1.4, "", _seam(fill.base)),
            _button(*lay.xy(5, 17), 4.2 * lay.k, _seam(fill.base, 0.55)),
        )
    )  # fmt: skip


def _front(lay: Lay, fill: Fill, fit: str, long: float, foot: float, lean: float) -> str:
    """What is sewn on the front above ``foot``: a fly, slant pockets, and a crease down each leg."""
    waist, _, leg = FITS[fit]
    seam = _seam(fill.base)
    out = [
        _line(lay.d(f"M0,{BAND + 5} L0,{CROTCH}"), 1.8, "", seam),
        _stitch(lay.d(f"M15,{BAND + 4} L14,66 Q12,84 1,90"), fill.base),
    ]
    middle = INSEAM + leg / 2
    for side in (1, -1):
        edge = _outer(fit, long, 66)
        pocket = f"M{side * (waist - 17)},{BAND + 3} L{side * (edge - 1)},66"
        out.append(
            _g(
                "pocket",
                _dim(lay.d(f"{pocket} L{side * (edge - 5)},70 L{side * (waist - 22)},{BAND + 4} Z"), 0.16),
                _line(lay.d(pocket), 1.8, "", seam),
                _stitch(lay.d(f"M{side * (waist - 21)},{BAND + 4} L{side * (edge - 5)},71"), fill.base, 1.0),
            )
        )  # fmt: skip
        ends = foot + side * middle * math.tan(math.radians(lean))
        line = f"M{side * waist * 0.52:.1f},{BAND + 12} L{side * middle:.1f},{ends - 3:.1f}"
        shade = f"{line} L{side * middle + 8:.1f},{ends - 1:.1f} L{side * waist * 0.52 + 2:.1f},{BAND + 14} Z"
        out.append(
            _g(
                "crease",
                _dim(lay.d(shade), 0.12),
                _line(lay.d(line), 1.6, ' stroke-opacity=".8"', seam),
                _highlight(lay.d(f"M{side * waist * 0.52 - 4:.1f},{BAND + 18} L{side * middle - 5:.1f},{ends - 12:.1f}"), 2.4, 0.3),
            )
        )  # fmt: skip
    wrinkles = "M-4,104 Q-24,100 -38,108 Q-24,105 -6,112 Z", "M4,104 Q26,99 44,106 Q26,105 6,112 Z"
    return "".join(out) + "".join(_dim(lay.d(w), 0.13) for w in wrinkles)


def _hems(lay: Lay, fill: Fill, fit: str, long: float, move: Callable[[Point], Point]) -> str:
    """Each leg's turned-up hem, ``move`` putting its points where the leg lies."""
    hem = lay.d(
        " ".join(_closed([move(p) for p in _leg(fit, long, long - 15, long, s)]) for s in (-1, 1))
    )
    wide = _outer(fit, long, long) - 6
    lit = " ".join(
        _along([move((s * (INSEAM + 5), long - 7)), move((s * wide, long - 7))]) for s in (-1, 1)
    )
    return "".join(
        (
            _path(
                hem, fill.base if fill.pattern == "solid" else "none", 1.4, ' class="part-cuffs"'
            ),
            _dim(hem, 0.07),
            _highlight(lay.d(lit), 2.6, 0.22),
        )
    )


def _creases(lay: Lay, fill: Fill, fit: str, long: float, move: Callable[[Point], Point]) -> str:
    """The pressed crease of each lower leg that lies behind the fold."""
    lines = []
    for side in (-1, 1):
        middle = side * (INSEAM + FITS[fit][2] / 2)
        start = FOLD + middle * math.tan(math.radians(LEAN))
        lines.append(_along([move((middle, start)), move((middle, long - 1))]))
    return _line(lay.d(" ".join(lines)), 1.6, ' stroke-opacity=".7"', _seam(fill.base))


def school_trousers(
    paint: str, fill: Fill, label: str | None, fit: str = "regular", length: str = "regular", hems: str = "side", lone: str = ""
) -> list[str]:  # fmt: skip
    """Pressed school trousers. A single pair is folded over at the knee, its lower legs behind it
    with both ``hems`` out to the side; one whose title names its cuffs
    (:func:`textured_looks.params`) has them come out straight ``below`` the fold instead. ``lone``
    is a pair of a pack: it lies flat, full length, beside the others."""
    long = LONG[length]
    flat, tucked = bool(lone), hems == "below" and not lone
    lean = 0 if flat or tucked else LEAN
    foot = long if flat else 172 if tucked else FOLD
    whole = [_leg(fit, long, BAND, long, side) for side in (-1, 1)]

    def move(p: Point) -> Point:
        if flat:
            return p
        return (p[0], p[1] - TUCK) if tucked else _over(p, FOLD, LEAN)

    front = whole if flat else [_cut(leg, foot, lean, below=False) for leg in whole]
    under = (  # tucked legs run 8 up under the fold, so no gap shows
        []
        if flat
        else [_cut(leg, foot + TUCK - 8 if tucked else FOLD, lean, below=True) for leg in whole]
    )
    behind = [[move(p) for p in leg] for leg in under]
    waist = FITS[fit][0]
    lay = _framed([*front, *behind, [(-waist, -2), (waist, -2)]])
    if flat:  # two pairs fill the sheet side by side, so both lengths are drawn at one scale
        lay = Lay(0.92, 26)
    legs = _g(f"leg-{fit}", *[_cloth(lay.d(_closed(p)), paint, "twill", "round") for p in front])
    hem = _hems(lay, fill, fit, long, move)
    if flat:
        lower, legs = "", legs + _g(f"hem-{length}", hem)
    else:
        lower = _g(
            f"hem-{length}",
            *[_cloth(lay.d(_closed(p)), paint, "twill", "round") for p in behind],
            _creases(lay, fill, fit, long, move),
            hem,
        ) + "".join(  # the shade the front throws on the legs behind it
            _line(
                lay.d(_closed(p)), 7, ' stroke-opacity=".13" transform="translate(2 3)"', "#000000"
            )
            for p in front
        )
    foot_y = lay.xy(0, max(y for p in [*front, *behind] for _, y in p))[1]
    drawn = [
        _ground(foot_y, rx=40 if flat else 120),
        _defs("twill"),
        lower,
        legs,
        _front(lay, fill, fit, long, foot, lean),
        _waistband(lay, paint, fill, waist),
    ]
    return pack_copies.abreast(1.05, drawn) if flat else drawn


# --------------------------------------------------------------------------
# PE shorts
# --------------------------------------------------------------------------

#: leg -> how long the shorts are, waist to hem, for hips 152 wide.
PE_LONG = {"short": 124, "mid": 148}
#: leg -> how large the shorts are drawn.
PE_SCALE = {"short": 2.06, "mid": 2.0}


def pe_shorts(paint: str, fill: Fill, label: str | None, leg: str = "short") -> list[str]:
    """PE shorts laid flat: a gathered elastic waist with its drawcord, wide legs, a contrast
    piping down each side and a stitched hem."""
    long = PE_LONG[leg]
    k = PE_SCALE[leg]
    lay = Lay(k, 198 - k * long / 2)
    hem = 80 + (long - 124) * 0.08
    half = f"M0,19 L58,17 Q72,52 {hem:.1f},{long - 5} Q44,{long + 3} 6,{long} Q5,92 0,78 Z"
    legs = [_cloth(lay.d(half, flip), paint, "jersey") for flip in SIDES]
    seam = _seam(fill.base)
    trim = (
        "#f4f1ea"
        if _is_dark(fill.base) or sum(int(fill.base[i : i + 2], 16) for i in (1, 3, 5)) < 480
        else _shade(fill.base, 0.35)
    )
    piping = [
        _line(d, 4.2, "", trim) + _line(d, 0.9, ' stroke-opacity=".5"', INK)
        for d in lay.both(f"M53,19 Q66,54 {hem - 7:.1f},{long - 4}")
    ]
    stitched = [
        _stitch(d, fill.base)
        for d in lay.both(f"M{hem - 1:.1f},{long - 14} Q44,{long - 6} 6,{long - 9}")
    ]
    stitched += [
        _stitch(d, fill.base)
        for d in lay.both(f"M{hem - 1:.1f},{long - 11} Q44,{long - 3} 6,{long - 6}")
    ]
    folds = "M-8,22 Q-18,60 -10,96 Q-24,62 -18,22 Z", "M14,22 Q20,50 34,74 Q22,54 22,22 Z", "M-44,22 Q-46,64 -54,100 Q-54,62 -52,24 Z", f"M44,24 Q44,80 52,{long - 8} Q38,80 38,24 Z", "M-2,80 Q-22,76 -40,84 Q-20,82 -4,90 Z", "M2,80 Q24,74 46,82 Q22,82 5,90 Z"  # fmt: skip
    band = "M-59,3 Q0,13 59,3 L60,20 Q0,31 -60,20 Z"
    gathers = " ".join(
        f"M{u},{6 + 5 * (1 - (u / 60) ** 2):.1f} L{u * 1.01:.1f},{18 + 5 * (1 - (u / 60) ** 2):.1f}"
        for u in range(-56, 57, 4)
    )
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    cord = "M-3,16 Q-12,30 -7,50 M3,16 Q14,28 11,46"
    return [
        _ground(lay.xy(0, long)[1]),
        _defs("jersey"),
        _g(f"leg-{leg}", *legs),
        *[_dim(lay.d(f), 0.12) for f in folds],
        _highlight(lay.d(f"M-34,34 Q-38,70 -42,{long - 26} M26,40 Q30,74 28,{long - 24}"), 6, 0.2),
        *piping,
        _g("hem", *stitched),
        _path(lay.d("M-57,4 Q0,-6 57,4 Q0,14 -57,4 Z"), inside, LW_DETAIL),
        _tag(lay, 0, 9),
        _g("waistband", _cloth(lay.d(band), paint, "jersey", cls="part-waistband", width=2.4)),
        _g(
            "elastic",
            _line(lay.d(gathers), 1.6, ' stroke-opacity=".55"', seam),
            _highlight(lay.d("M-54,9 Q-26,15 4,15"), 3, 0.3),
        ),
        _line(lay.d(cord), 5.6),
        _line(lay.d(cord), 3.2, "", "#f4f1ea"),
        _line(lay.d("M-7,44 L-7,50 M11,41 L11,46"), 5.2, "", _shade("#f4f1ea", 0.35)),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Shirts and polos
# --------------------------------------------------------------------------

#: sleeve -> its outline on the left, and the upper edge of its cuff or hem.
_SLEEVES = {
    "long": (
        "M-88,22 Q-112,34 -118,72 Q-124,150 -138,226 Q-122,236 -102,234 Q-92,170 -78,98 Z",
        "M-134,204 Q-118,214 -99,212 L-102,234 Q-122,236 -138,226 Z",
    ),
    "short": (
        "M-88,22 Q-108,30 -118,54 L-134,96 Q-114,110 -86,112 L-76,76 Z",
        "M-131,88 Q-112,102 -85,103 L-86,112 Q-114,110 -134,96 Z",
    ),
}  # fmt: skip


def _sleeves(lay: Lay, paint: str, fill: Fill, weave: str, sleeve: str, ribbed: bool) -> str:
    """Both sleeves beside the body, with the folds at the arm and the cuff each ends in."""
    shape, cuff = _SLEEVES[sleeve]
    out = []
    for flip in SIDES:
        out.append(_cloth(lay.d(shape, flip), paint, weave, "round"))
        folds = ["M-80,92 Q-98,92 -112,84 Q-98,99 -80,100 Z"]
        if sleeve == "long":
            folds += [
                "M-84,122 Q-104,130 -119,122 Q-104,138 -86,134 Z",
                "M-94,176 Q-112,178 -127,168 Q-112,186 -96,186 Z",
            ]
            out.append(_highlight(lay.d("M-108,56 Q-114,120 -124,190", flip), 5, 0.24))
        out += [_dim(lay.d(f, flip), 0.11) for f in folds]
        out.append(
            _g(
                "cuff" if not ribbed else "rib",
                _cloth(lay.d(cuff, flip), paint, "knit" if ribbed else weave, "round", width=SEWN),
            )
        )
        if not ribbed and sleeve == "long":
            out.append(_stitch(lay.d("M-133,208 Q-118,217 -99,216", flip), fill.base, 1.0))
            out.append(
                _button(*lay.xy(108 if flip else -108, 224), 3 * lay.k, "#fbfaf5", "cuff-button")
            )
    return "".join(out)


def _hem_band(lay: Lay, paint: str, fill: Fill, path: str) -> str:
    """The turned hem of a shirt on the body's own edge, painted when the record names it."""
    d = lay.d(path)
    named = _path(d, paint, 1.2, ' class="part-hem"') if fill.detail else ""
    return named


def _torso_folds(lay: Lay, foot: float) -> str:
    """The soft drape of a shirt's body."""
    hollows = (
        "M-78,96 Q-52,108 -44,134 Q-60,120 -76,112 Z", "M78,96 Q52,108 44,134 Q60,120 76,112 Z",
        f"M-58,{foot} Q-56,{foot - 50} -40,{foot - 96} Q-44,{foot - 44} -40,{foot + 2} Z",
        f"M36,{foot + 2} Q40,{foot - 46} 32,{foot - 88} Q54,{foot - 48} 58,{foot} Z",
    )  # fmt: skip
    return "".join(_dim(lay.d(h), 0.09) for h in hollows) + _highlight(
        lay.d(f"M-68,{foot - 14} Q-64,{foot - 60} -52,{foot - 100} M-72,44 Q-66,70 -68,92"), 5, 0.24
    )


def school_shirt(paint: str, fill: Fill, label: str | None, sleeve: str = "long") -> list[str]:
    """A school shirt laid flat, buttoned up: a pointed collar on its stand, a stitched placket,
    a chest pocket, a yoke seam and a curved shirt tail."""
    lay = Lay(1.24, 38)
    seam = _seam(fill.base)
    foot = 246
    body = f"M-38,12 L-88,22 Q-82,60 -80,98 L-82,{foot - 22} Q-66,{foot - 14} -44,{foot + 4} Q0,{foot + 16} 44,{foot + 4} Q66,{foot - 14} 82,{foot - 22} L80,98 Q82,60 88,22 L38,12 Q0,24 -38,12 Z"
    tail = f"M-82,{foot - 34} L-82,{foot - 22} Q-66,{foot - 14} -44,{foot + 4} Q0,{foot + 16} 44,{foot + 4} Q66,{foot - 14} 82,{foot - 22} L82,{foot - 34} Q64,{foot - 25} 43,{foot - 9} Q0,{foot + 4} -43,{foot - 9} Q-64,{foot - 25} -82,{foot - 34} Z"
    placket = f"M-8,26 L8,26 L8,{foot + 9} L-8,{foot + 9} Z"
    buttons = [_button(*lay.xy(0, 44 + i * 32), 3.9 * lay.k, "#fbfaf5") for i in range(6)]
    pocket = "M26,72 L58,72 L58,102 L42,111 L26,102 Z"
    back = _shade(fill.base, 0.2)
    leaf = "M-3,24 Q-30,16 -38,-4 Q-54,8 -58,20 L-32,46 Z"
    out = [
        _ground(lay.xy(0, foot + 8)[1]),
        _defs("poplin"),
        _g(f"sleeve-{sleeve}", _sleeves(lay, paint, fill, "poplin", sleeve, ribbed=False)),
        _cloth(lay.d(body), paint, "poplin"),
        _torso_folds(lay, foot),
        _hem_band(lay, paint, fill, tail) if fill.detail and fill.detail[0] == "hem" else "",
        _stitch(lay.d(f"M-81,{foot - 29} Q-65,{foot - 21} -43,{foot - 3} Q0,{foot + 9} 43,{foot - 3} Q65,{foot - 21} 81,{foot - 29}"), fill.base),
        *[_line(d, 1.3, ' stroke-opacity=".8"', seam) for d in lay.both("M-84,44 Q-60,40 -40,30")],
        _g("placket", _cloth(lay.d(placket), paint, "poplin", width=1.6), *[_stitch(d, fill.base, 1.0) for d in lay.both(f"M-5.5,30 L-5.5,{foot + 7}")]),
        *buttons,
        _g("pocket", _dim(lay.d("M29,75 L61,75 L61,105 L45,114 L29,105 Z"), 0.1), _cloth(lay.d(pocket), paint, "poplin", width=1.8), _stitch(lay.d("M26,79 L58,79"), fill.base, 1.0)),
        _path(lay.d("M-37,-4 Q0,-14 37,-4 Q30,14 0,20 Q-30,14 -37,-4 Z"), back, SEWN),
        _tag(lay, -4, 12),
    ]  # fmt: skip
    leaves = f"{lay.d(leaf)} {lay.d(leaf, True)}"
    out.append(
        _g(
            "collar",
            *[_dim(lay.d("M-3,28 L-32,51 L-58,25 L-40,14 Z", flip), 0.14) for flip in SIDES],
            _path(leaves, paint, SEWN, ' class="part-collar"'),
            *[_cloth(d, paint, "poplin", width=2.4) for d in lay.both(leaf)]
            if not _named(fill, "collar")
            else [],
            *[_stitch(d, fill.base, 1.0) for d in lay.both("M-8,24 L-32,41 L-53,20 Q-49,10 -39,2")],
        )
    )
    return out


def _named(fill: Fill, part: str) -> bool:
    return bool(fill.detail and fill.detail[0] == part)


def school_polo(paint: str, fill: Fill, label: str | None, sleeve: str = "short") -> list[str]:
    """A school polo shirt laid flat: a soft knitted collar over a two-button placket, ribbed
    cuffs, pique cloth and a straight hem split at each side."""
    lay = Lay(1.24, 40)
    seam = _seam(fill.base)
    foot = 240
    body = f"M-36,8 L-88,22 Q-82,60 -80,98 L-82,{foot} Q0,{foot + 8} 82,{foot} L80,98 Q82,60 88,22 L36,8 Q0,24 -36,8 Z"
    hem = f"M-82,{foot - 13} Q0,{foot - 5} 82,{foot - 13} L82,{foot} Q0,{foot + 8} -82,{foot} Z"
    leaf = "M0,26 Q-26,16 -37,-6 Q-52,4 -57,20 Q-46,38 -26,48 Z"
    ribs = " ".join(
        f"M{-54 + i * 5.4:.1f},{21 + i * 4.6 - (i * 0.62) ** 2:.1f} L{-47 + i * 5.2:.1f},{8 + i * 3.4:.1f}"
        for i in range(1, 8)
    )
    placket = "M-9,22 L9,22 L9,86 L-9,86 Z"
    out = [
        _ground(lay.xy(0, foot + 4)[1]),
        _defs("pique", "knit"),
        _g(f"sleeve-{sleeve}", _sleeves(lay, paint, fill, "pique", sleeve, ribbed=True)),
        _cloth(lay.d(body), paint, "pique"),
        _torso_folds(lay, foot),
        _hem_band(lay, paint, fill, hem) if _named(fill, "hem") else "",
        _stitch(lay.d(f"M-81,{foot - 13} Q0,{foot - 5} 81,{foot - 13}"), fill.base),
        _stitch(lay.d(f"M-81,{foot - 10} Q0,{foot - 2} 81,{foot - 10}"), fill.base),
        _g("vent", *[_line(lay.d(f"M-82,{foot} L-79,{foot - 26}", flip), 2.4) + _stitch(lay.d(f"M-76,{foot} L-73,{foot - 30} L-81,{foot - 30}", flip), fill.base, 1.0) for flip in SIDES]),
        _g("placket", _dim(lay.d("M-6,26 L13,26 L13,90 L-6,90 Z"), 0.12), _cloth(lay.d(placket), paint, "pique", width=1.8),
           _stitch(lay.d("M-6,30 L-6,83 L6,83 L6,30 M-6,76 L6,83 M6,76 L-6,83"), fill.base, 1.0)),
        *[_button(*lay.xy(0, v), 3.9 * lay.k, "#fbfaf5") for v in (44, 64)],
        _path(lay.d("M-36,-5 Q0,-15 36,-5 Q28,16 0,24 Q-28,16 -36,-5 Z"), _shade(fill.base, 0.25), SEWN),
        _tag(lay, -5, 12),
    ]  # fmt: skip
    leaves = f"{lay.d(leaf)} {lay.d(leaf, True)}"
    out.append(
        _g(
            "rib",
            *[_dim(d, 0.14) for d in lay.both("M0,31 L-26,54 Q-46,44 -56,26 L-40,12 Z")],
            _path(leaves, paint, SEWN, ' class="part-collar"'),
            *[_cloth(d, paint, "knit", width=2.4) for d in lay.both(leaf)]
            if not _named(fill, "collar")
            else [],
            *[_line(d, 1.0, ' stroke-opacity=".55"', seam) for d in lay.both(ribs)],
        )
    )
    return out


# --------------------------------------------------------------------------
# Blazers
# --------------------------------------------------------------------------

#: fit -> how far a blazer's hem reaches from its center line.
BLAZER_HEM = {"slim": 78, "regular": 86, "plus": 95}
_SHIELD = "M43,93 Q54,97 65,93 L65,107 Q64,118 54,124 Q44,118 43,107 Z"


def school_blazer(
    paint: str, fill: Fill, label: str | None, fit: str = "regular", badge: str = "outline"
) -> list[str]:
    """A single-breasted school blazer laid flat: notched lapels over its satin lining, two
    buttons, two flap pockets and a chest pocket, with a stitched shield where the school's badge
    is sewn when the style is badge-ready."""
    hem = BLAZER_HEM[fit]
    lay = Lay(1.2, 36)
    seam = _seam(fill.base)
    foot, low, waist = 250, 134, hem - 6
    inside = _tint(fill.base, 0.24) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    arm = "M-84,20 Q-110,30 -118,76 Q-124,150 -137,228 Q-120,238 -100,235 Q-90,170 -76,100 Z"
    left = f"M34,4 L88,20 Q83,60 {waist},106 L{hem},{foot - 6} Q{hem * 0.5:.0f},{foot + 3} 4,{foot} L-5,{low} L30,60 Z"
    right = f"M-34,4 L-88,20 Q-83,60 {-waist},106 L{-hem},{foot - 6} Q{-hem * 0.6:.0f},{foot + 3} -22,{foot} Q0,{foot - 4} 5,{foot - 26} L5,{low} L-30,60 Z"
    lining = f"M-36,2 Q0,14 36,2 L32,60 L0,{low + 4} L-32,60 Z"
    lapel = f"M-33,2 Q-32,60 5,{low} Q-30,104 -45,68 L-55,46 L-44,44 L-48,32 Z"
    collar = "M-31,-6 Q-46,4 -54,28 L-46,40 L-30,36 Q-28,18 0,12 L0,4 Q-22,4 -31,-6 Z"
    pockets = []
    for side in (-1, 1):
        x0, x1 = side * 26, side * (hem - 20)
        flap = f"M{x0},172 L{x1},170 L{x1 + side},186 Q{(x0 + x1) / 2},192 {x0},188 Z"
        pockets.append(
            _g(
                "pocket",
                _dim(
                    lay.d(f"M{x0},176 L{x1},174 L{x1 + side},191 Q{(x0 + x1) / 2},197 {x0},193 Z"),
                    0.2,
                ),
                _cloth(lay.d(flap), paint, "flannel", width=SEWN),
            )
        )
    out = [
        _ground(lay.xy(0, foot)[1]),
        _defs("flannel"),
        *[_cloth(d, paint, "flannel", "round") for d in lay.both(arm)],
        *[_dim(d, 0.11) for f in ("M-78,96 Q-98,98 -112,88 Q-98,106 -80,106 Z", "M-84,128 Q-104,136 -119,126 Q-104,144 -86,140 Z") for d in lay.both(f)],
        *[_highlight(d, 5, 0.22) for d in lay.both("M-108,58 Q-114,120 -124,196")],
        *[_button(*lay.xy(s * (109 - i * 0.6), 226 - i * 9), 2.6 * lay.k, _seam(fill.base, 0.5), "cuff-button") for s in (-1, 1) for i in range(2)],
        _path(lay.d(lining), inside, SEWN),
        _highlight(lay.d(f"M-14,30 Q-10,70 0,{low - 14} M10,26 Q12,60 4,{low - 30}"), 5, 0.24),
        _tag(lay, 18, 13),
        _cloth(lay.d(left), paint, "flannel"),
        _cloth(lay.d(right), paint, "flannel"),
    ]  # fmt: skip
    if _named(fill, "hem"):
        band = f"M{-hem + 1},{foot - 20} Q{-hem * 0.6:.0f},{foot - 11} -4,{foot - 14} L4,{foot - 14} Q{hem * 0.5:.0f},{foot - 11} {hem - 1},{foot - 20} L{hem},{foot - 6} Q{hem * 0.5:.0f},{foot + 3} 4,{foot} Q0,{foot - 7} -2,{foot - 10} Q-8,{foot - 1} -22,{foot} Q{-hem * 0.6:.0f},{foot + 3} {-hem},{foot - 6} Z"
        out.append(_path(lay.d(band), paint, 1.4, ' class="part-hem"'))
    out += [
        *[_line(d, 1.5, ' stroke-opacity=".8"', seam) for d in lay.both("M-40,112 Q-36,140 -42,168")],
        *[_dim(d, 0.1) for d in lay.both(f"M-58,{foot - 2} Q-60,214 -50,196 Q-50,222 -44,{foot} Z")],
        _highlight(lay.d(f"M-70,112 Q-66,140 -72,166 M{-hem + 8},{foot - 14} L{-hem + 12},204"), 5, 0.22),
        *pockets,
        _g("chest-pocket", _cloth(lay.d("M37,83 L71,79 L71,86 L37,90 Z"), paint, "flannel", width=1.8), _line(lay.d("M37,89 L37,127 Q54,133 71,125 L71,85"), 1.6, "", seam), _stitch(lay.d("M40,91 L40,124 Q54,129 68,122 L68,87"), fill.base, 1.0)),
    ]  # fmt: skip
    if badge == "outline":
        out.append(
            _g(
                "badge",
                _line(lay.d(_SHIELD), 3.4, "", _shade(GOLD, 0.45)),
                _line(lay.d(_SHIELD), 2, ' stroke-dasharray="4 2"', GOLD),
            )
        )
    out.append(
        _g(
            "lapel",
            *[
                _dim(lay.d(f"M-30,8 L8,{low + 3} Q-30,112 -49,72 L-59,50 Z", flip), 0.18)
                + _cloth(lay.d(lapel, flip), paint, "flannel", width=2.4)
                for flip in SIDES
            ],
            _path(
                lay.d("M-31,-6 Q0,-14 31,-6 Q24,8 0,12 Q-24,8 -31,-6 Z"),
                _shade(fill.base, 0.25),
                SEWN,
            ),
            *[_cloth(d, paint, "flannel", width=2.4) for d in lay.both(collar)],
            _line(lay.d("M0,4 L0,12"), 1.4, "", seam),
        )
    )
    out += [
        _button(*lay.xy(0, v), 5.4 * lay.k, _seam(fill.base, 0.5)) for v in (low + 10, low + 44)
    ]
    return out


# --------------------------------------------------------------------------
# Socks and tights
# --------------------------------------------------------------------------

#: height -> the leg's length above the heel, in units a sock's leg is 60 across.
SOCK_LEG = {"ankle": 62, "knee": 262}
#: height -> how far its calf swells, and how deep its ribbed cuff is.
SOCK_CUT = {"ankle": (0, 22), "knee": (5, 26)}
#: height -> where the two socks of a pair lie, and where the one sock of a pack's pair does.
SOCK_PAIR = {
    "ankle": (Lay(1.7, 110, 60), Lay(1.7, 76, 110)),
    "knee": (Lay(1.0, 34, 118), Lay(1.0, 34, 180)),
}
SOCK_ALONE = {"ankle": Lay(2.0, 110, 60), "knee": Lay(1.0, 34, 118)}


def _sock(paint: str, fill: Fill, height: str, lay: Lay) -> str:
    """One knitted sock lying on its side: a ribbed cuff, stitches down the leg and along the
    foot, and a turned heel and toe."""
    up = SOCK_LEG[height]
    calf, cuff = SOCK_CUT[height]
    sole = up + 64
    shape = f"M0,2 L60,2 Q{61 + calf},{up * 0.3:.0f} 58,{up - 6} Q60,{up + 12} 78,{up + 18} L126,{up + 26} Q152,{up + 32} 148,{up + 52} Q142,{sole + 6} 114,{sole + 2} L34,{sole - 6} Q-2,{up + 50} 0,{up + 8} Q{-calf},{up * 0.4:.0f} 0,2 Z"
    heel = f"M0,{up + 4} Q0,{up + 50} 34,{sole - 6} L48,{sole - 5} Q42,{up + 22} 0,{up + 4} Z"
    toe = f"M112,{up + 24} L126,{up + 26} Q152,{up + 32} 148,{up + 52} Q142,{sole + 6} 114,{sole + 2} L106,{sole + 1} Q96,{up + 44} 112,{up + 24} Z"
    band = f"M-1,0 L61,0 L61,{cuff} L-1,{cuff} Z"
    ribs = " ".join(f"M{x},3 L{x},{cuff - 2}" for x in range(5, 60, 6))
    seam = _seam(fill.base)
    patch = _tint(fill.base, 0.14) if _is_dark(fill.base) else _shade(fill.base, 0.16)
    wrinkles = [
        f"M58,{up - 8} Q36,{up - 2} 20,{up - 8} Q38,{up + 6} 60,{up + 2} Z",
        f"M6,{up - 22} Q28,{up - 16} 46,{up - 22} Q26,{up - 9} 5,{up - 14} Z",
    ]
    lit = f"M14,{cuff + 8} Q{11 - calf},{up * 0.55:.0f} 13,{up - 8} M70,{up + 28} L104,{up + 34}"
    return _g(
        "sock",
        _cloth(lay.d(shape), paint, "knit", "round"),
        *[_dim(lay.d(w), 0.13) for w in wrinkles],
        _path(
            lay.d(heel),
            patch,
            1.6,
            ' class="part-heel"',
        ),
        _path(
            lay.d(toe),
            patch,
            1.6,
            ' class="part-toe"',
        ),
        _highlight(lay.d(lit), 6 * lay.k, 0.26),
        _cloth(lay.d(band), paint, "knit", "round", width=SEWN),
        _g("rib", _line(lay.d(ribs), 1.6, ' stroke-opacity=".6"', seam)),
    )


def _tights(paint: str, fill: Fill, lay: Lay) -> str:
    """Knitted tights laid flat at full length: a ribbed waistband over two legs, with a toe patch
    on each foot."""
    leg = "M0,14 L48,14 Q54,50 51,96 Q48,170 43,232 Q42,246 45,262 Q50,284 38,292 Q26,296 21,284 Q14,262 14,236 Q9,160 3,78 Z"
    toe = "M44,270 Q47,287 38,292 Q26,296 21,284 L19,276 Q32,264 44,270 Z"
    hollows = "M12,150 Q22,156 34,152 Q22,161 12,157 Z", "M15,240 Q28,247 42,238 Q30,254 16,247 Z", "M4,62 Q22,58 36,66 Q20,66 4,72 Z"  # fmt: skip
    seam = _seam(fill.base)
    patch = _tint(fill.base, 0.14) if _is_dark(fill.base) else _shade(fill.base, 0.16)
    out = []
    for flip in SIDES:
        out += [
            _cloth(lay.d(leg, flip), paint, "knit", "round"),
            _path(lay.d(toe, flip), patch, 1.4),
            *[_dim(lay.d(h, flip), 0.13) for h in hollows],
            _highlight(lay.d("M20,40 Q26,84 24,132 M23,180 L25,222", flip), 5, 0.26),
        ]
    band = "M-48,1 Q0,7 48,1 L50,24 Q0,31 -50,24 Z"
    ribs = " ".join(
        f"M{u},{6 - (u / 24) ** 2:.1f} L{u * 1.03:.1f},{26 - (u / 24) ** 2:.1f}"
        for u in range(-44, 45, 5)
    )
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    return "".join(
        (
            *out,
            _path(lay.d("M-46,2 Q0,-6 46,2 Q0,9 -46,2 Z"), inside, LW_DETAIL),
            _cloth(lay.d(band), paint, "knit", width=2.4),
            _g("rib", _line(lay.d(ribs), 1.6, ' stroke-opacity=".6"', seam)),
        )
    )


def school_socks(
    paint: str, fill: Fill, label: str | None, height: str = "ankle", lone: str = ""
) -> list[str]:
    """School hosiery by ``height``: a pair of ankle or knee socks, or tights. ``lone`` is one
    sock for each pair of a pack (:mod:`pack_copies`): ankle socks fan, and knee socks and tights,
    which are long, lie side by side."""
    named = f"height-{height}"
    if height == "tights":
        lay = Lay(1.1, 34)
        tights = [
            _ground(lay.xy(0, 292)[1], rx=40),
            _defs("knit"),
            _g(named, _tights(paint, fill, lay)),
        ]
        return pack_copies.abreast(1.04, tights) if lone else tights
    if lone:
        first = SOCK_ALONE[height]
        socks = [_sock(paint, fill, height, first)]
    else:
        first, other = SOCK_PAIR[height]
        socks = [_sock(paint, fill, height, lay) for lay in (other, first)]
    middle, foot = first.xy(74, SOCK_LEG[height] + 64)
    drawn = [
        _ground(foot, middle, 50),
        _defs("knit"),
        _g(named, *socks),
    ]
    return pack_copies.abreast(0.47, drawn) if lone and height == "knee" else drawn


SHAPES = {
    "school_trousers": school_trousers, "school_skirt": school_skirt,
    "school_pinafore": school_pinafore, "school_shirt": school_shirt,
    "school_polo": school_polo, "school_socks": school_socks,
    "school_blazer": school_blazer, "pe_shorts": pe_shorts,
}  # fmt: skip
