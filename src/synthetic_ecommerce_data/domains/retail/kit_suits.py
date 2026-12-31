"""Mens tailoring laid flat, lit and in its own cloth (gen#215, redrawn in gen#1204).

==================  =====================================================  =================
shape               draws                                                  params
==================  =====================================================  =================
suit_jacket         a jacket on its lining, cut closer to the body as the   fit, lapel, buttons
                    fit narrows, with a notch, peak or shawl lapel
suit_trousers       pressed trousers folded over at the knee                fit
waistcoat           a V-neck waistcoat over its satin back                  fit, buttons
dinner_suit         a jacket with satin lapels beside its trousers, which   fit, lapel
                    have a satin side stripe
==================  =====================================================  =================

Every piece is cut in centimeters (:mod:`kit_suit_parts`), so a jacket is as long, and trousers as
narrow, as they are made. ``cloth`` is the record's own (:mod:`suit_looks`). The fit is stamped on
the body (``class="fit-slim"``), the lapel on the lapel group (``class="lapel-peak"``) and each
front button is a ``class="button"`` mark, so ``tests/test_retail_suits_215.py`` reads the record's
choice back from the drawing. :mod:`kit_suit_sets` draws the same pieces as sets, and
:mod:`kit_formal_accessories` what is worn with them. A shape prints no size: a trouser leg and a
jacket length are SKU sizes (gen#206).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import itertools
import math
from collections.abc import Callable
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail import kit_suit_parts as parts
from synthetic_ecommerce_data.domains.retail.ground_shadow import ellipse
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_suit_parts import Lay, Point, group, piece

FITS = ("slim", "tailored", "regular")
LAPELS = ("notch", "peak", "shawl")
BUTTON_COUNTS = ("4", "5", "6")
SATIN = "#1b1d22"
#: The part of the sheet one garment is drawn in: left, top, right, bottom.
BOX = (30.0, 31.0, 370.0, 361.0)


class Cut(NamedTuple):
    """Half of a jacket's chest, waist and hem, and its length and half its shoulders, in cm."""

    chest: float
    waist: float
    hem: float
    length: float = 74.0
    shoulder: float = 22.5


#: fit -> the cut of the jacket.
JACKETS = {
    "slim": Cut(25.0, 21.6, 25.2),
    "tailored": Cut(26.2, 23.4, 26.6),
    "regular": Cut(27.6, 25.6, 28.2),
}
#: The cut of a woman's jacket: a nipped waist over a wider hem.
WOMENS = Cut(24.0, 20.4, 25.2, 69.0, 20.6)
#: fit -> how wide one trouser leg is at the knee and at the hem, in cm.
LEGS = {"slim": (19.5, 16.5), "tailored": (21.8, 19.5), "regular": (24.0, 22.5)}
#: The same, of a woman's trouser suit.
WOMENS_LEGS = {"slim": (18.0, 15.0), "straight": (22.0, 21.0), "wide": (26.5, 30.0)}


def lining_color(base: str) -> str:
    return _tint(base, 0.24) if parts.is_dark(base) else _shade(base, 0.42)


# --------------------------------------------------------------------------
# The jacket
# --------------------------------------------------------------------------


#: How a front fastens: its edge past the center line, where its lapels start, and its buttons as
#: (across, down) in cm.
class Front(NamedTuple):
    edge: float
    break_: float
    buttons: tuple[Point, ...]


FRONTS = {
    "1": Front(1.8, 44.0, ((0, 46.5),)),
    "2": Front(1.8, 40.0, ((0, 42.5), (0, 53.0))),
    "3": Front(1.8, 32.0, ((0, 34.5), (0, 43.8), (0, 53.0))),
    "double": Front(9.0, 39.0, ((-7, 42.5), (7, 42.5), (-7, 53.0), (7, 53.0))),
    "collarless": Front(1.8, 11.0, ((0, 14.0), (0, 27.0), (0, 40.0), (0, 53.0))),
}
_SLEEVE = "Q-28,6 -30,17 Q-33.5,38 -36.6,60.5 Q-29.6,64.6 -22.6,63 Q-24.2,42 -{under},27 Q-21,14 -{shoulder},4.2 Z"


def _panel(cut: Cut, front: Front, square: bool) -> str:
    """The front panel on the right of the picture, its edge past the center line."""
    chest, waist, hem, end, shoulder = cut
    x, top = -front.edge, front.break_
    side = (
        f"L{shoulder},4.5 Q{shoulder - 2.4},14 {chest},25 Q{waist + 0.3},35 {waist},44 "
        f"Q{waist + 0.4},56 {hem},{end - 1.5}"
    )
    foot = (
        f"Q8,{end + 1} {x},{end}"
        if square
        else f"Q18,{end + 0.6} 9.5,{end} Q2.4,{end - 1} {x},{end - 18}"
    )
    neck = "Q6,9.6 " if top < 20 else "L"  # round, or straight under the lapel
    return f"M7.5,0.5 {side} {foot} L{x},{top} {neck}7.5,0.5 Z"


def _hem_band(cut: Cut, front: Front, square: bool) -> str:
    """The foot of the panel, 7 cm deep, for a hem named in its own color."""
    end, x = cut.length, -front.edge
    side = f"M{cut.hem - 0.5},{end - 8.5} L{cut.hem},{end - 1.5}"
    if square:
        return f"{side} Q8,{end + 1} {x},{end} L{x},{end - 7} Q8,{end - 6} {cut.hem - 0.5},{end - 8.5} Z"
    return f"{side} Q18,{end + 0.6} 9.5,{end} Q5,{end - 0.8} 2,{end - 7.4} Q10,{end - 6} {cut.hem - 0.5},{end - 8.5} Z"


def _lapel(kind: str, front: Front) -> tuple[str, ...]:
    """The parts of the right lapel, the under one first: the lapel, then the collar."""
    x, low = -front.edge, front.break_ + 0.6
    if kind == "shawl":
        return (f"M5.5,-1.8 Q13.4,0 15.2,12 Q15.4,26 {x},{low} L6.6,2 L4.8,0.4 Z",)
    if kind == "peak":
        return (
            f"M6.4,5 L12.4,10 L19.4,5 Q18.6,24 {x},{low} L6.4,3 Z",
            "M5.5,-1.8 Q11,-0.6 14.4,7.4 L12.4,10 L6.4,5 Q6.2,2 4.8,0.4 Z",
        )
    return (
        f"M6.4,5 L12.6,10 L17.4,10.8 Q16.8,26 {x},{low} L6.4,3 Z",
        "M5.5,-1.8 Q11,-0.6 15.4,7 L12.6,10 L6.4,5 Q6.2,2 4.8,0.4 Z",
    )


def _sleeves(lay: Lay, paint: str, base: str, cloth: str, cut: Cut) -> list[str]:
    path = f"M-{cut.shoulder},4.2 " + _SLEEVE.format(under=cut.chest - 1, shoulder=cut.shoulder)
    out = []
    for flip in (False, True):
        out += piece(lay.d(path, flip), paint, base, cloth, round_=True)
        out += [
            _dim(lay.d("M-24.6,33 Q-29,36 -32.6,34 Q-29,38.6 -25,37 Z", flip), 0.12),
            _dim(lay.d("M-24.4,40 Q-29,42 -33,40 Q-29,45 -24.4,43.4 Z", flip), 0.09),
            _line(lay.d("M-26.4,63.6 Q-27.4,52 -29,44", flip), 0.9, ' stroke-opacity=".5"', parts.seam(base)),
            *[parts.button(lay, (34.6 if flip else -34.6) + (0.35 * i if not flip else -0.35 * i), 59.6 - 1.75 * i, 0.72, parts.horn(base), "cuff-button") for i in range(4)],
        ]  # fmt: skip
    return out


def _pockets(lay: Lay, paint: str, base: str, cloth: str, dinner: bool) -> list[str]:
    """Two hip pockets, under flaps or (on a dinner jacket) in satin jets, and a chest welt."""
    out = []
    for flip in (False, True):
        if dinner:
            jet = lay.d("M9.5,51 L22.5,49.8 L22.6,51.6 L9.6,52.8 Z", flip)
            out.append(group("pocket", *piece(jet, SATIN, SATIN, "satin", width=1.3)))
            continue
        flap = "M9.4,50.6 L22.8,49.4 L23.4,54 Q23.4,55 22.2,55.2 L10.6,56.2 Q9.4,56.2 9.4,55 Z"
        out.append(group("pocket",
            parts.shade_under(lay, flap, flip),
            *piece(lay.d(flap, flip), paint, base, cloth, width=parts.SEWN),
            _line(lay.d("M9,49.8 L23,48.6", flip), 1.4, "", parts.seam(base))))  # fmt: skip
    welt = "M11,25.4 L20.4,23.6 L20.8,25.8 L11.4,27.6 Z"
    welted = piece(lay.d(welt), paint, base, cloth, width=1.5)
    return [*out, group("welt", parts.shade_under(lay, welt, drop=0.5), *welted)]


def jacket(
    lay: Lay,
    paint: str,
    fill: Fill,
    cloth: str,
    cut: Cut,
    lapel: str = "notch",
    fastening: str = "2",
    satin: bool = False,
) -> list[str]:
    """A tailored jacket laid flat, buttoned: its lining in the neck and under the cut-away front,
    set-in sleeves, both fronts, their lapels, darts, pockets and buttons."""
    base, front = fill.base, FRONTS[fastening]
    square = fastening == "double"
    inside, end = lining_color(base), cut.length
    back = f"M-7.5,0.5 Q0,3 7.5,0.5 L{cut.chest - 6},26 L{cut.hem - 3},{end - 3} L-{cut.hem - 3},{end - 3} L-{cut.chest - 6},26 Z"
    out = [
        *_sleeves(lay, paint, base, cloth, cut),
        *piece(lay.d(back), inside, inside, "satin", width=1.4),
        parts.label(lay, 0, 5.5),
        _path(lay.d("M-5.5,-1.8 Q0,-3.6 5.5,-1.8 L6.4,2.4 Q0,5 -6.4,2.4 Z"), _mix(base, inside, 0.4), 1.6),
        _line(lay.d("M-1.6,2.2 Q0,4.6 1.6,2.2"), 1.6, "", parts.seam(inside)),
    ]  # fmt: skip
    panel = _panel(cut, front, square)
    hem = fill.detail and fill.detail[0] == "hem"
    bands = [lay.d(_hem_band(cut, front, square), flip) for flip in (True, False)]
    facing = (SATIN, SATIN, "satin") if satin else (paint, base, cloth)
    turned = _lapel(lapel, front) if front.break_ > 20 else ()
    for flip in (True, False):
        own = piece(lay.d(panel, flip), paint, base, cloth)
        folds = f"M14.4,{end - 1} Q13,{end - 16} 15.5,57 Q17.6,{end - 16} 19,{end - 1} Z"
        own += [
            _dim(lay.d(f"M{cut.chest},25 Q{cut.waist - 5},36 {cut.waist - 5.5},50 Q{cut.waist - 3},38 {cut.waist + 0.2},42 Z", flip), 0.13),
            _dim(lay.d(folds, flip), 0.08),
            _line(lay.d("M15.4,29 Q13.6,40 14.4,49", flip), 1.1, ' stroke-opacity=".6"', parts.seam(base)),
            _highlight(lay.d(f"M{cut.shoulder - 3},7 Q{cut.shoulder - 4},16 {cut.chest - 5},27", flip), 1.0 * lay.k, 0.12),
            _highlight(lay.d(f"M12,30 Q9.6,44 11,{end - 6}", flip), 0.9 * lay.k, 0.12),
        ]  # fmt: skip
        if not flip:
            edge = f"M{-front.edge},{front.break_ + 1} L{-front.edge},{end - (1 if square else 18)}"
            own.insert(0, _dim(lay._replace(x=lay.x - 0.7 * lay.k).d(panel), 0.16))
            own.append(_line(lay._replace(x=lay.x + 0.6 * lay.k).d(edge), 0.9, ' stroke-dasharray="3 2.4" stroke-opacity=".7"', parts.seam(base)))  # fmt: skip
        out.append(group("panel", *own))
        rolled = []
        for part in turned:
            rolled += [parts.shade_under(lay, part, flip), *piece(lay.d(part, flip), *facing, width=2.0)]  # fmt: skip
        if turned:
            roll = f"M7.4,3 L{0.6 - front.edge},{front.break_ - 3}"
            rolled.append(_highlight(lay.d(roll, flip), 0.9 * lay.k, 0.4 if satin else 0.24))
            if satin:
                rolled.append(parts.sheen(lay.d(f"M12.6,14 Q12,24 5,{front.break_ - 7}", flip), 1.6 * lay.k, 0.2))  # fmt: skip
        out.append(group(f"lapel-{lapel}", *rolled) if turned else _facing(lay, base, flip))
    if hem:
        out.append(parts.trim("hem", " ".join(bands), paint))
    out += _pockets(lay, paint, base, cloth, satin)
    face = SATIN if satin else parts.horn(base)
    out.append(group(f"buttons-{len(front.buttons)}", *[parts.button(lay, u, v, 1.25, face) for u, v in front.buttons]))  # fmt: skip
    return out


def _facing(lay: Lay, base: str, flip: bool) -> str:
    """The stitched facing round a collarless neck, on one side."""
    run = lay.d("M8.4,1.6 Q7,10.6 -1.8,12.2", flip)
    return group("neck-facing", _line(run, 1.4, ' stroke-dasharray="3 2.4"', parts.seam(base)))


def _jacket_lay(cut: Cut) -> Lay:
    return parts.fit_in(BOX, [[(-36.8, -3), (36.8, cut.length + 0.6)]])


def suit_jacket(
    paint: str,
    fill: Fill,
    label: str | None,
    fit: str = "regular",
    lapel: str = "notch",
    buttons: str = "2",
    cloth: str = "worsted",
) -> list[str]:
    fit = fit if fit in JACKETS else "regular"
    lay = _jacket_lay(JACKETS[fit])
    own = jacket(
        lay, paint, fill, cloth, JACKETS[fit],
        lapel if lapel in LAPELS else "notch", "3" if buttons == "3" else "2",
    )  # fmt: skip
    return [parts.defs(cloth, "satin"), ellipse(200, 360, 116, 8), group(f"fit-{fit}", *own)]


# --------------------------------------------------------------------------
# The trousers
# --------------------------------------------------------------------------


class Leg(NamedTuple):
    """The edges of a pair of trousers, as (height, distance from the center line) knots in cm."""

    outer: tuple[Point, ...]
    inner: tuple[Point, ...]

    @property
    def end(self) -> float:
        return self.outer[-1][0]

    def inseam(self, v: float) -> float:
        return parts.curve(self.inner, max(v, 28))

    def crease(self, v: float) -> float:
        return (parts.curve(self.outer, v) + self.inseam(v)) / 2


def leg(knee: float, hem: float, end: float = 107.0, gap: tuple[float, float] = (1.4, 3.2)) -> Leg:
    """Trousers with a 41 cm waist, their legs half ``gap`` cm apart at the knee and the hem."""
    hip = min(25.4, knee + 4.6)
    return Leg(
        (
            (0, 20.4),
            (4, 20.8),
            (20, hip),
            (30, hip + 0.4),
            (60, gap[0] + knee),
            (end, gap[1] + hem),
        ),
        ((28, 0.0), (32, 0.7), (60, gap[0]), (end, gap[1])),
    )


def _half(cut: Leg, side: int) -> list[Point]:
    """One leg with its half of the seat, on ``side`` (-1 or 1)."""
    outer = [(side * parts.curve(cut.outer, v), v) for v in parts.steps(0, cut.end, 30)]
    inner = [(side * parts.curve(cut.inner, v), v) for v in parts.steps(28, cut.end, 22)]
    return [*outer, *reversed(inner), (0.0, 28.0), (0.0, 0.0)]


Move = Callable[[Point], Point]
Shape = Callable[[list[Point]], list[Point]]


def _same(p: Point) -> Point:
    return p


def _whole(points: list[Point]) -> list[Point]:
    return points


def _hem(cut: Leg, side: int, deep: float = 4.6) -> list[Point]:
    top = cut.end - deep
    return [
        (side * parts.curve(cut.outer, top), top), (side * parts.curve(cut.outer, cut.end), cut.end),
        (side * parts.curve(cut.inner, cut.end), cut.end), (side * parts.curve(cut.inner, top), top),
    ]  # fmt: skip


def _pressed(
    lay: Lay,
    base: str,
    cut: Leg,
    side: int,
    span: tuple[float, float],
    move: Move = _same,
    shape: Shape = _whole,
) -> list[str]:
    """The crease pressed down one leg between two heights: the cloth falls away from it into
    shade, with a lit ridge on it. ``shape`` lays the shade, and ``move`` the crease, where the leg
    lies."""
    rows = parts.steps(12, cut.end, 24)
    ridge = [(side * cut.crease(v), v) for v in rows]
    away = []
    for u, v in ridge:
        # the light is at the upper left, so the shade is on the right of each crease
        far = parts.curve(cut.outer, v) if side > 0 else -cut.inseam(v)
        # it opens out below the pleat, and lies the full half of the leg from the thigh down
        away.append((u + (far - u) * min(1, (v - 12) / 24), v))
    run = [move((side * cut.crease(v), v)) for v in parts.steps(*span, 16)]
    lit = [move((side * cut.crease(v) - 0.5, v)) for v in parts.steps(*span, 16)]
    return [
        _dim(lay.poly(shape([*ridge, *reversed(away)])), 0.12),
        _highlight(lay.run(lit), 0.7 * lay.k, 0.26),
        _line(lay.run(run), 1.3, ' stroke-opacity=".75"', parts.seam(base)),
    ]


def _stripe(
    lay: Lay, cut: Leg, side: int, span: tuple[float, float], move: Move = _same
) -> list[str]:
    """The satin braid down the outer seam of dress trousers."""
    rows = parts.steps(*span, 20)
    outer = [(side * parts.curve(cut.outer, v), v) for v in rows]
    inner = [(u - side * 2.2, v) for u, v in reversed(outer)]
    d = lay.poly([move(p) for p in [*outer, *inner]])
    lit = lay.run([move((u - side * 1.1, v)) for u, v in outer])
    return [_path(d, SATIN, 1.2), _highlight(lit, 0.6 * lay.k, 0.4)]


def _seat(lay: Lay, paint: str, fill: Fill, cloth: str, cut: Leg) -> list[str]:
    """What is sewn on the front: the waistband with its loops and tab, the fly, slant pockets
    and a pleat each side."""
    base, line = fill.base, parts.seam(fill.base)
    w = cut.outer[0][1]
    inside = _shade(lining_color(base), 0.1)
    back = lay.d(f"M-{w},0 Q0,-3.4 {w},0 L{w},1.4 L-{w},1.4 Z")
    band = lay.d(f"M-{w},0 Q0,1.8 {w},0 L{w + 0.5},4 Q0,5.8 -{w + 0.5},4 Z")
    tab = lay.d("M-3.4,1 L4.4,0.9 L5.6,2.9 L4.4,4.8 L-3.4,4.9 Z")
    out = [_path(back, inside, 1.6)]
    if fill.detail and fill.detail[0] == "waistband":
        out.append(parts.trim("waistband", band, paint))
    out += piece(band, paint, base, cloth, width=parts.SEWN)
    out += [
        *piece(tab, paint, base, cloth, width=1.4),
        parts.button(lay, 3, 2.9, 0.85, parts.horn(base), "waist-button"),
        _line(lay.d("M-1.6,5 L-1.6,24 Q-1.4,26.6 0.6,27.6"), 1.5, "", line),
        _line(lay.d("M3.4,5 L3.4,17 Q3.2,23 -0.6,25"), 1.0, ' stroke-dasharray="3 2.2"', line),
    ]
    for flip in (False, True):
        slant = f"M{w - 3.6},4.8 L{w + 2.6},19"
        out += [
            _dim(lay.d(f"M{w - 3.6},4.8 L{w + 2.6},19 L{w + 1.2},19.6 L{w - 5},5 Z", flip), 0.16),
            _line(lay.d(slant, flip), 1.8, "", line),
            _dim(lay.d("M11.4,5.2 L12.8,5.2 L12.9,17 Z", flip), 0.24),
            _line(lay.d("M11.4,5.2 L12.9,18", flip), 1.2, "", line),
        ]
        for u in (7.6, 16.4):
            loop = lay.d(f"M{u},-0.4 L{u + 1.4},-0.4 L{u + 1.4},5.6 L{u},5.6 Z", flip)
            out.append(group("belt-loop", *piece(loop, paint, base, cloth, width=1.3)))
    creases = "M-1,28 Q-7,30 -12,28.6 M1,28 Q7,30 12,28.6 M-1,25 Q-5,26 -8,25"
    return [*out, _line(lay.d(creases), 1.1, ' stroke-opacity=".45"', line)]


def _cuffs(lay: Lay, paint: str, fill: Fill, cut: Leg, move: Move = _same) -> list[str]:
    """The stitched hem of each leg, or a hem named in its own color."""
    out = []
    for side in (-1, 1):
        band = [move(p) for p in _hem(cut, side)]
        if fill.detail and fill.detail[0] == "cuffs":
            out.append(parts.trim("cuffs", lay.poly(band), paint))
        stitch = lay.run([band[0], band[3]])
        out.append(_line(stitch, 1.0, ' stroke-dasharray="3 2.4"', parts.seam(fill.base)))
    return out


def trousers(
    lay: Lay, paint: str, fill: Fill, cloth: str, cut: Leg, stripe: bool = False
) -> list[str]:
    """Trousers laid flat at full length, pressed."""
    out = []
    for side in (-1, 1):
        out += piece(lay.poly(_half(cut, side)), paint, fill.base, cloth)
        out += _pressed(lay, fill.base, cut, side, (18, cut.end))
        if stripe:
            out += _stripe(lay, cut, side, (4, cut.end))
    return [*out, *_cuffs(lay, paint, fill, cut), *_seat(lay, paint, fill, cloth, cut)]


#: Where trousers are folded over: the fold's height on the center line in cm, and how far it leans
#: down to the right, in degrees. The lower legs then lie behind, their hems clear of the seat.
FOLD = (54.0, 31.0)


def _past(p: Point) -> float:
    """How far below the fold ``p`` lies, in cm."""
    lean = math.radians(FOLD[1])
    return (p[1] - FOLD[0]) * math.cos(lean) - p[0] * math.sin(lean)


def _over(p: Point) -> Point:
    """Where ``p`` lands when the cloth is folded over."""
    lean, off = math.radians(FOLD[1]), 2 * _past(p)
    return p[0] + off * math.sin(lean), p[1] - off * math.cos(lean)


def _side_of_fold(points: list[Point], below: bool) -> list[Point]:
    """The part of a shape above the fold, or ``below`` it."""
    sign = 1 if below else -1
    out: list[Point] = []
    for a, b in itertools.pairwise([*points, points[0]]):
        pa, pb = sign * _past(a), sign * _past(b)
        if pa >= 0:
            out.append(a)
        if (pa >= 0) != (pb >= 0):
            t = pa / (pa - pb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _fold_at(cut: Leg, side: int) -> float:
    """The height at which one leg's crease meets the fold."""
    low, high = 28.0, 107.0
    for _ in range(24):
        mid = (low + high) / 2
        low, high = (mid, high) if _past((side * cut.crease(mid), mid)) < 0 else (low, mid)
    return low


def _cast(front: list[Point], behind: list[Point]) -> list[Point]:
    """The shade the front throws on the legs behind it, where they come out from under it."""
    high = min(v for u, v in behind if 23 < u < 29)
    return [(u + 1.8, v) for u, v in front if u > 20 and v > high]


def suit_trousers(
    paint: str, fill: Fill, label: str | None, fit: str = "regular", cloth: str = "worsted"
) -> list[str]:
    """Pressed trousers folded over at the knee, as they are folded for a shelf: laid open at full
    length they are under half as wide as they are long."""
    fit = fit if fit in LEGS else "regular"
    cut, base = leg(*LEGS[fit], gap=(0.5, 0.5)), fill.base

    def kept(points: list[Point]) -> list[Point]:
        return _side_of_fold(points, below=False)

    def folded(points: list[Point]) -> list[Point]:
        return [_over(p) for p in _side_of_fold(points, below=True)]

    halves = {side: _half(cut, side) for side in (-1, 1)}
    upper = {side: kept(half) for side, half in halves.items()}
    lower = {side: folded(half) for side, half in halves.items()}
    lay = parts.fit_in(BOX, [*upper.values(), *lower.values(), [(0, -2)]])
    behind, front = [], []
    for side in (-1, 1):
        meet = _fold_at(cut, side)
        behind += piece(lay.poly(lower[side]), paint, base, cloth)
        behind += _pressed(lay, base, cut, side, (meet, cut.end), _over, folded)
        front += piece(lay.poly(upper[side]), paint, base, cloth)
        front += _pressed(lay, base, cut, side, (18, meet), _same, kept)
    behind += _cuffs(lay, paint, fill, cut, _over)
    cast = [_dim(lay.poly(_cast(upper[1], lower[-1])), 0.26)]
    edges = [min(upper[-1], key=lambda p: -_past(p)), max(upper[1], key=lambda p: p[0] + p[1])]
    roll = lay.run([(u, v - 1.1) for u, v in edges])
    return [
        parts.defs(cloth),
        ellipse(200, 352, 120, 8),
        group(f"fit-{fit}", *behind, *cast, *front, _highlight(roll, 1.4 * lay.k, 0.22)),
        *_seat(lay, paint, fill, cloth, cut),
    ]


# --------------------------------------------------------------------------
# The waistcoat
# --------------------------------------------------------------------------

#: fit -> half of a waistcoat's chest, waist and hem, in cm.
VESTS = {"slim": (25.0, 21.4, 23.0), "tailored": (26.0, 23.2, 24.6), "regular": (27.2, 25.4, 26.4)}


def vest(
    lay: Lay, paint: str, fill: Fill, cloth: str, sizes: tuple[float, float, float], buttons: int
) -> list[str]:
    """A waistcoat laid flat: both fronts, pointed at the foot, over the satin of its back."""
    base = fill.base
    chest, waist, hem = sizes
    inside = lining_color(base)
    panel = (
        f"M7.2,0.4 L17.4,3.4 Q14.6,17 {chest},27 Q{waist + 0.4},35 {waist},44 L{hem},57.5 "
        "L8.6,65 L-1.7,59.5 L-1.7,27 Q3.4,13 7.2,0.4 Z"
    )
    back = f"M-7.2,0.4 Q0,2.6 7.2,0.4 L17,3.6 L{chest - 4},26 L{hem - 4},57 L-{hem - 4},57 L-{chest - 4},26 L-17,3.6 Z"
    out = [*piece(lay.d(back), inside, inside, "satin", width=1.6), parts.label(lay, 0, 5)]
    out += [_line(lay.d("M-7,0.8 Q0,3.6 7,0.8"), 1.4, "", parts.seam(inside)),
            _line(lay.d("M-1.6,3 Q0,5 1.6,3"), 1.5, "", parts.seam(inside))]  # fmt: skip
    for flip in (True, False):
        own = piece(lay.d(panel, flip), paint, base, cloth)
        welt = "M9,45.4 L20,42.8 L20.5,45 L9.5,47.6 Z"
        own += [
            _dim(lay.d(f"M{chest},27 Q{waist - 4},36 {waist - 5},50 Q{waist - 2},40 {waist},44 Z", flip), 0.14),
            _line(lay.d(f"M16.4,4.6 Q13.6,17.4 {chest - 1.4},27.6", flip), 1.0, ' stroke-dasharray="3 2.4"', parts.seam(base)),
            _line(lay.d("M13.4,27 Q12.2,36 13.4,57", flip), 1.1, ' stroke-opacity=".6"', parts.seam(base)),
            _highlight(lay.d("M10.4,8 Q9,22 8,40", flip), 0.9 * lay.k, 0.14),
            group("pocket", parts.shade_under(lay, welt, flip, 0.6), *piece(lay.d(welt, flip), paint, base, cloth, width=1.5)),
        ]  # fmt: skip
        if not flip:
            own.insert(0, _dim(lay._replace(x=lay.x - 0.7 * lay.k).d(panel), 0.2))
            edge = "M-1,59 L-1,27.4 Q4,13.4 7.8,1.4"
            own.append(_line(lay.d(edge), 1.0, ' stroke-dasharray="3 2.4"', parts.seam(base)))
        out.append(group("panel", *own))
    if fill.detail and fill.detail[0] == "hem":
        # the right front lies over the left one, whose band stops where it goes under
        edges = ((True, "L1.8,61.3 L1.8,56"), (False, "L-1.7,59.5 L-1.7,55"))
        feet = [
            lay.d(f"M{hem - 0.7},52 L{hem},57.5 L8.6,65 {inner} L8.6,59.4 Z", flip)
            for flip, inner in edges
        ]
        out.append(parts.trim("hem", " ".join(feet), paint))
    gap = 24.4 / (buttons - 1)
    rows = [parts.button(lay, 0.1, 29.4 + i * gap, 1.05, parts.horn(base)) for i in range(buttons)]
    return [*out, group(f"buttons-{buttons}", *rows)]


def waistcoat(
    paint: str,
    fill: Fill,
    label: str | None,
    fit: str = "regular",
    buttons: str = "5",
    cloth: str = "worsted",
) -> list[str]:
    fit = fit if fit in VESTS else "regular"
    lay = parts.fit_in(BOX, [[(-28, 0), (28, 65)]])
    count = int(buttons) if buttons in BUTTON_COUNTS else 5
    own = vest(lay, paint, fill, cloth, VESTS[fit], count)
    return [parts.defs(cloth, "satin"), ellipse(200, 360, 90, 8), group(f"fit-{fit}", *own)]


# --------------------------------------------------------------------------
# The dinner suit
# --------------------------------------------------------------------------


def dinner_suit(
    paint: str,
    fill: Fill,
    label: str | None,
    fit: str = "regular",
    lapel: str = "shawl",
    cloth: str = "barathea",
) -> list[str]:
    """A dinner jacket laid over the left of its trousers: satin lapels, jetted pockets, one
    covered button and a braid down each leg."""
    fit = fit if fit in JACKETS else "regular"
    lay, legs = suit_lays(leg(*LEGS[fit]))
    worn = trousers(legs, paint, fill, cloth, leg(*LEGS[fit]), stripe=True)
    top = jacket(lay, paint, fill, cloth, JACKETS[fit], lapel if lapel == "peak" else "shawl", "1", satin=True)  # fmt: skip
    return [
        parts.defs(cloth, "satin"),
        suit_ground(),
        group("side-stripe", *worn),
        group(f"fit-{fit}", *top),
    ]


def suit_ground() -> str:
    """The shadow under a suit, which ``ground_shadow`` fits to what stands on it."""
    return ellipse(270, 360, 70, 7)


def set_lays() -> tuple[Lay, Lay, Lay]:
    """Where a three piece suit's jacket, trousers and waistcoat lie: smaller than a two piece
    one, to leave room for the waistcoat below the jacket."""
    k = (BOX[3] - BOX[1]) / 126
    top = Lay(BOX[0] + 37.2 * k, BOX[1] + 4 * k, k)
    return top, Lay(BOX[2] - 26.8 * k, BOX[1] + 10 * k, k), Lay(top.x + 14 * k, BOX[3] - 65 * k, k)


def suit_lays(legs: Leg, under: float = 13.0) -> tuple[Lay, Lay]:
    """Where a jacket and its trousers lie at one scale: the jacket at the upper left, its sleeve
    ``under`` cm over the trousers at the right."""
    wide = max(u for _, u in legs.outer)
    across = 36.8 * 2 + wide * 2 - under
    k = min((BOX[2] - BOX[0]) / across, (BOX[3] - BOX[1]) / (legs.end + 2))
    left = 200 - across * k / 2
    top = (BOX[1] + BOX[3]) / 2 - (legs.end - 2) * k / 2
    return Lay(left + 36.8 * k, top + 1.5 * k, k), Lay(left + (across - wide) * k, top, k)


SHAPES = {"suit_jacket": suit_jacket, "suit_trousers": suit_trousers, "waistcoat": waistcoat,
          "dinner_suit": dinner_suit}  # fmt: skip
register(SHAPES)
