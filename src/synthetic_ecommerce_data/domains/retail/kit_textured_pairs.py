"""Ten kinds of shoe drawn as a pair seen from above, lit and shaded (gen#1190).

:mod:`textured_looks` says which product types are drawn here; every other ``shoe`` keeps
:mod:`kit_footwear`'s side view. A heeled shoe or a sandal seen from its side is a low strip with
air under its arch and between its straps, so these are drawn as a shopper sees them laid out: two
shoes, toes to the right, one above the other, seen from above and a little in front. Each fills
at least half of the product area at every size sold (``tests/test_textured_shoes_1190.py``).

Each shoe is built on a :class:`Last`: the outline of its sole seen from above, from the heel at
``x = 12`` to the toe at ``x = 352``. :func:`_at` gives a point on it: ``t`` along its length,
``u`` across it (-1 is the far, inner side, 1 the near, outer side). A heeled last's back is
raised by ``rise``, so the heel or the wedge shows below it, standing on the ground. A part of the
upper is the area between two curves across the last (:func:`_region`), so a vamp, a strap or the
opening over the insole always meets the outline. The near side's sole carries ``class="sole"``
and a heel ``class="heel"``, which :mod:`details` colors for a named sole.
"""

# ruff: noqa: E501 -- SVG path literals and a look's keyword params read better whole than wrapped.

from __future__ import annotations

import functools
import math
from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_footwear_last import (
    BRASS,
    CORK,
    LINING,
    METAL,
    ROPE,
    WOOD,
    _dark,
    _detail,
    _trim,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_textured import _light

HEEL_X, TOE_X = 12.0, 352.0
GID = "pair-light"
#: The scale a strip is drawn at, and the highest strip two of which fit the product area at it.
SCALE = 0.96
HIGHEST = 328 / 1.86 / SCALE
Pt = tuple[float, float]


@dataclass(frozen=True)
class Last:
    """The sole's outline from above: its width across the ball, its toe, how far its back is
    raised by a heel (on the sheet, in px) and how deep its near side's sole shows."""

    width: float = 124.0
    toe: str = "round"
    rise: float = 0.0
    sole: float = 12.0
    mid: float = 0.0  #: the y of its center line, set by :func:`_drawn`


def _w(toe: str, t: float) -> float:
    """The half-width at ``t``, as a share of the ball's: a rounded heel, a waist, the ball, then
    the toe's own shape."""
    if t < 0.12:
        return 0.64 * math.sqrt(max(0.0, 1 - ((0.12 - t) / 0.12) ** 2))
    if t < 0.72:
        a, b, lo, hi = (0.12, 0.42, 0.64, 0.7) if t < 0.42 else (0.42, 0.72, 0.7, 1.0)
        return lo + (hi - lo) * (1 - math.cos(math.pi * (t - a) / (b - a))) / 2
    u = (t - 0.72) / 0.28
    if toe == "pointed":
        return float(max(0.0, 1 - u**1.25) ** 0.9)
    if toe == "almond":
        return float(max(0.0, 1 - u**1.8) ** 0.62)
    if toe == "square":
        return 1.0 if u < 0.78 else math.sqrt(max(0.0, 1 - ((u - 0.78) / 0.22) ** 2))
    return math.sqrt(max(0.0, 1 - u * u))


def _lift(last: Last, t: float) -> float:
    """How far the last is raised at ``t``: all of ``rise`` under the heel, none from the ball."""
    s = min(1.0, max(0.0, (t - 0.26) / 0.38))
    return last.rise * (1 - s * s * (3 - 2 * s))


def _at(last: Last, t: float, u: float, shrink: float = 1.0, ground: bool = False) -> Pt:
    """The point ``t`` along the last and ``u`` across it; ``ground`` drops the heel's raise."""
    half = last.width / 2 * _w(last.toe, t) * shrink
    y = last.mid - (0.0 if ground else _lift(last, t)) + half * u * (1 + 0.08 * u)
    return HEEL_X + t * (TOE_X - HEEL_X), y


def _d(pts: list[Pt]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _steps(a: float, b: float, n: int) -> list[float]:
    return [a + (b - a) * i / n for i in range(n + 1)]


@functools.cache
def _region(
    last: Last, a: float, ka: float, b: float, kb: float, shrink: float = 1.0
) -> tuple[Pt, ...]:
    """The area between the curve ``t = a + ka u²`` and the curve ``t = b + kb u²``, inside the
    outline (``shrink`` narrows it, for an opening inside a rim)."""
    us = _steps(-1, 1, 16)
    out = [_at(last, a + ka * u * u, u, shrink) for u in us]
    out += [_at(last, t, 1, shrink) for t in _steps(a + ka, b + kb, 24)[1:-1]]
    out += [_at(last, b + kb * u * u, u, shrink) for u in reversed(us)]
    out += [_at(last, t, -1, shrink) for t in _steps(b + kb, a + ka, 24)[1:-1]]
    return tuple(out)


def _area(last: Last, a: float, ka: float, b: float, kb: float, shrink: float = 1.0) -> str:
    return _d(list(_region(last, a, ka, b, kb, shrink)))


def _curve(last: Last, t: float, k: float, lo: float = -1, hi: float = 1, s: float = 1.0) -> str:
    """The curve ``t + k u²`` across the last, from ``u = lo`` to ``hi``: a seam or a strap's edge."""
    pts = [_at(last, t + k * u * u, u, s) for u in _steps(lo, hi, 12)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _inside(pts: tuple[Pt, ...], x: float, y: float) -> bool:
    hit = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1], strict=True):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _dots(pts: tuple[Pt, ...], step: float, stagger: bool = True, margin: float = 0.0) -> str:
    """Dots on a grid inside ``pts`` (punched holes, a suede nap, a glitter coat)."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    out = []
    for row, y in enumerate(_steps(min(ys), max(ys), max(1, int((max(ys) - min(ys)) / step)))):
        x = min(xs) + (step / 2 if stagger and row % 2 else 0.0)
        while x < max(xs):
            if all(_inside(pts, x + dx, y + dy) for dx, dy in ((0, 0), (margin, 0), (-margin, 0))):
                out.append(f"M{x:.1f},{y:.1f} h.1")
            x += step
    return " ".join(out)


# --------------------------------------------------------------------------
# The parts every pair is built from
# --------------------------------------------------------------------------


def _sole(last: Last, color: str, grain: str = "") -> list[str]:
    """The near side's sole: a band below the outline from the heel round to the toe, raised with
    the heel. ``grain`` draws a braided jute or a wood grain on it."""
    ts = _steps(0.05, 0.95, 36)
    top = [_at(last, t, 1) for t in ts]
    low = [(x, y + last.sole) for x, y in top]
    band = _d(top + low[::-1])
    out = [_path(band, color, 2.2, ' class="sole"')]
    if grain == "jute":
        out.append(
            _line(
                " ".join(
                    f"M{x0:.1f},{y0 + 2:.1f} L{x1:.1f},{y1 - 2:.1f}"
                    for (x0, y0), (x1, y1) in zip(top[::1], low[1::1], strict=False)
                ),
                1.6,
                ' stroke-opacity=".5"',
                _shade(color, 0.4),
            )
        )
    elif grain == "wood":
        out += [
            _line(
                "M" + " L".join(f"{x:.1f},{(y0 + (y1 - y0) * f):.1f}" for (x, y0), (_, y1) in zip(top, low, strict=True)),
                1.2,
                ' stroke-opacity=".45"',
                _shade(color, 0.35),
            )
            for f in (0.35, 0.62, 0.84)
        ]
    out.append(_dim(_d(top[len(top) // 2 :] + low[len(top) // 2 :][::-1]), 0.12))
    return out


def _heel(last: Last, kind: str, color: str) -> list[str]:
    """A heel under the raised back, standing on the ground: a thin tapered ``kitten``, a square
    ``block`` or a ``wedge`` that runs under the arch."""
    if not last.rise:
        return []
    if kind == "wedge":
        ts = _steps(0.03, 0.6, 20)
        top = [_at(last, t, 1) for t in ts]
        low = [(x, y + last.sole) for x, y in (_at(last, t, 1, ground=True) for t in ts)]
        d = _d(top + low[::-1])
    else:
        a, b = (0.03, 0.17) if kind == "kitten" else (0.02, 0.2)
        fa, fb = (0.06, 0.1) if kind == "kitten" else (0.03, 0.18)
        (xa, ya), (xb, yb) = _at(last, a, 0.97), _at(last, b, 0.97)
        (xc, yc), (xd, yd) = _at(last, fa, 0.97, ground=True), _at(last, fb, 0.97, ground=True)
        yc, yd = yc + last.sole, yd + last.sole
        bend = 10 if kind == "kitten" else 2
        d = (
            f"M{xa:.1f},{ya:.1f} L{xb:.1f},{yb:.1f} Q{xd + bend:.1f},{(yb + yd) / 2:.1f} {xd:.1f},{yd:.1f} "
            f"L{xc:.1f},{yc:.1f} Q{xc - bend / 2:.1f},{(ya + yc) / 2:.1f} {xa:.1f},{ya:.1f} Z"
        )
    return [_path(d, color, 2.2, ' class="heel"'), f'<path d="{d}" fill="url(#{GID})"/>']


def _shaded(d: str, paint: str, width: float = 2.6, extra: str = "") -> list[str]:
    return [_path(d, paint, width, extra), f'<path d="{d}" fill="url(#{GID})"/>']


def _footbed(last: Last, color: str, a: float = 0.0, b: float = 1.0) -> list[str]:
    """The insole between ``a`` and ``b``, with the dip the heel and the ball press in it."""
    d = _area(last, a, 0, b, 0, 0.9 if a else 1.0)
    (hx, hy), (bx, by) = _at(last, 0.12, 0), _at(last, 0.7, -0.05)
    return [
        *_shaded(_area(last, 0, 0, 1, 0), color, 2.6),
        _path(d, color, LW_DETAIL) if a else "",
        _dim(f"M{hx - 22:.1f},{hy:.1f} a22,18 0 1,0 44,0 a22,18 0 1,0 -44,0 Z", 0.1),
        _dim(f"M{bx - 30:.1f},{by:.1f} a30,24 0 1,0 60,0 a30,24 0 1,0 -60,0 Z", 0.08),
    ]


def _opening(last: Last, a: float, b: float, k: float, lining: str, rim: float = 0.8) -> list[str]:
    """The opening over the insole, from the heel at ``a`` to the throat at ``b``, inside a rim."""
    d = _area(last, a, 0, b, k, rim)
    return [_path(d, lining, 2.2), _dim(_area(last, a, 0, (a + b) / 2, k / 2, rim * 0.9), 0.14)]


def _strap(last: Last, t: float, wide: float, paint: str, k: float = 0.0) -> list[str]:
    """A strap across the foot, ``wide`` along the last, its edges bowed by ``k``."""
    d = _area(last, t, k, t + wide, k)
    return [*_shaded(d, paint, 2.2), _line(_curve(last, t + wide * 0.5, k, -0.9, 0.9), 1, ' stroke-dasharray="3 2.4" stroke-opacity=".5"')]


def _buckle(x: float, y: float, size: float = 12.0, color: str = BRASS) -> list[str]:
    h = size * 0.8
    return [
        f'<rect x="{x - size / 2:.1f}" y="{y - h / 2:.1f}" width="{size:.1f}" height="{h:.1f}" rx="2" '
        f'fill="none" stroke="{color}" stroke-width="3.2"/>',
        _line(f"M{x:.1f},{y - h / 2:.1f} L{x:.1f},{y + h / 2:.1f}", 1.6, "", _shade(color, 0.3)),
    ]


def _ankle_loop(last: Last, paint: str, buckle: bool = True, up: float = 10.0) -> list[str]:
    """A strap round the ankle, standing up over the heel's opening, buckled on the near side."""
    (x0, _), (x1, _) = _at(last, 0.02, 0), _at(last, 0.3, 0)
    cx, cy = (x0 + x1) / 2 + 4, _at(last, 0.15, 0)[1] - up
    rx, ry = (x1 - x0) / 2, last.width * 0.3
    ring = f"M{cx - rx:.1f},{cy:.1f} a{rx:.1f},{ry:.1f} 0 1,0 {2 * rx:.1f},0 a{rx:.1f},{ry:.1f} 0 1,0 {-2 * rx:.1f},0 Z"
    out = [_line(ring, 11), _line(ring, 8, "", paint), _highlight(f"M{cx - rx * 0.7:.1f},{cy - ry * 0.7:.1f} Q{cx:.1f},{cy - ry - 2:.1f} {cx + rx * 0.7:.1f},{cy - ry * 0.7:.1f}", 2.4, 0.5)]
    if buckle:
        out += _buckle(cx + rx * 0.55, cy + ry * 0.8)
    return out


def _sling(last: Last, paint: str) -> list[str]:
    """A slingback: a thin strap round the back of the heel, up from the insole."""
    d = _area(last, 0.0, 0, 0.05, -0.03)
    (x0, y0), (x1, y1) = _at(last, 0.1, -1.05), _at(last, 0.1, 1.05)
    loop = f"M{x0:.1f},{y0:.1f} C{x0 - 40:.1f},{y0 - 6:.1f} {x1 - 40:.1f},{y1 - 30:.1f} {x1:.1f},{y1 - 24:.1f}"
    return [_path(d, paint, 1.6), _line(loop, 9), _line(loop, 6, "", paint), *_buckle(x1 - 8, y1 - 25, 9)]


def _hook_tab(last: Last, t: float, wide: float, paint: str, base: str) -> list[str]:
    """A hook-and-loop strap: a strap with a stitched tab and its pull at the near side."""
    (x, y) = _at(last, t + wide / 2, 0.92)
    tab = f"M{x - 13:.1f},{y - 26:.1f} h26 v22 q0,8 -8,8 h-10 q-8,0 -8,-8 Z"
    return [
        *_strap(last, t, wide, paint),
        _path(tab, _trim(base, 0.18), 1.6),
        _line(f"M{x - 9:.1f},{y - 22:.1f} h18 v18 h-18 Z", 1, ' stroke-dasharray="2 2"', _detail(base)),
    ]


def _gloss(last: Last, t0: float, t1: float, u: float = -0.45, width: float = 6.0, op: float = 0.45) -> str:
    pts = [_at(last, t, u) for t in _steps(t0, t1, 10)]
    return _highlight("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), width, op)


def _nap(pts: tuple[Pt, ...], base: str, material: str) -> list[str]:
    """The upper's own surface: a suede nap, a canvas weave, a jute weave; leather only shines."""
    if material in ("suede", "nubuck"):
        return [_line(_dots(pts, 7, margin=3), 2.2, ' stroke-opacity=".35"', _tint(base, 0.3) if _dark(base) else _shade(base, 0.18))]
    if material in ("canvas", "jute"):
        weave = _dots(pts, 6, stagger=False, margin=3).replace("h.1", "h3")
        return [_line(weave, 1.4, ' stroke-opacity=".4"', _detail(base))]
    return []


def _glitter(pts: tuple[Pt, ...]) -> list[str]:
    return [_line(_dots(pts, 9, margin=4), 2.6, ' stroke-opacity=".85"', "#ffffff"), _line(_dots(pts, 13, margin=6), 2, ' stroke-opacity=".7"', BRASS)]


@functools.cache
def _drawn(toe: str, rise: float, sole: float, up: float, widest: float = 140.0) -> tuple[Last, float, tuple[float, float]]:
    """The last on its strip, and the scale and tops that set two strips on the sheet, centered
    in the product area. The strip is as high as the shoe, ``up`` more for a strap above it, and
    the last is as wide as two strips leave room for, up to ``widest``."""
    width = min(widest, HIGHEST - up - rise - sole - 10)
    top = up + width / 2 * 0.92 + rise + 6
    last = Last(width, toe, rise, sole, top)
    high = top + width / 2 * 1.08 + sole + 4
    sc = min(SCALE, 328 / (high * 1.86))
    first = 195 - high * sc * 1.86 / 2 + 2
    return last, sc, (first, first + high * sc * 0.86)


def _pair(shoe: list[str], sc: float, tops: tuple[float, float]) -> list[str]:
    """``shoe`` twice: one behind, up and to the left, and one in front, with a shadow under."""
    left, drawn = 200 - (TOE_X + HEEL_X) * sc / 2, "".join(p for p in shoe if p)
    bottom = tops[1] + (tops[1] - tops[0]) / 0.86 * 0.96
    return [
        _light(GID, 0.32, 0.32),
        _shadow(200, min(bottom, 358), 160),
        *[
            f'<g transform="translate({left + dx:g} {top:g}) scale({sc:g})">{drawn}</g>'
            for dx, top in zip((-5, 5), tops, strict=True)
        ],
    ]


def _lining(base: str) -> str:
    return _mix(LINING, base, 0.15)


# --------------------------------------------------------------------------
# The ten looks
# --------------------------------------------------------------------------

#: A heel's raise on the sheet, by the record's heel: a mule's flat, kitten or block heel.
RISE = {"flat": 0.0, "kitten": 30.0, "block": 40.0}


def _court(last: Last, paint: str, base: str, material: str, closure: str, heel: str) -> list[str]:
    """A court shoe from above, the kitten heel's and the block heel's: a closed toe, and an open
    back held by a slingback, or a closed back under an ankle strap."""
    sole = "#2a2622" if not _dark(base) else _tint(base, 0.12)
    vamp = _region(last, 0.5, -0.13, 1, 0)
    out = [*_heel(last, heel, paint), *_sole(last, sole), *_footbed(last, _lining(base))]
    if closure == "Slingback":
        out += [*_shaded(_d(list(vamp)), paint), *_nap(vamp, base, material), *_sling(last, paint)]
    else:
        whole = _region(last, 0, 0, 1, 0)
        out += [*_shaded(_d(list(whole)), paint), *_nap(whole, base, material)]
        out += [*_opening(last, 0.05, 0.52, -0.13, _lining(base)), *_ankle_loop(last, paint)]
    return [*out, _gloss(last, 0.62, 0.94), _gloss(last, 0.7, 0.9, 0.5, 3, 0.3)]


def kitten(paint: str, fill: Fill, label: str | None, kind: str = "kitten", material: str = "leather", closure: str = "", **_: str) -> list[str]:
    """A pair of kitten heels: a pointed toe on a low, thin heel that curves in."""
    last, sc, tops = _drawn("pointed", RISE["kitten"], 7.0, 0.0)
    return _pair(_court(last, paint, fill.base, material, closure, "kitten"), sc, tops)


def block(paint: str, fill: Fill, label: str | None, kind: str = "block_heel", material: str = "suede", closure: str = "", **_: str) -> list[str]:
    """A pair of block heels: an almond toe on a tall, square heel."""
    last, sc, tops = _drawn("almond", RISE["block"], 8.0, 0.0)
    return _pair(_court(last, paint, fill.base, material, closure, "block"), sc, tops)


def mule(paint: str, fill: Fill, label: str | None, kind: str = "mule", material: str = "leather", closure: str = "", heel: str = "flat", toe: str = "closed", **_: str) -> list[str]:
    """A pair of mules: backless, on a flat, kitten or block heel, the toe closed or open."""
    base = fill.base
    last, sc, tops = _drawn("almond" if toe == "closed" else "round", RISE[heel or "flat"], 9.0, 0.0)
    vamp = _region(last, 0.44, -0.12, 1, 0) if toe == "closed" else _region(last, 0.44, -0.12, 0.84, 0.08)
    shoe = [
        *_heel(last, heel, _shade(base, 0.2)),
        *_sole(last, "#3b2f27" if not _dark(base) else "#6e5a48"),
        *_footbed(last, _lining(base)),
        *_shaded(_d(list(vamp)), paint),
        *_nap(vamp, base, material),
        _line(_curve(last, 0.44 + 0.012, -0.12, -0.9, 0.9), 1, ' stroke-dasharray="3 2.4" stroke-opacity=".6"', _detail(base)),
        _gloss(last, 0.52, 0.8 if toe == "open" else 0.92),
    ]
    return _pair(shoe, sc, tops)


def jelly(paint: str, fill: Fill, label: str | None, kind: str = "jelly", material: str = "synthetic", closure: str = "", style: str = "ballet", glitter: str = "no", **_: str) -> list[str]:
    """A pair of jelly shoes in clear, glossy PVC: a ballet flat, or a fisherman sandal of woven
    straps buckled or fastened at the ankle; a glitter coat if it has one."""
    base = fill.base
    gel = _mix(base, "#ffffff", 0.22)
    last, sc, tops = _drawn("round", 0.0, 9.0, 0.0)
    shoe = [*_sole(last, _shade(base, 0.12)), *_footbed(last, _mix(base, "#ffffff", 0.55))]
    if style == "sandal":
        coat: list[tuple[Pt, ...]] = []
        for t, wide, k in ((0.86, 0.1, -0.02), (0.72, 0.07, -0.04), (0.6, 0.06, -0.05)):
            coat.append(_region(last, t, k, t + wide, k))
            shoe += _strap(last, t, wide, gel, k)
        (x0, y0), x1 = _at(last, 0.6, 0), _at(last, 0.97, 0)[0]
        shoe += [_line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y0:.1f}", 15), _line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y0:.1f}", 12, "", gel)]
        shoe += _ankle_loop(last, gel, closure == "Buckle")
        if closure != "Buckle":
            shoe += _hook_tab(last, 0.26, 0.0, gel, base)[-2:]
    else:
        whole = _region(last, 0, 0, 1, 0)
        coat = [whole]
        shoe += [*_shaded(_d(list(whole)), gel), *_opening(last, 0.05, 0.62, -0.12, _mix(base, "#ffffff", 0.55))]
        (x, y) = _at(last, 0.63, 0)
        shoe.append(_path(f"M{x:.1f},{y:.1f} l-8,-9 v18 Z M{x:.1f},{y:.1f} l8,-9 v18 Z", _shade(base, 0.15), 1.6))
    if glitter == "yes":
        for pts in coat:
            shoe += _glitter(pts)
    shoe += [_gloss(last, 0.55, 0.95, -0.4, 7, 0.6), _gloss(last, 0.1, 0.45, -0.3, 4, 0.45)]
    return _pair(shoe, sc, tops)


def sandal(paint: str, fill: Fill, label: str | None, kind: str = "sandal", material: str = "leather", closure: str = "", **_: str) -> list[str]:
    """A pair of sandals on a moulded footbed: a toe strap and a buckled ankle strap, three sport
    straps that fasten with hook and loop, or two wide slip-on bands."""
    base = fill.base
    sport = closure == "Hook & Loop"
    last, sc, tops = _drawn("round", 0.0, 16.0 if sport else 10.0, 0.0)
    bed = CORK if closure == "Buckle" else (_tint(base, 0.55) if sport else _mix(LINING, base, 0.2))
    shoe = [*_sole(last, "#3b3d44" if sport else "#5b4636"), *_footbed(last, bed)]
    if closure == "Buckle":
        shoe += [*_strap(last, 0.74, 0.08, paint, -0.05), *_strap(last, 0.5, 0.06, paint, -0.06), *_ankle_loop(last, paint)]
    elif sport:
        for t in (0.3, 0.52, 0.76):
            shoe += _hook_tab(last, t, 0.09, paint, base)
    else:
        shoe += [*_strap(last, 0.5, 0.14, paint, -0.05), *_strap(last, 0.72, 0.1, paint, -0.04)]
    shoe += [*_nap(_region(last, 0.5, -0.05, 0.64, -0.05), base, material), _gloss(last, 0.5, 0.86, -0.35, 4, 0.4)]
    return _pair(shoe, sc, tops)


def espadrille(paint: str, fill: Fill, label: str | None, kind: str = "espadrille", material: str = "canvas", closure: str = "", heel: str = "flat", lace: str = "", **_: str) -> list[str]:
    """A pair of espadrilles: a canvas upper on a braided jute sole, flat or on a jute wedge, and
    ribbons tied round the ankle on a lace-up pair."""
    base = fill.base
    wedge = heel == "wedge"
    last, sc, tops = _drawn("round", 26.0 if wedge else 0.0, 18.0, 0.0)
    whole = _region(last, 0, 0, 1, 0)
    shoe = [
        *(_heel(last, "wedge", ROPE) if wedge else []),
        *_sole(last, ROPE, "jute"),
        *_footbed(last, _lining(base)),
        *_shaded(_d(list(whole)), paint),
        *_nap(whole, base, material),
        *_opening(last, 0.05, 0.55, -0.12, _lining(base)),
        _line(_curve(last, 0.985, 0, -0.9, 0.9, 0.97), 1.2, ' stroke-dasharray="3 2.4"', _detail(base)),
        _gloss(last, 0.6, 0.92, -0.45, 6, 0.32),
    ]
    if closure == "Lace-Up":
        shoe += _ankle_loop(last, lace or _trim(base, 0.25), buckle=False)
        (x, y) = _at(last, 0.15, 1.1)
        tie = f"M{x:.1f},{y - 40:.1f} q20,18 6,46 M{x:.1f},{y - 40:.1f} q-18,22 -2,48"
        shoe += [_line(tie, 8), _line(tie, 5.4, "", lace or _trim(base, 0.25))]
    return _pair(shoe, sc, tops)


def clog(paint: str, fill: Fill, label: str | None, kind: str = "clog", material: str = "leather", closure: str = "", body: str = "wood", strap: str = "none", **_: str) -> list[str]:
    """A pair of clogs: a leather or suede upper nailed to a carved wooden sole, or a moulded EVA
    clog with air holes, its strap swung round the heel on a pair that has one."""
    base = fill.base
    eva = body == "eva"
    last, sc, tops = _drawn("round", 0.0 if eva else 8.0, 20.0 if eva else 24.0, 0.0)
    vamp = _region(last, 0.42, -0.1, 1, 0)
    sole = _shade(base, 0.12) if eva else WOOD
    shoe = [*_sole(last, sole, "" if eva else "wood"), *_footbed(last, _tint(base, 0.4) if eva else _tint(WOOD, 0.25))]
    shoe += [*_shaded(_d(list(vamp)), paint), *_nap(vamp, base, material)]
    if eva:
        shoe.append(_line(_dots(_region(last, 0.6, -0.08, 0.98, 0), 15, margin=8), 6.4, "", _shade(base, 0.35)))
        if strap == "back":
            shoe += [*_sling(last, paint)[:3], *[_path(f"M{x - 5:.1f},{y - 5:.1f} h10 v10 h-10 Z", METAL, 1.4) for x, y in (_at(last, 0.4, -0.95), _at(last, 0.4, 0.95))]]
    else:
        nails = _curve(last, 0.42 + 0.02, -0.1, -0.92, 0.92)
        shoe.append(_line(nails, 3.6, ' stroke-dasharray=".1 9"', METAL))
    shoe += [_gloss(last, 0.5, 0.92, -0.45, 7, 0.4)]
    return _pair(shoe, sc, tops)


def slipper(paint: str, fill: Fill, label: str | None, kind: str = "slipper", material: str = "suede", closure: str = "", **_: str) -> list[str]:
    """A pair of moccasin slippers in suede, lined with fleece that curls over the collar, a
    stitched moccasin seam over the toes."""
    base = fill.base
    last, sc, tops = _drawn("round", 0.0, 9.0, 0.0)
    whole = _region(last, 0, 0, 1, 0)
    fleece = "#f1e9da"
    rim = _region(last, 0.05, 0, 0.56, -0.12, 0.8)
    shoe = [
        *_sole(last, "#8a7a68"),
        *_shaded(_d(list(whole)), paint),
        *_nap(whole, base, material),
        _path(_d(list(rim)), fleece, 2.2),
        _line(_d(list(rim)), 7, ' stroke-dasharray=".1 7"', "#ffffff"),
        _dim(_area(last, 0.08, 0, 0.4, -0.06, 0.62), 0.12),
        _line(_curve(last, 0.62, -0.16, -0.7, 0.7), 2.2, "", _detail(base)),
        _line(_curve(last, 0.635, -0.16, -0.7, 0.7), 1.2, ' stroke-dasharray="3 2.4"', _detail(base)),
        _gloss(last, 0.64, 0.92, -0.4, 6, 0.28),
    ]
    return _pair(shoe, sc, tops)


def loafer(paint: str, fill: Fill, label: str | None, kind: str = "loafer", material: str = "leather", closure: str = "", **_: str) -> list[str]:
    """A pair of penny loafers in polished leather: a raised moccasin apron, a saddle strap with its
    slot, on a low stacked heel."""
    base = fill.base
    last, sc, tops = _drawn("almond", 8.0, 9.0, 0.0)
    whole = _region(last, 0, 0, 1, 0)
    seam = _detail(base)
    (px, py) = _at(last, 0.53, 0)
    shoe = [
        *_heel(last, "block", "#3b2f27"),
        *_sole(last, "#5a3f2a" if not _dark(base) else "#3b2f27"),
        *_shaded(_d(list(whole)), paint),
        *_opening(last, 0.05, 0.47, -0.1, _lining(base)),
        *_shaded(_area(last, 0.49, -0.05, 0.57, -0.05), _trim(base, 0.12), 2.2),
        _path(f"M{px - 6:.1f},{py - 16:.1f} q6,-4 12,0 v32 q-6,4 -12,0 Z", _shade(base, 0.55), 1.4),
        _line(_curve(last, 0.6, -0.17, -0.8, 0.8), 2.4, "", seam),
        _line(_curve(last, 0.61, -0.17, -0.8, 0.8), 1.1, ' stroke-dasharray="3 2.4"', seam),
        _gloss(last, 0.66, 0.95, -0.42, 7, 0.45),
        _gloss(last, 0.03, 0.3, -0.5, 4, 0.3),
    ]
    return _pair(shoe, sc, tops)


def school(paint: str, fill: Fill, label: str | None, kind: str = "brogue", material: str = "leather", closure: str = "", **_: str) -> list[str]:
    """A pair of children's school shoes in leather: a round, punched toe cap and two hook-and-loop
    straps over the instep."""
    base = fill.base
    last, sc, tops = _drawn("round", 6.0, 11.0, 0.0)
    whole = _region(last, 0, 0, 1, 0)
    holes = _tint(base, 0.45) if _dark(base) else _shade(base, 0.45)
    shoe = [
        *_heel(last, "block", "#24262a"),
        *_sole(last, "#24262a"),
        *_shaded(_d(list(whole)), paint),
        *_opening(last, 0.05, 0.44, -0.1, _lining(base)),
        _dim(_area(last, 0.8, -0.08, 1, 0), 0.1),
        _line(_curve(last, 0.8, -0.08, -0.95, 0.95), 2, "", _detail(base)),
        _line(_curve(last, 0.82, -0.08, -0.9, 0.9), 3.2, ' stroke-dasharray=".1 7"', holes),
        *_hook_tab(last, 0.46, 0.07, paint, base),
        *_hook_tab(last, 0.58, 0.07, paint, base),
        _gloss(last, 0.7, 0.96, -0.42, 7, 0.45),
    ]
    return _pair(shoe, sc, tops)


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "court-kitten": kitten,
    "court-block": block,
    "mule": mule,
    "jelly": jelly,
    "sandal": sandal,
    "espadrille": espadrille,
    "clog": clog,
    "slipper": slipper,
    "loafer": loafer,
    "school": school,
}
