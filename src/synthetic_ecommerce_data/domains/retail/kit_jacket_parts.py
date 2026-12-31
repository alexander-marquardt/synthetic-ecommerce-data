"""The parts jackets are drawn from: cloths, bodies, sleeves, padded baffles, hoods, collars, ribs,
zips, buttons and pockets (gen#1204).

A jacket is laid flat, its sleeves a little out from its body. A :class:`Fit` holds its measures on
the sheet, and the parts take it. Every outline is in the kit's ink, which a house style redraws in
its brand's own hand (gen#849). What a jacket shows (its cloth, its filling, its fastening) is laid
over the record's fill, so a check stays a check under the light.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from bisect import bisect_left
from collections.abc import Sequence
from itertools import pairwise
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

METAL = "#c9ced4"
Point = tuple[float, float]


def group(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def sides(d: str) -> tuple[str, str]:
    """``d`` on the jacket's left, and its reflection on the right."""
    return d, _mirror(d)


def moved(d: str, dx: float, dy: float) -> str:
    """``d`` moved: the shade a part throws on the cloth under it."""
    out = []
    for tok in d.split():
        letter = tok[0] if tok[0].isalpha() else ""
        if "," in tok:
            x, y = tok[len(letter) :].split(",")
            tok = f"{letter}{float(x) + dx:.1f},{float(y) + dy:.1f}"
        out.append(tok)
    return " ".join(out)


# --------------------------------------------------------------------------
# Cloth and light
# --------------------------------------------------------------------------


def dark(color: str) -> bool:
    """A cloth so dark that its ink outline and a darker seam do not show on it."""
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 240


def seam(color: str, t: float = 0.42) -> str:
    """The color a seam shows in on ``color``: darker, or lighter on a dark cloth."""
    return _tint(color, t * 0.75) if dark(color) else _shade(color, t)


def other(color: str, t: float = 0.2) -> str:
    """A second tone of ``color`` for a panel, a rib or a trim, on a dark cloth a lighter one."""
    return _tint(color, t * 0.7) if dark(color) else _shade(color, t)


#: cloth -> the edge of its repeat, and its strokes as (path, width, black or white, opacity).
CLOTHS: dict[str, tuple[int, tuple[tuple[str, float, str, float], ...]]] = {
    "twill": (5, (("M-1,6 L6,-1", 0.9, "#000000", 0.17),)),
    "denim": (6, (("M-1,7 L7,-1", 1.4, "#ffffff", 0.3), ("M2,0 L2,6", 0.7, "#000000", 0.22))),
    "cord": (8, (("M2,0 L2,8", 2.6, "#000000", 0.24), ("M5.4,0 L5.4,8", 1.8, "#ffffff", 0.32))),
    "ripstop": (8, (("M0,.5 L8,.5 M.5,0 L.5,8", 0.8, "#000000", 0.15), ("M0,1.5 L8,1.5 M1.5,0 L1.5,8", 0.6, "#ffffff", 0.2))),
    "knit": (9, (("M0,0 L4.5,5 L9,0 M0,9 L4.5,14 L9,9 M0,-9 L4.5,-4 L9,-9", 1.5, "#000000", 0.26), ("M0,3 L4.5,8 L9,3", 1.2, "#ffffff", 0.32))),
    "jersey": (4, (("M0,0 L2,2.6 L4,0", 0.7, "#000000", 0.13),)),
    "fleece": (11, (("M1,3 Q3,1 5,3 M7,8 Q9,6 11,8", 1.1, "#000000", 0.15), ("M6,2 Q8,4 10,2 M1,8 Q3,10 5,8", 1.2, "#ffffff", 0.24))),
    "teddy": (15, (("M3,8 A3.4,3.4 0 1 1 8,5 M11,15 A3,3 0 1 1 14,11", 1.7, "#000000", 0.24), ("M10,5 A2.6,2.6 0 1 1 13,7 M3,14 A2.6,2.6 0 1 1 7,13", 1.8, "#ffffff", 0.42))),
    "wool": (13, (("M2,3 L5,5 M8,10 L11,8 M9,2 L10,5", 1.0, "#000000", 0.2), ("M3,9 L5,12 M11,5 L13,4", 1.1, "#ffffff", 0.26))),
    "tweed": (12, (("M0,3 L6,0 M0,9 L6,6 M6,0 L12,3 M6,6 L12,9", 1.1, "#000000", 0.3), ("M3,5 h1.6 M9,11 h1.6", 1.6, "#ffffff", 0.5))),
    "boucle": (12, (("M2,4 A2.6,2.6 0 1 1 6,6 M8,11 A2.2,2.2 0 1 1 11,9", 1.4, "#000000", 0.28), ("M8,3 A2,2 0 1 1 11,4 M2,10 A2,2 0 1 1 5,11", 1.4, "#ffffff", 0.4))),
    "suede": (9, (("M1,2 h.8 M5,6 h.8 M7,1 h.6", 1.4, "#000000", 0.2), ("M3,5 h.8 M8,8 h.6", 1.5, "#ffffff", 0.3))),
    "lace": (26, (
        ("M0,0 L26,26 M26,0 L0,26 M13,0 L0,13 M13,0 L26,13 M0,13 L13,26 M26,13 L13,26", 0.8, "#000000", 0.24),
        ("M13,13 m0,-6 q4,3 0,6 q-4,-3 0,-6 M13,13 q4,-4 6,0 q-3,4 -6,0 M13,13 q4,4 0,6 q-4,-3 0,-6 M13,13 q-4,-4 -6,0 q3,4 6,0", 1.5, "#000000", 0.42),
        ("M0,0 m-3,0 a3,3 0 1 0 6,0 a3,3 0 1 0 -6,0 M26,26 m-3,0 a3,3 0 1 0 6,0 a3,3 0 1 0 -6,0 M26,0 m-3,0 a3,3 0 1 0 6,0 a3,3 0 1 0 -6,0 M0,26 m-3,0 a3,3 0 1 0 6,0 a3,3 0 1 0 -6,0", 1.3, "#ffffff", 0.6),
    )),
}  # fmt: skip
#: The cloths with a smooth face, and how bright the light on them is.
SHINE = {
    "gloss": 0.42,
    "satin": 0.4,
    "leather": 0.36,
    "nylon": 0.24,
    "ripstop": 0.18,
    "velvet": 0.16,
}


def _stops(gid: str, line: str, stops: Sequence[tuple[float, str, float]]) -> str:
    return (
        f'<linearGradient id="{gid}" {line}>'
        + "".join(
            f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{o:g}"/>'
            for at, color, o in stops
        )
        + "</linearGradient>"
    )


def lights(cloth: str) -> str:
    """What the pieces of a jacket in ``cloth`` are laid with: its weave, the light on a flat piece
    and round an arm, and the light on a padded baffle."""
    lit, deep = "#ffffff", "#000000"
    out = [
        _stops("jk-flat", 'x1="0" y1="0" x2="1" y2=".7"', [(0, lit, 0.3), (0.5, lit, 0), (1, deep, 0.26)]),
        _stops("jk-arm", 'x1="0" y1="0" x2="1" y2=".12"', [(0, deep, 0.14), (0.32, lit, 0.26), (0.55, lit, 0), (1, deep, 0.34)]),
        _stops("jk-pad", 'x1="0" y1="0" x2=".1" y2="1"', [(0, deep, 0.2), (0.26, lit, 0.42), (0.55, lit, 0), (1, deep, 0.36)]),
        _stops("jk-side", 'x1="0" y1="0" x2="1" y2=".1"', [(0, lit, 0.12), (0.5, lit, 0), (1, deep, 0.24)]),
    ]  # fmt: skip
    if cloth in CLOTHS:
        edge, strokes = CLOTHS[cloth]
        drawn = "".join(
            f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-opacity="{o}"/>'
            for d, w, ink, o in strokes
        )
        out.append(
            f'<pattern id="jk-{cloth}" width="{edge}" height="{edge}" '
            f'patternUnits="userSpaceOnUse">{drawn}</pattern>'
        )
    return "".join(out)


def _over(d: str, gid: str) -> str:
    return f'<path d="{d}" fill="url(#{gid})"/>'


def piece(
    d: str, paint: str, cloth: str = "", light: str = "flat", cls: str = "", width: float = 2.8
) -> list[str]:
    """One piece of a jacket: ``d`` in ``paint``, its weave, its light and, on a dark cloth, which
    hides the ink outline, a fine light line along it."""
    out = [_path(d, paint, width, f' class="{cls}"' if cls else "")]
    if cloth in CLOTHS:
        out.append(_over(d, f"jk-{cloth}"))
    out.append(_over(d, f"jk-{light}"))
    if paint.startswith("#") and dark(paint):
        out.append(_line(d, 1.1, "", seam(paint)))
    return out


def stitches(d: str, color: str, width: float = 1.3) -> str:
    return _line(d, width, ' stroke-dasharray="4 3"', color)


def gloss(d: str, cloth: str, width: float = 9) -> str:
    """A streak of light on a smooth cloth, a wide one with a brighter one in it; none on a matte one."""
    shine = SHINE.get(cloth, 0.0)
    return _highlight(d, width, shine * 0.6) + _highlight(d, width * 0.4, shine) if shine else ""


# --------------------------------------------------------------------------
# Body and sleeves
# --------------------------------------------------------------------------


class Fit(NamedTuple):
    """A jacket's measures on the sheet: the top of its neck and its hem, half its width at the
    shoulder, the chest and the hem, how far its cuffs lie out, where they end and how wide they
    are, half its neck, and how far the shoulder falls."""

    top: float
    hem: float
    shoulder: float
    chest: float
    skirt: float
    out: float
    end: float
    cuff: float
    neck: float = 36
    drop: float = 24

    @property
    def point(self) -> float:
        """The height of the shoulder's point."""
        return self.top + self.drop

    @property
    def pit(self) -> float:
        """The height of the armpit."""
        return self.point + 78

    def body(self, sag: float = 7) -> str:
        s, c, h = self.shoulder, self.chest, self.skirt
        mid = (self.pit + self.hem) / 2
        left = (
            f"M{200 - self.neck},{self.top} L{200 - s},{self.point} "
            f"Q{200 - s + 9},{self.point + 40} {200 - c},{self.pit} Q{200 - c + 1},{mid:.1f} {200 - h},{self.hem} "
        )
        right = (
            f"Q200,{self.hem + sag} {200 + h},{self.hem} Q{200 + c - 1},{mid:.1f} {200 + c},{self.pit} "
            f"Q{200 + s - 9},{self.point + 40} {200 + s},{self.point} L{200 + self.neck},{self.top} "
            f"Q200,{self.top + 10} {200 - self.neck},{self.top} Z"
        )
        return left + right

    def side(self, y: float) -> float:
        """How far the body's side lies from its middle at ``y``, below the arm."""
        t = max(0.0, (y - self.pit) / (self.hem - self.pit))
        mid = self.chest - 1
        return (1 - t) ** 2 * self.chest + 2 * t * (1 - t) * mid + t * t * self.skirt

    def outer(self, t: float) -> Point:
        """The sleeve's outer edge, from the shoulder (0) to the cuff (1)."""
        a = (200 - self.shoulder, self.point)
        b = (200 - self.shoulder - (200 - self.shoulder - self.out) * 0.62, self.point + 26)
        return bend(a, b, (self.out, self.end), t)

    def inner(self, t: float) -> Point:
        """The sleeve's inner edge, from under the arm (0) to the cuff (1)."""
        a = (200 - self.chest + 16, self.pit - 34)
        c = (self.out + self.cuff, self.end + 9)
        return bend(a, ((a[0] + c[0]) / 2 + 3, (a[1] + c[1]) / 2 - 6), c, t)

    def sleeve(self, start: float = 0.0, end: float = 1.0) -> str:
        """The left sleeve between two shares of its length."""
        steps = [start + (end - start) * i / 10 for i in range(11)]
        down = " L".join(f"{x:.1f},{y:.1f}" for x, y in map(self.outer, steps))
        up = " L".join(f"{x:.1f},{y:.1f}" for x, y in map(self.inner, reversed(steps)))
        (x0, y0), (x1, y1) = self.outer(end), self.inner(end)
        return f"M{down} Q{(x0 + x1) / 2:.1f},{(y0 + y1) / 2 + 5:.1f} {up} Z"


def bend(a: Point, b: Point, c: Point, t: float) -> Point:
    """The point ``t`` along the curve from ``a`` to ``c`` that ``b`` pulls."""
    u = 1 - t
    return (
        u * u * a[0] + 2 * u * t * b[0] + t * t * c[0],
        u * u * a[1] + 2 * u * t * b[1] + t * t * c[1],
    )


def arms(fit: Fit, paint: str, cloth: str, start: float = 0.0, end: float = 1.0) -> list[str]:
    """Both sleeves, with the creases inside the elbow and the light down the arm."""
    out: list[str] = []
    for d in sides(fit.sleeve(start, end)):
        out += piece(d, paint, cloth, "arm")
    creases = []
    for t in (0.36, 0.45, 0.56):
        (x0, y0), (x1, y1) = fit.inner(t), fit.outer(t)
        x, y = x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.62
        creases.append(f"M{x0:.1f},{y0:.1f} Q{(x + x0) / 2:.1f},{y0 + 6:.1f} {x:.1f},{y:.1f} Q{(x + x0) / 2:.1f},{y0 + 15:.1f} {x0:.1f},{y0 + 11:.1f} Z")  # fmt: skip
    out += [_dim(d, 0.12) for c in creases for d in sides(c)]
    run = [fit.outer(t) for t in (0.16, 0.45, 0.8)]
    lit = "M" + " L".join(f"{x + fit.cuff * 0.3:.1f},{y + 4:.1f}" for x, y in run)
    return out + [_highlight(d, 3.4, 0.3) for d in sides(lit)]


def drape(fit: Fit) -> list[str]:
    """The soft folds of the body: hollows from the arms and up from the hem, lit beside."""
    p, h, w = fit.pit, fit.hem, fit.skirt
    up = h - (h - p) * 0.55
    hollows = (
        f"M{200 - fit.chest + 2},{p + 6} Q{200 - fit.chest + 32},{p + 20} {200 - fit.chest + 46},{p + 56} Q{200 - fit.chest + 22},{p + 34} {200 - fit.chest + 2},{p + 28} Z",
        f"M{200 - w * 0.72:.1f},{h + 1} Q{200 - w * 0.6:.1f},{h - 50} {200 - w * 0.7:.1f},{up:.1f} Q{200 - w * 0.45:.1f},{h - 60} {200 - w * 0.5:.1f},{h + 2} Z",
    )
    lit = f"M{200 - w * 0.8:.1f},{h - 6} Q{200 - w * 0.7:.1f},{h - 54} {200 - w * 0.77:.1f},{up + 8:.1f}"
    return [
        *[_dim(d, 0.1) for c in hollows for d in sides(c)],
        *[_highlight(d, 3, 0.26) for d in sides(lit)],
    ]


def bottom(fit: Fit, deep: float, sag: float = 7) -> str:
    """The band ``deep`` high at the body's hem, on the body's own sides."""
    top = fit.hem - deep
    a, w = fit.side(top), fit.skirt
    return (
        f"M{200 - a:.1f},{top} Q200,{top + sag} {200 + a:.1f},{top} L{200 + w},{fit.hem} "
        f"Q200,{fit.hem + sag} {200 - w},{fit.hem} Z"
    )


def hem(d: str, paint: str, cloth: str, lines: Sequence[str] = ()) -> list[str]:
    """The hem ``d``, marked as the part a title can name (``part-hem``), with ``lines`` on it (its
    ribs, its gathers). A named hem is drawn again in its color with these lines still on it."""
    own = ' class="part-hem"'
    return [
        *piece(d, paint, cloth, "flat", "part-hem", 2.4),
        *[_path(f"{line} Z", paint, 1.2, f'{own} stroke-opacity=".3"', "#000000") for line in lines],
    ]  # fmt: skip


def ribs(a: Point, b: Point, c: Point, d: Point, n: int, sag: float = 0.0) -> list[str]:
    """``n`` rib lines across the band from its upper edge ``a``-``b`` to its lower ``d``-``c``,
    whose middles hang ``sag`` lower."""
    out = []
    for i in range(1, n):
        t = i / n
        fall = 2 * t * (1 - t) * sag
        out.append(
            f"M{a[0] + (b[0] - a[0]) * t:.1f},{a[1] + (b[1] - a[1]) * t + fall + 2:.1f} "
            f"L{d[0] + (c[0] - d[0]) * t:.1f},{d[1] + (c[1] - d[1]) * t + fall - 2:.1f}"
        )
    return out


def rib_hem(fit: Fit, paint: str, deep: float = 30, pull: float = 7, n: int = 30) -> list[str]:
    """A knitted hem band under the body, drawn in ``pull`` on each side."""
    x, y, z = fit.skirt - pull, fit.hem, fit.hem + deep
    d = (
        f"M{200 - x},{y - 2} Q200,{y + 5} {200 + x},{y - 2} Q{200 + x + 2},{z - 14} {200 + x - 2},{z} "
        f"Q200,{z + 7} {200 - x + 2},{z} Q{200 - x - 2},{z - 14} {200 - x},{y - 2} Z"
    )
    lines = ribs((200 - x, y - 2), (200 + x, y - 2), (200 + x - 2, z), (200 - x + 2, z), n, 7)
    return hem(d, paint, "", lines)


def rib_cuffs(fit: Fit, paint: str, tone: str, deep: float = 27) -> list[str]:
    """Knitted cuffs under the sleeves, narrower than they are."""
    (x0, y0), (x1, y1) = fit.outer(1), fit.inner(1)
    a, b = (x0 + 5, y0 - 1), (x1 - 5, y1 - 2)
    c, e = (b[0] - 2, b[1] + deep), (a[0] - 3, a[1] + deep - 1)
    d = f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} L{c[0]:.1f},{c[1]:.1f} Q{(c[0] + e[0]) / 2:.1f},{c[1] + 3:.1f} {e[0]:.1f},{e[1]:.1f} Z"
    lines = " ".join(ribs(a, b, c, e, 7))
    out: list[str] = []
    for own in sides(d):
        out += piece(own, paint, "", "arm", "", 2.4)
    return out + [_line(own, 1.2, ' stroke-opacity=".7"', seam(tone)) for own in sides(lines)]


def shirt_cuffs(fit: Fit, paint: str, cloth: str, color: str, button: str) -> list[str]:
    """Sewn cuffs with a row of stitches and a button."""
    (x0, y0), (x1, y1) = fit.outer(0.9), fit.inner(0.9)
    out: list[str] = []
    for d in sides(fit.sleeve(0.88, 1.0)):
        out += piece(d, paint, cloth, "arm", "", 2.2)
    out += [
        stitches(d, seam(color))
        for d in sides(f"M{x0 + 2:.1f},{y0 + 1:.1f} L{x1 - 1:.1f},{y1 + 1:.1f}")
    ]
    (x2, y2), (x3, y3) = fit.outer(0.95), fit.inner(0.95)
    x, y = x3 + (x2 - x3) * 0.24, y3 + (y2 - y3) * 0.24
    return out + [dot(x, y, 4, button), dot(400 - x, y, 4, button)]


# --------------------------------------------------------------------------
# Padding
# --------------------------------------------------------------------------


def pad(a: Point, b: Point, c: Point, d: Point, puff: float, sag: float) -> str:
    """One baffle: ``a``-``b`` its upper seam, ``d``-``c`` its lower, both hanging ``sag`` lower in
    the middle, and its two ends blown ``puff`` out."""

    def end(p: Point, q: Point, sign: int) -> str:
        length = math.dist(p, q) or 1.0
        nx, ny = (p[1] - q[1]) / length, (q[0] - p[0]) / length
        x, y = (p[0] + q[0]) / 2 + nx * puff * 2 * sign, (p[1] + q[1]) / 2 + ny * puff * 2 * sign
        return f"Q{x:.1f},{y:.1f} {q[0]:.1f},{q[1]:.1f}"

    return (
        f"M{a[0]:.1f},{a[1]:.1f} {end(a, d, 1)} "
        f"Q{(d[0] + c[0]) / 2:.1f},{(d[1] + c[1]) / 2 + sag:.1f} {c[0]:.1f},{c[1]:.1f} {end(c, b, 1)} "
        f"Q{(a[0] + b[0]) / 2:.1f},{(a[1] + b[1]) / 2 + sag:.1f} {a[0]:.1f},{a[1]:.1f} Z"
    )


def pads(shapes: Sequence[str], paint: str, cloth: str, last: str = "") -> list[str]:
    """Baffles one under the other: their joint outline in ink, then each in ``paint``, blown up by
    its own light. ``last`` marks the lowest (a hem)."""
    out = [_path(d, paint, 5.2) for d in shapes]
    for i, d in enumerate(shapes):
        cls = f' class="{last}"' if last and i == len(shapes) - 1 else ""
        out.append(f'<path d="{d}" fill="{paint}"{cls}/>')
        if cloth in CLOTHS:
            out.append(_over(d, f"jk-{cloth}"))
        out.append(_over(d, "jk-pad"))
        out.append(_over(d, "jk-side"))
    return out


def puckers(
    a: Point, b: Point, sag: float, color: str, step: float = 13, cls: str = "channel"
) -> str:
    """The seam between two baffles and the little creases its stitches pull in the cloth."""
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag)
    n = max(3, round(math.dist(a, b) / step))
    marks = []
    for i in range(1, n):
        x, y = bend(a, mid, b, i / n)
        lean, high = 2.4 * math.sin(i * 2.3), 5 + 2.5 * math.sin(i * 1.7)
        marks.append(f"M{x + lean:.1f},{y - high:.1f} Q{x:.1f},{y:.1f} {x - lean:.1f},{y + high * 0.9:.1f}")  # fmt: skip
    run = f"M{a[0]:.1f},{a[1]:.1f} Q{mid[0]:.1f},{mid[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
    return group(
        cls,
        _line(run, 1.8, "", color),
        _line(" ".join(marks), 1.2, ' stroke-opacity=".5"', color),
    )


def outline(d: str, steps: int = 8) -> list[Point]:
    """The corners of the shape ``d`` (``M``, ``L``, ``Q`` and ``Z``), its curves cut in ``steps``."""
    out: list[Point] = []
    pull: Point | None = None
    for tok in d.split():
        if "," not in tok:
            continue
        x, y = (float(n) for n in tok.lstrip("MLQ").split(","))
        if tok[0] == "Q":
            pull = (x, y)
        elif pull is None:
            out.append((x, y))
        else:
            start = out[-1]
            out += [bend(start, pull, (x, y), i / steps) for i in range(1, steps + 1)]
            pull = None
    return out


def _crossings(ring: Sequence[Point], lean: int, k: float) -> list[Point]:
    """Where the line ``y = lean * x + k`` crosses the edge of ``ring``, from left to right."""
    hits = []
    for a, b in pairwise([*ring, ring[0]]):
        da, db = a[1] - lean * a[0] - k, b[1] - lean * b[0] - k
        if (da < 0) != (db < 0):
            t = da / (da - db)
            hits.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return sorted(hits)


def holds(ring: Sequence[Point], x: float, y: float) -> bool:
    """Whether the point lies in the shape."""
    return bisect_left([hit[0] for hit in _crossings(ring, 1, y - x)], x) % 2 == 1


def diamonds(shape: str, color: str, size: float = 34) -> str:
    """Diamond quilting over ``shape``: crossed seams that end at its edge, and between them each
    whole diamond blown up by a light of its own (``diamond``)."""
    ring, half = outline(shape), size / 2
    xs, ys = [x for x, _ in ring], [y for _, y in ring]
    seams, lit, low = [], [], []
    for lean in (1, -1):
        ks = [y - lean * x for x in (min(xs), max(xs)) for y in (min(ys), max(ys))]
        first, last = math.ceil(min(ks) / size), math.floor(max(ks) / size)
        for i in range(first, last + 1):
            hits = _crossings(ring, lean, i * size)
            for (x0, y0), (x1, y1) in list(pairwise(hits))[::2]:
                seams.append(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}")
    # the seams y = x + i * size and y = -x + n * size cross at x = (n - i) * half
    for i in range(math.floor(min(ys) / half), math.ceil(max(ys) / half) + 1):
        for n in range(math.floor(min(xs) / half), math.ceil(max(xs) / half) + 1):
            x, y = n * half, i * half
            corners = ((x - half, y), (x + half, y), (x, y - half), (x, y + half))
            if (i + n) % 2 == 0 or not all(holds(ring, *c) for c in corners):
                continue
            lit.append(f"M{x - half * 0.55:.1f},{y - 1:.1f} Q{x - 2:.1f},{y - half * 0.5:.1f} {x + 1:.1f},{y - half * 0.62:.1f}")  # fmt: skip
            low.append(f"M{x - half + 3:.1f},{y + 1:.1f} L{x:.1f},{y + half - 2:.1f} L{x + half - 3:.1f},{y + 1:.1f} Q{x:.1f},{y + half * 0.45:.1f} {x - half + 3:.1f},{y + 1:.1f} Z")  # fmt: skip
    return group(
        "diamond",
        _dim(" ".join(low), 0.13),
        _highlight(" ".join(lit), 3.2, 0.4),
        _line(" ".join(seams), 1.5, "", color),
    )


# --------------------------------------------------------------------------
# Neck
# --------------------------------------------------------------------------


def inside(color: str) -> str:
    """The lining's color, seen in an open neck or a hood."""
    return _tint(color, 0.16) if dark(color) else _shade(color, 0.42)


def stand(fit: Fit, paint: str, cloth: str, color: str, high: float = 20, open_: bool = True) -> list[str]:  # fmt: skip
    """A collar that stands round the neck, its lining seen over its front edge."""
    n, y = fit.neck + 3, fit.top + 8
    ring = f"M{200 - n},{y} Q{200 - n - 2},{y - high * 0.7:.1f} {200 - n + 6},{y - high} Q200,{y - high - 9} {200 + n - 6},{y - high} Q{200 + n + 2},{y - high * 0.7:.1f} {200 + n},{y} Q200,{y + 17} {200 - n},{y} Z"
    mouth = f"M{200 - n + 6},{y - high} Q200,{y - high - 9} {200 + n - 6},{y - high} Q200,{y - high + 12} {200 - n + 6},{y - high} Z"
    out = piece(ring, paint, cloth, "flat", "", 2.6)
    if open_:
        out.append(_path(mouth, inside(color), LW_DETAIL))
    return out


def points(fit: Fit, paint: str, cloth: str, color: str, point: float = 46) -> list[str]:
    """A shirt collar: the inside of the neck, its label, and two pointed leaves."""
    n, y = fit.neck, fit.top
    neck = f"M{200 - n},{y - 6} Q200,{y - 15} {200 + n},{y - 6} Q{200 + n * 0.5:.1f},{y + 18} 200,{y + 30} Q{200 - n * 0.5:.1f},{y + 18} {200 - n},{y - 6} Z"
    leaf = f"M{200 - n + 2},{y - 9} Q{200 - n - 14},{y + 2} {200 - n - 22},{y + point - 20} L{200 - n + 4},{y + point} L200,{y + 28} Q{200 - n * 0.55:.1f},{y + 16} {200 - n + 2},{y - 9} Z"
    row = f"M{200 - n - 17},{y + point - 24} L{200 - n + 3},{y + point - 7} L194,{y + 28}"
    out = [
        _path(neck, inside(color), LW_DETAIL),
        _path(f"M187,{y + 1} L213,{y + 1} L213,{y + 11} L187,{y + 11} Z", "#f6f3ea", 1),
    ]
    for d in sides(leaf):
        out += [_dim(moved(d, 1, 6), 0.2), *piece(d, paint, cloth, "flat", "", 2.4)]
    return out + [stitches(d, seam(color)) for d in sides(row)]


def hood(fit: Fit, paint: str, cloth: str, color: str, high: float = 84, wide: float = 60, lining: str = "") -> list[str]:  # fmt: skip
    """A hood standing up behind the neck: a deep crown with a seam over it, the dark inside of its
    back in a tall face opening, its bound edge, and its two fronts crossing at the throat."""
    y, n = fit.top, fit.neck
    top = y - high
    crown = (
        f"M{200 - n - 12},{y + 16} Q{200 - wide - 10},{y - high * 0.22:.1f} {200 - wide + 2},{y - high * 0.62:.1f} "
        f"Q{200 - wide * 0.62:.1f},{top} 200,{top} Q{200 + wide * 0.62:.1f},{top} {200 + wide - 2},{y - high * 0.62:.1f} "
        f"Q{200 + wide + 10},{y - high * 0.22:.1f} {200 + n + 12},{y + 16} Q200,{y + 40} {200 - n - 12},{y + 16} Z"
    )
    w = wide * 0.62
    face = (
        f"M200,{y + 24} Q{200 - w - 4:.1f},{y - 2} {200 - w:.1f},{y - high * 0.42:.1f} Q{200 - w * 0.8:.1f},{top + 17} 200,{top + 16} "
        f"Q{200 + w * 0.8:.1f},{top + 17} {200 + w:.1f},{y - high * 0.42:.1f} Q{200 + w + 4:.1f},{y - 2} 200,{y + 24} Z"
    )
    k = w + 8
    edge = (
        f"M196,{y + 32} Q{200 - k - 6:.1f},{y} {200 - k:.1f},{y - high * 0.42:.1f} Q{200 - k * 0.84:.1f},{top + 9} 200,{top + 8} "
        f"Q{200 + k * 0.84:.1f},{top + 9} {200 + k:.1f},{y - high * 0.42:.1f} Q{200 + k + 6:.1f},{y} 204,{y + 32}"
    )
    back = lining or inside(color)
    return [
        group(
            "hood",
            *piece(crown, paint, cloth),
            _line(f"M200,{top} L200,{top + 16}", 1.8, "", seam(color)),
            _highlight(f"M{200 - wide - 1:.1f},{y - high * 0.2:.1f} Q{200 - wide + 4:.1f},{y - high * 0.75:.1f} {200 - wide * 0.4:.1f},{top + 7}", 5, 0.4),
            _path(face, back, 2.6),
            _dim(f"M200,{y + 24} Q{200 - w - 4:.1f},{y - 2} {200 - w:.1f},{y - high * 0.42:.1f} Q{200 - w * 0.8:.1f},{top + 17} 200,{top + 16} Q{200 - w * 0.3:.1f},{y - high * 0.4:.1f} 200,{y + 24} Z", 0.24),
            _line(f"M200,{top + 16} L200,{y - 14}", 1.3, ' stroke-opacity=".5"', seam(back)),
            stitches(edge, seam(color)),
        )
    ]  # fmt: skip


def cords(fit: Fit, long: float, tip: str = METAL, tone: str = "#efe9da") -> list[str]:
    """The two drawcords from the eyelets of a hood, with their tips."""
    y = fit.top + 26
    out: list[str] = []
    left, right = sides(f"M178,{y} Q170,{y + long * 0.5:.1f} 176,{y + long:.1f}")
    for d, x in ((left, 176), (right, 224)):
        out += [_dim(moved(f"{d} Z", 3, 2), 0.1), _line(d, 5.6), _line(d, 3.4, "", tone)]
        out.append(
            _path(
                f"M{x - 2.6},{y + long - 1:.1f} L{x + 2.6},{y + long - 1:.1f} L{x + 2.2},{y + long + 11:.1f} L{x - 2.2},{y + long + 11:.1f} Z",
                tip,
                1.1,
            )
        )
    return out + [dot(178, y, 4, METAL, "eyelet"), dot(222, y, 4, METAL, "eyelet")]


# --------------------------------------------------------------------------
# Fastenings and pockets
# --------------------------------------------------------------------------


def dot(x: float, y: float, r: float, color: str, cls: str = "sewn") -> str:
    """A small round of metal or horn: a stud, an eyelet, a cuff's button."""
    return (
        f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{color}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="{x - r * 0.3:.1f}" cy="{y - r * 0.3:.1f}" r="{r * 0.32:.1f}" fill="#ffffff" fill-opacity=".75"/>'
    )


def button(x: float, y: float, r: float, color: str) -> str:
    """A sewn button with four holes and the shade under it."""
    holes = " ".join(f"M{x + dx * r * 0.28:.1f},{y + dy * r * 0.28:.1f} h.1" for dx in (-1, 1) for dy in (-1, 1))  # fmt: skip
    return (
        f'<circle cx="{x + 1:.1f}" cy="{y + 2:.1f}" r="{r * 1.08:.1f}" fill="#000000" fill-opacity=".25"/>'
        + dot(x, y, r, color, "button")
        + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.68:.1f}" fill="none" stroke="#000000" stroke-opacity=".35" stroke-width="1"/>'
        + _line(holes, 1.6, "", _shade(color, 0.6))
    )


def zipper(top: float, end: float, color: str, tab: str = "", width: float = 8) -> list[str]:
    """A zip down the middle: its tape, its metal teeth, and its slider with a pull of ``tab``."""
    run = f"M200,{top} L200,{end}"
    return [
        _line(run, width + 2.4),
        _line(run, width, "", _shade(color, 0.5) if not dark(color) else _tint(color, 0.14)),
        _line(run, 3.8, ' stroke-dasharray="1.9 1.7"', "#dfe3e7"),
        _path(f"M194.5,{top + 2} L205.5,{top + 2} L204,{top + 13} L196,{top + 13} Z", METAL, 1.2),
        _path(f"M197,{top + 12} L203,{top + 12} L204,{top + 31} Q200,{top + 35} 196,{top + 31} Z", tab or METAL, 1.2),
    ]  # fmt: skip


def slash(
    at: tuple[float, float, float, float], paint: str, cloth: str, w: float = 12
) -> list[str]:
    """Both slanted hand pockets, each a welt ``w`` wide between two points."""
    x0, y0, x1, y1 = at
    out = []
    for d in sides(f"M{x0},{y0} L{x0 + w},{y0 + 3} L{x1 + w},{y1 + 3} L{x1},{y1} Z"):
        out.append(group("pocket", _dim(moved(d, 3, 3), 0.24), *piece(d, paint, cloth, "flat", "", 2.2)))  # fmt: skip
    return out


def zip_pockets(at: tuple[float, float, float, float], color: str) -> list[str]:
    """Both slanted hand pockets, shut by a zip."""
    x0, y0, x1, y1 = at
    out = []
    for d in sides(f"M{x0},{y0} L{x1},{y1}"):
        out.append(
            group("pocket", _line(d, 9), _line(d, 6.4, "", other(color, 0.4)), _line(d, 2.6, ' stroke-dasharray="1.8 1.6"', "#dfe3e7"))
        )  # fmt: skip
    return out + [dot(x, y0 + 3, 3.2, METAL, "zip-pull") for x in (x0, 400 - x0)]


def patch(
    box: tuple[float, float, float, float], paint: str, cloth: str, color: str,
    flap: float = 0.0, stud: str = "", thread: str = "",
) -> list[str]:  # fmt: skip
    """Both patch pockets in ``box`` (left, top, width, height), each a ``pocket``: its bag, its
    double stitching and, ``flap`` deep, a pointed flap shut by a ``stud``."""
    x, y, w, h = box
    m, r = x + w / 2, x + w
    row = thread or seam(color)
    bag = f"M{x},{y} L{r},{y} L{r},{y + h - 9} L{r - 9},{y + h} L{x + 9},{y + h} L{x},{y + h - 9} Z"
    inner = f"M{x + 4},{y + 3} L{x + 4},{y + h - 11} L{x + 11},{y + h - 4} L{r - 11},{y + h - 4} L{r - 4},{y + h - 11} L{r - 4},{y + 3}"
    lid = f"M{x - 2},{y - 4} L{r + 2},{y - 4} L{r + 2},{y + flap - 7:.1f} L{m},{y + flap:.1f} L{x - 2},{y + flap - 7:.1f} Z"
    edge = f"M{x + 2},{y + flap - 11:.1f} L{m},{y + flap - 4.5:.1f} L{r - 2},{y + flap - 11:.1f}"
    out = []
    for i, cx in enumerate((m, 400 - m)):
        d = sides(bag)[i]
        own = [_dim(moved(d, 2, 4), 0.18), *piece(d, paint, cloth, "flat", "", 2.2), stitches(sides(inner)[i], row)]  # fmt: skip
        if flap:
            top = sides(lid)[i]
            own += [_dim(moved(top, 1, 4), 0.2), *piece(top, paint, cloth, "flat", "", 2.2), stitches(sides(edge)[i], row)]  # fmt: skip
            own.append(dot(cx, y + flap - 10, 4.2, stud or METAL))
        else:
            own.append(stitches(sides(f"M{x + 3},{y + 9} L{r - 3},{y + 9}")[i], row))
        out.append(group("pocket", *own))
    return out


def horn(color: str) -> str:
    """The color of the buttons on cloth of ``color``: they stand out from it."""
    return _tint(color, 0.4) if dark(color) else _shade(color, 0.55)
