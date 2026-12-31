"""School uniform laid flat, folded or in its pack, lit and in its own cloth (gen#1204).

:mod:`kit_school` names the eight shapes and their params; this module draws them. A garment is
drawn in units of its own: 0 across is its center line, 0 down is its top. A :class:`Lay` puts
those units on the sheet, so each garment keeps its proportions whatever size it is drawn at.

Every outline is in the kit's ink, which a house style redraws in its brand's own hand (gen#849).
A dark cloth hides that ink, so a fine light line runs inside it too. A garment is shown alone:
nothing is worn under it and nobody wears it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail import ground_shadow, pack_copies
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

Point = tuple[float, float]

#: The outline of a garment's pieces, and of a part sewn on one.
OUTLINE, SEWN = 2.8, 2.0
GOLD = "#d6b56a"
STEEL = "#c3c8ce"
LABEL = "#f6f3ea"


class Lay(NamedTuple):
    """Where a garment's units lie on the sheet: its center line at ``x``, its top at ``y``, ``k``
    sheet units to one of its own."""

    k: float
    y: float
    x: float = 200

    def xy(self, u: float, v: float) -> Point:
        return self.x + u * self.k, self.y + v * self.k

    def d(self, path: str, flip: bool = False) -> str:
        """``path``, absolute commands with ``u,v`` pairs, on the sheet; ``flip`` on the
        garment's other side."""
        out = []
        for tok in path.split():
            letter = tok[0] if tok[0].isalpha() else ""
            if "," in tok:
                u, v = (float(n) for n in tok[len(letter) :].split(","))
                x, y = self.xy(-u if flip else u, v)
                out.append(f"{letter}{x:.1f},{y:.1f}")
            else:
                out.append(tok)
        return " ".join(out)

    def both(self, path: str) -> tuple[str, str]:
        return self.d(path), self.d(path, True)


#: A mirrored piece on the garment's right side, then on its left (``Lay.d``'s ``flip``).
SIDES = (True, False)

# --------------------------------------------------------------------------
# Cloth
# --------------------------------------------------------------------------


def _is_dark(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 270


def _seam(color: str, t: float = 0.42) -> str:
    """The color a seam shows in on ``color``: lighter on a dark cloth, else darker."""
    return _tint(color, t * 0.75) if _is_dark(color) else _shade(color, t)


#: cloth -> the edge of its repeat, and the strokes in it as (path, width, color, opacity).
_WEAVES = {
    "twill": (5, (("M-1,6 L6,-1", 0.9, "#000000", 0.16), ("M-1,3.5 L3.5,-1 M1.5,6 L6,1.5", 0.6, "#ffffff", 0.14))),
    "pique": (7, (("M3.5,.8 L6,3.5 L3.5,6.2 L1,3.5 Z", 0.8, "#000000", 0.17), ("M1.6,3 L3.4,1.4", 0.8, "#ffffff", 0.4))),
    "poplin": (4, (("M0,2 L4,2 M2,0 L2,4", 0.5, "#000000", 0.08),)),
    "flannel": (11, (("M2,3 L5,4 M7,8 L10,7 M8,2 L9,4", 0.9, "#000000", 0.16), ("M3,8 L5,10 M9,5 L11,4", 0.9, "#ffffff", 0.16))),
    "jersey": (6, (("M1,1 L3,4 L5,1 M1,5.5 L1,6", 0.7, "#000000", 0.13),)),
    "knit": (6, (("M0,0 Q1.5,3 0,6 M3,0 Q4.5,3 3,6", 0.8, "#000000", 0.15), ("M1.8,0 Q3,3 1.8,6", 0.7, "#ffffff", 0.2))),
}  # fmt: skip


def _light(gid: str, lit: float, dark: float, across: bool = False) -> str:
    """A light at the upper left and a shade at the lower right, or ``across`` a round part."""
    start = ("#000000", dark * 0.45) if across else ("#ffffff", lit)
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="{0.1 if across else 0.65}">'
        f'<stop offset="0" stop-color="{start[0]}" stop-opacity="{start[1]:.3g}"/>'
        f'<stop offset=".28" stop-color="#ffffff" stop-opacity="{lit if across else lit * 0.5:.3g}"/>'
        '<stop offset=".54" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:.3g}"/></linearGradient>'
    )


def _defs(*weaves: str) -> str:
    """The lights and the ``weaves`` a garment is painted with."""
    out = [_light("school-light", 0.32, 0.24), _light("school-round", 0.26, 0.3, True)]
    for kind in weaves:
        edge, strokes = _WEAVES[kind]
        drawn = "".join(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-opacity="{o}"/>'
            for d, w, color, o in strokes
        )
        out.append(
            f'<pattern id="school-{kind}" width="{edge}" height="{edge}" '
            f'patternUnits="userSpaceOnUse">{drawn}</pattern>'
        )
    return f"<defs>{''.join(out)}</defs>"


def _cloth(
    d: str, paint: str, weave: str, light: str = "light", cls: str = "", width: float = OUTLINE
) -> str:
    """One piece of a garment, in its paint and weave, under a light."""
    out = [_path(d, paint, width, f' class="{cls}"' if cls else "")]
    out += [f'<path d="{d}" fill="url(#school-{name})"/>' for name in (weave, light)]
    if paint.startswith("#") and _is_dark(paint):
        out.append(_line(d, 1.1, "", _seam(paint)))
    return "".join(out)


def _stitch(d: str, color: str, width: float = 1.2) -> str:
    return _line(d, width, ' stroke-dasharray="4 3"', _seam(color))


def _g(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">{"".join(parts)}</g>'


def _ground(foot: float, x: float = 200, rx: float = 120) -> str:
    return ground_shadow.ellipse(x, foot, rx, 9)


def _button(x: float, y: float, r: float, color: str, cls: str = "button") -> str:
    """A sewn button with its four holes and a glint."""
    holes = " ".join(
        f"M{x + i * r * 0.3:.1f},{y + j * r * 0.3:.1f} h.1" for i in (-1, 1) for j in (-1, 1)
    )
    return _g(
        cls,
        f'<circle cx="{x + 0.8:.1f}" cy="{y + 1.6:.1f}" r="{r * 1.08:.1f}" fill="#000000" fill-opacity=".22"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.68:.1f}" fill="none" stroke="#000000" stroke-opacity=".3" stroke-width=".9"/>',
        _line(holes, 1.3, "", _shade(color, 0.6)),
        _highlight(
            f"M{x - r * 0.7:.1f},{y:.1f} Q{x - r * 0.5:.1f},{y - r * 0.6:.1f} {x:.1f},{y - r * 0.7:.1f}",
            1.3,
            0.8,
        ),
    )


def _tag(lay: Lay, v: float, w: float = 13) -> str:
    """The woven size label sewn in the back of the neck or waist, with no size on it."""
    return _path(lay.d(f"M{-w},{v} L{w},{v} L{w},{v + 11} L{-w},{v + 11} Z"), LABEL, 1) + _line(
        lay.d(f"M{-w + 4},{v + 4} L{w - 4},{v + 4} M{-w + 4},{v + 7} L{w - 8},{v + 7}"), 0.9
    )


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
# Skirts and pinafores
# --------------------------------------------------------------------------


def _pleats(
    lay: Lay,
    fill: Fill,
    top: tuple[float, float],
    hem: tuple[float, float, float],
    n: int,
    only: slice = slice(None),
) -> str:
    """Knife pleats: ``n - 1`` folds from ``top`` (its half-width and height) down to ``hem`` (its
    half-width, height and how far its middle hangs lower), each with its shaded underlay."""
    (w0, v0), (w1, v1, sag) = top, hem
    out = []
    for i in list(range(1, n))[only]:
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 0.36) / n
        end, far = v1 + sag * (1 - a * a) - 1, v1 + sag * (1 - b * b) - 1
        fold = f"M{w0 * a:.1f},{v0} L{w1 * a:.1f},{end:.1f}"
        c = -1 + 2 * (i - 0.3) / n
        out.append(
            _g(
                "pleat",
                _dim(lay.d(f"{fold} L{w1 * b:.1f},{far:.1f} Z"), 0.2),
                _line(lay.d(fold), 1.7, "", _seam(fill.base)),
                _highlight(lay.d(f"M{w0 * c:.1f},{v0 + 10} L{w1 * c:.1f},{end - 8:.1f}"), 2.2, 0.2),
            )
        )
    return "".join(out)


#: (style, length) -> half the waist, half the hem and the length of a skirt, in its units.
SKIRTS = {
    ("pleated", "knee"): (62, 106, 200), ("pleated", "midi"): (58, 106, 250),
    ("a_line", "knee"): (62, 101, 196), ("a_line", "midi"): (58, 98, 250),
    ("kilt", "knee"): (64, 96, 196), ("kilt", "midi"): (60, 94, 250),
}  # fmt: skip


def school_skirt(
    paint: str, fill: Fill, label: str | None, style: str = "pleated", length: str = "knee"
) -> list[str]:
    """A school skirt laid flat: knife pleats all round, a plain A-line with darts and a side zip,
    or a wrapped kilt with leather straps, a fringed edge and its pin."""
    waist, hem, long = SKIRTS[style, length]
    lay = Lay(326 / long, 34)
    sag = 9
    seam = _seam(fill.base)
    band_foot = 21
    body = f"M{-waist},16 L{waist},16 Q{waist + 8},{long * 0.36:.0f} {hem},{long - 6} Q0,{long + 2 * sag - 6} {-hem},{long - 6} Z"
    out = [
        _ground(lay.xy(0, long)[1]),
        _defs("twill"),
        _g(f"hem-{length}", _cloth(lay.d(body), paint, "twill")),
    ]
    if style == "pleated":
        out.append(_pleats(lay, fill, (waist, band_foot), (hem, long - 6, sag), 13))
    elif style == "a_line":
        for flip in SIDES:
            out.append(
                _line(
                    lay.d(f"M{waist * 0.5},{band_foot + 2} L{waist * 0.56},{band_foot + 34}", flip),
                    1.6,
                    "",
                    seam,
                )
            )
            out.append(
                _dim(
                    lay.d(
                        f"M{waist * 0.5},{band_foot + 2} L{waist * 0.56},{band_foot + 34} L{waist * 0.62},{band_foot + 2} Z",
                        flip,
                    ),
                    0.14,
                )
            )
        drape = (f"M-34,{long - 4} Q-36,{long * 0.6:.0f} -24,{long * 0.4:.0f} Q-28,{long * 0.7:.0f} -12,{long - 2} Z",
                 f"M30,{long - 2} Q28,{long * 0.62:.0f} 20,{long * 0.42:.0f} Q34,{long * 0.66:.0f} 52,{long - 5} Z")  # fmt: skip
        out += [_dim(lay.d(d), 0.12) for d in drape]
        out.append(
            _highlight(
                lay.d(
                    f"M-46,{long - 24} Q-46,{long * 0.6:.0f} -38,{long * 0.34:.0f} M12,{long - 20} L10,{long * 0.5:.0f}"
                ),
                6,
                0.2,
            )
        )
        out.append(
            _stitch(
                lay.d(f"M{-hem + 2},{long - 16} Q0,{long + 2 * sag - 16} {hem - 2},{long - 16}"),
                fill.base,
            )
        )
        zipped = (
            f"M{waist - 5},{band_foot} Q{waist + 1},{band_foot + 22} {waist + 5},{band_foot + 46}"
        )
        out += [
            _line(lay.d(zipped), 5, "", _shade(fill.base, 0.5)),
            _line(lay.d(zipped), 2.2, ' stroke-dasharray="1.8 1.6"', "#d5d9dd"),
        ]
    else:
        out.append(_kilt(lay, paint, fill, waist, hem, long, sag))
    band = f"M{-waist},2 Q0,11 {waist},2 L{waist + 1},{band_foot} Q0,{band_foot + 9} {-waist - 1},{band_foot} Z"
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    out += [
        _path(
            lay.d(f"M{-waist + 2},3 Q0,-7 {waist - 2},3 Q0,12 {-waist + 2},3 Z"), inside, LW_DETAIL
        ),
        _tag(lay, -1, 9),
        _g(
            "waistband",
            _cloth(lay.d(band), paint, "twill", cls="part-waistband", width=2.4),
            _stitch(
                lay.d(
                    f"M{-waist + 2},{band_foot - 4} Q0,{band_foot + 5} {waist - 2},{band_foot - 4}"
                ),
                fill.base,
                1.0,
            ),
        ),
    ]
    if style == "kilt":
        out += _kilt_strap(lay, waist)
    else:
        out.append(_button(*lay.xy(waist - 8, 12.5), 3.8 * lay.k, _seam(fill.base, 0.55)))
    return out


def _kilt(
    lay: Lay, paint: str, fill: Fill, waist: float, hem: float, long: float, sag: float
) -> str:
    """A kilt's pleats at the back of the wrap, its plain front apron beside them, the fringe down
    the apron's edge, and the pin."""
    top, foot = -waist * 0.3, -hem * 0.3
    end = long - 6 + sag * (1 - (foot / hem) ** 2)
    apron = f"M{top:.1f},16 L{waist},16 Q{waist + 8},{long * 0.36:.0f} {hem},{long - 6} Q{hem * 0.4:.0f},{long + sag * 1.4 - 5:.0f} {foot:.1f},{end:.1f} Z"
    ticks = []
    for i in range(1, 36):
        t = i / 36
        x, y = top + (foot - top) * t, 22 + (end - 22) * t
        ticks.append(f"M{x + 1:.1f},{y:.1f} L{x - 6:.1f},{y + 2.5:.1f}")
    fringe = " ".join(ticks)
    behind = _pleats(lay, fill, (waist, 21), (hem, long - 6, sag), 24, slice(0, 8))
    drape = f"M{hem * 0.3:.0f},{long} Q{hem * 0.28:.0f},{long * 0.6:.0f} 18,{long * 0.4:.0f} Q{hem * 0.36:.0f},{long * 0.66:.0f} {hem * 0.5:.0f},{long - 2} Z"
    shade = lay.d(
        f"M{top:.1f},22 L{foot:.1f},{end:.1f} L{foot - 13:.1f},{end - 1:.1f} L{top - 7:.1f},22 Z"
    )
    x, y = lay.xy(foot * 0.6 + top * 0.4 + 9, long * 0.62)
    k = lay.k
    pin = f"M{x:.1f},{y:.1f} L{x + 2 * k:.1f},{y + 40 * k:.1f} M{x + 7 * k:.1f},{y + 2 * k:.1f} L{x + 8 * k:.1f},{y + 39 * k:.1f} M{x:.1f},{y:.1f} Q{x + 3 * k:.1f},{y - 9 * k:.1f} {x + 7 * k:.1f},{y + 2 * k:.1f} M{x + 2 * k:.1f},{y + 40 * k:.1f} Q{x + 5 * k:.1f},{y + 47 * k:.1f} {x + 8 * k:.1f},{y + 39 * k:.1f}"
    return "".join(
        (
            behind,
            _dim(shade, 0.22),
            _g("fringe", _line(lay.d(fringe), 2.4, "", INK), _line(lay.d(fringe), 1.4, "", _tint(fill.base, 0.25))),
            _cloth(lay.d(apron), paint, "twill"),
            _dim(lay.d(drape), 0.12),
            _highlight(lay.d(f"M6,{long * 0.3:.0f} L8,{long - 26}"), 6, 0.18),
            _stitch(lay.d(f"M{top + 5:.1f},26 L{foot + 6:.1f},{end - 3:.1f}"), fill.base),
            _g("kilt-pin", _line(pin, 4.4 * k / 1.6), _line(pin, 2.6 * k / 1.6, "", GOLD), _highlight(f"M{x + 0.2 * k:.1f},{y + 4 * k:.1f} L{x + 1.4 * k:.1f},{y + 30 * k:.1f}", 1, 0.8)),
        )
    )  # fmt: skip


def _kilt_strap(lay: Lay, waist: float) -> list[str]:
    """The leather strap and buckle that fasten a kilt's apron at the waist."""
    x, y = lay.xy(waist - 22, 13.5)
    k = lay.k
    strap = f"M{x - 12 * k:.1f},{y - 4 * k:.1f} L{x + 21 * k:.1f},{y - 6 * k:.1f} L{x + 21 * k:.1f},{y + 3 * k:.1f} L{x - 12 * k:.1f},{y + 5 * k:.1f} L{x - 16 * k:.1f},{y + 0.5 * k:.1f} Z"
    frame = f"M{x - 1 * k:.1f},{y - 7 * k:.1f} L{x + 9 * k:.1f},{y - 7.6 * k:.1f} L{x + 9 * k:.1f},{y + 6 * k:.1f} L{x - 1 * k:.1f},{y + 6.6 * k:.1f} Z"
    return [
        _g(
            "strap-buckle",
            _path(strap, "#3a2a22", 1.4),
            _line(frame, 4),
            _line(frame, 2.2, "", STEEL),
        ),
    ]


def school_pinafore(
    paint: str, fill: Fill, label: str | None, style: str = "pinafore"
) -> list[str]:
    """A sleeveless school dress laid flat, alone: a pinafore has a squared bib between two
    buttoned straps, a jumper dress a scoop neck cut in its own bodice; both have a pleated
    skirt."""
    lay = Lay(1.36, 36)
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    seam = _seam(fill.base)
    waist, hem, joint, long = 72, 118, 104, 236
    skirt = f"M{-waist},{joint - 4} L{waist},{joint - 4} Q{waist + 14},{joint + 34} {hem},{long - 5} Q0,{long + 13} {-hem},{long - 5} Q{-waist - 14},{joint + 34} {-waist},{joint - 4} Z"
    out = [
        _ground(lay.xy(0, long)[1]),
        _defs("twill"),
        _cloth(lay.d(skirt), paint, "twill"),
        _pleats(lay, fill, (waist, joint + 6), (hem - 2, long - 5, 9), 11),
    ]
    if style == "pinafore":
        back = f"M-50,26 Q0,34 50,26 Q54,62 {waist - 2},76 L{waist},{joint} L{-waist},{joint} L{-waist + 2},76 Q-54,62 -50,26 Z"
        out += [_path(lay.d(back), inside, SEWN), _dim(lay.d(back), 0.12)]
        front = "M-52,42 Q-55,10 -46,2 Q-38,-5 -28,2 Q-35,12 -32,42 L-32,54 L-42,61 L-52,54 Z"
        out += [
            _path(d, inside, SEWN)
            for d in lay.both("M-46,2 Q-38,-5 -28,2 Q-20,12 -18,34 L-36,34 Q-34,14 -46,2 Z")
        ]
        bib = f"M-52,38 L52,38 Q54,64 {waist},78 L{waist + 1},{joint} Q0,{joint + 8} {-waist - 1},{joint} L{-waist},78 Q-54,64 -52,38 Z"
        out.append(
            _g(
                "bib",
                _cloth(lay.d(bib), paint, "twill"),
                _stitch(
                    lay.d(f"M-48,43 L48,43 Q50,66 {waist - 4},82 M-48,43 Q-50,66 {-waist + 4},82"),
                    fill.base,
                ),
                _dim(
                    lay.d(
                        f"M-30,{joint} Q-34,82 -26,70 Q-24,86 -18,{joint + 2} Z M26,{joint + 2} Q26,84 20,68 Q34,82 38,{joint} Z"
                    ),
                    0.12,
                ),
                _highlight(lay.d("M-40,52 Q-42,74 -50,92"), 5, 0.22),
            )
        )
        if fill.detail:
            out.append(_path(" ".join(lay.both(front)), paint, 1, ' class="part-straps"'))
        out += [_g("strap", _cloth(d, paint, "twill", "round", width=2.4)) for d in lay.both(front)]
        out += [_button(*lay.xy(u, 47), 5 * lay.k, _seam(fill.base, 0.55)) for u in (-42, 42)]
    else:
        nape = "M-34,2 Q0,14 34,2 L38,40 Q0,70 -38,40 Z"
        out += [_path(lay.d(nape), inside, SEWN), _tag(lay, 13, 10)]
        front = f"M-34,1 L-56,8 Q-46,44 {-waist - 2},66 L{-waist},{joint} Q0,{joint + 8} {waist},{joint} L{waist + 2},66 Q46,44 56,8 L34,1 Q34,52 0,53 Q-34,52 -34,1 Z"
        strap = (
            "M-34,1 L-56,8 Q-52,26 -56,42 L-28,42 Q-34,26 -34,1 Z",
            "M34,1 L56,8 Q52,26 56,42 L28,42 Q34,26 34,1 Z",
        )
        out.append(_cloth(lay.d(front), paint, "twill"))
        if fill.detail:
            out.append(_path(lay.d(" ".join(strap)), paint, 1, ' class="part-straps"'))
        out += [
            _g(
                "scoop",
                _line(lay.d("M-34,1 Q-34,52 0,53 Q34,52 34,1"), 2.6),
                _stitch(lay.d("M-38,3 Q-38,57 0,57 Q38,57 38,3"), fill.base),
            ),
            *[_stitch(d, fill.base) for d in lay.both(f"M-52,9 Q-42,46 {-waist + 2},70")],
            *[_line(d, 1.7, "", seam) for d in lay.both(f"M-46,40 Q-32,66 -34,{joint + 1}")],
            *[
                _dim(d, 0.13)
                for d in lay.both(
                    f"M-46,40 Q-32,66 -34,{joint + 1} L-28,{joint + 2} Q-26,66 -46,40 Z"
                )
            ],
            _highlight(lay.d("M-44,16 Q-40,36 -44,48 M-46,74 L-47,98"), 5, 0.22),
        ]
    out.append(
        _g("waist-seam", _line(lay.d(f"M{-waist},{joint} Q0,{joint + 8} {waist},{joint}"), 2.4),
           _stitch(lay.d(f"M{-waist + 1},{joint - 5} Q0,{joint + 3} {waist - 1},{joint - 5}"), fill.base))
    )  # fmt: skip
    return out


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
