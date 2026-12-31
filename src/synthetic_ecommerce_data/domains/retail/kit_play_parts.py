"""The outlines and the light of night lights, toy figures and toy vehicles (#1197).

An outline is a smooth closed curve through a few points (:func:`blob`), as a molded or a carved toy
has, and :func:`solid` paints one in its own color and lays a light over it. :data:`LIGHT` goes once
in a drawing: its ids are fixed, because every copy of it is the same. The light comes from the
upper left, as in :mod:`ground_shadow`.
"""

# ruff: noqa: E501 -- the drawn marks read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_garments import smooth

Point = tuple[float, float]
Stop = tuple[float, str, float]

LIT, DARK, WARM = "#ffffff", "#000000", "#ffe39a"
#: The width of a figure's outline, and of a part's on it.
EDGE, PART = 2.6, 1.8


def _stops(stops: tuple[Stop, ...]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{ink}" stop-opacity="{alpha:g}"/>'
        for at, ink, alpha in stops
    )


def _radial(gid: str, cx: float, cy: float, r: float, *stops: Stop) -> str:
    return (
        f'<radialGradient id="play-{gid}" cx="{cx:g}" cy="{cy:g}" r="{r:g}">'
        f"{_stops(stops)}</radialGradient>"
    )


def _linear(gid: str, x2: float, y2: float, *stops: Stop) -> str:
    return (
        f'<linearGradient id="play-{gid}" x1="0" y1="0" x2="{x2:g}" y2="{y2:g}">'
        f"{_stops(stops)}</linearGradient>"
    )


#: ``round`` lies over a plump body, ``matte`` over one with no gloss, ``drum`` over an upright
#: round part, ``slab`` over a side lit from above, ``ball`` over a wheel hub or a head. ``glow``
#: is the lamp inside a night light, ``rim`` the thicker edge of its shell and ``halo`` its light
#: on what is round it.
LIGHT = (
    _radial("round", 0.36, 0.24, 0.86, (0, LIT, 0.5), (0.34, LIT, 0.08), (0.52, DARK, 0),
            (1, DARK, 0.4))
    + _radial("matte", 0.38, 0.2, 0.92, (0, LIT, 0.26), (0.5, LIT, 0), (0.6, DARK, 0),
              (1, DARK, 0.34))
    + _linear("drum", 1, 0, (0, DARK, 0.12), (0.2, LIT, 0.55), (0.48, LIT, 0), (1, DARK, 0.3))
    + _linear("slab", 0, 1, (0, LIT, 0.42), (0.26, LIT, 0.08), (0.5, DARK, 0), (1, DARK, 0.34))
    + _radial("ball", 0.34, 0.3, 0.72, (0, LIT, 0.7), (0.4, LIT, 0.06), (0.6, DARK, 0),
              (1, DARK, 0.4))
    + _radial("glow", 0.48, 0.56, 0.56, (0, "#fffdf2", 0.95), (0.34, "#fff3c4", 0.74),
              (0.74, WARM, 0.22), (1, WARM, 0))
    + _radial("rim", 0.46, 0.44, 0.66, (0, DARK, 0), (0.66, DARK, 0), (1, DARK, 0.26))
    + _radial("halo", 0.5, 0.5, 0.5, (0, "#ffd977", 0.62), (0.6, "#ffe08c", 0.36), (1, WARM, 0))
)  # fmt: skip


def blob(*points: Point) -> str:
    """The smooth closed outline through ``points``. A point given twice is a corner, which the
    curve reaches straight."""
    ring = [pt for k, pt in enumerate(points) if pt != points[k - 1]]
    corners = {pt for k, pt in enumerate(points) if pt == points[k - 1]}
    n = len(ring)

    def slope(k: int) -> Point:
        if ring[k] in corners:
            return (0.0, 0.0)
        before, after = ring[k - 1], ring[(k + 1) % n]
        return ((after[0] - before[0]) / 6, (after[1] - before[1]) / 6)

    out = [f"M{ring[0][0]:g},{ring[0][1]:g}"]
    for k in range(n):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % n]
        (ax, ay), (bx, by) = slope(k), slope((k + 1) % n)
        out.append(f"C{x0 + ax:.1f},{y0 + ay:.1f} {x1 - bx:.1f},{y1 - by:.1f} {x1:g},{y1:g}")
    return " ".join(out) + " Z"


def curve(*points: Point) -> str:
    """The smooth open line through ``points``."""
    return f"M{points[0][0]:g},{points[0][1]:g} {smooth(list(points))}"


def oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as path data."""
    kx, ky = rx * 0.5523, ry * 0.5523
    return (
        f"M{cx - rx:g},{cy:g} C{cx - rx:g},{cy - ky:g} {cx - kx:g},{cy - ry:g} {cx:g},{cy - ry:g} "
        f"C{cx + kx:g},{cy - ry:g} {cx + rx:g},{cy - ky:g} {cx + rx:g},{cy:g} "
        f"C{cx + rx:g},{cy + ky:g} {cx + kx:g},{cy + ry:g} {cx:g},{cy + ry:g} "
        f"C{cx - kx:g},{cy + ry:g} {cx - rx:g},{cy + ky:g} {cx - rx:g},{cy:g} Z"
    )


def box(x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """A rectangle with corners rounded by ``r`` as path data."""
    x1, y1 = x + w, y + h
    return (
        f"M{x + r:g},{y:g} L{x1 - r:g},{y:g} Q{x1:g},{y:g} {x1:g},{y + r:g} L{x1:g},{y1 - r:g} "
        f"Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x + r:g},{y1:g} Q{x:g},{y1:g} {x:g},{y1 - r:g} "
        f"L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def drum(cx: float, top: float, rx: float, h: float, ry: float) -> str:
    """The side of an upright round part: straight down from ``top``, its foot curved by ``ry``."""
    kx, ky = rx * 0.5523, ry * 0.5523
    foot = top + h
    return (
        f"M{cx - rx:g},{top:g} L{cx - rx:g},{foot:g} "
        f"C{cx - rx:g},{foot + ky:g} {cx - kx:g},{foot + ry:g} {cx:g},{foot + ry:g} "
        f"C{cx + kx:g},{foot + ry:g} {cx + rx:g},{foot + ky:g} {cx + rx:g},{foot:g} "
        f"L{cx + rx:g},{top:g} Z"
    )


def star(cx: float, cy: float, outer: float, inner: float, soft: float) -> str:
    """A five-pointed star whose corners are rounded off by ``soft``, a share of each side."""
    corners = []
    for k in range(10):
        r = inner if k % 2 else outer
        a = math.pi * k / 5 - math.pi / 2
        corners.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    out: list[str] = []
    for k, (x, y) in enumerate(corners):
        (px, py), (nx, ny) = corners[k - 1], corners[(k + 1) % 10]
        out.append(
            f"{'L' if out else 'M'}{x + (px - x) * soft:.1f},{y + (py - y) * soft:.1f} "
            f"Q{x:.1f},{y:.1f} {x + (nx - x) * soft:.1f},{y + (ny - y) * soft:.1f}"
        )
    return " ".join(out) + " Z"


def wash(d: str, light: str, cls: str = "light") -> str:
    """``d`` under :data:`LIGHT`'s gradient ``light``."""
    return f'<path class="{cls}" d="{d}" fill="url(#play-{light})"/>'


def solid(d: str, color: str, light: str = "round", width: float = EDGE) -> list[str]:
    """``d`` in ``color`` under the gradient ``light``."""
    return [_path(d, color, width), wash(d, light)]


def flat(d: str, color: str, opacity: float = 1) -> str:
    """``d`` in ``color`` with no outline: paint on a part, or a shade across it."""
    see = f' fill-opacity="{opacity:g}"' if opacity < 1 else ""
    return f'<path d="{d}" fill="{color}"{see}/>'


def clip(cid: str, d: str) -> str:
    """The clip ``cid`` cut to the outline ``d``, for :func:`within`."""
    return f'<clipPath id="play-{cid}"><path d="{d}"/></clipPath>'


def within(cid: str, part: str) -> str:
    """The one element ``part`` cut to the outline of :func:`clip` ``cid``."""
    return part.replace(" d=", f' clip-path="url(#play-{cid})" d=', 1)


def eye(cx: float, cy: float, r: float) -> list[str]:
    """A round painted eye with the light in it."""
    return [
        flat(oval(cx, cy, r, r * 1.12), "#20242b"),
        flat(oval(cx - r * 0.32, cy - r * 0.4, r * 0.34, r * 0.36), LIT),
    ]


def ink(d: str, width: float = PART, opacity: float = 0.75, color: str = INK) -> str:
    """A line in ``color`` pressed into or painted on a part."""
    return _line(d, width, f' stroke-opacity="{opacity:g}"', color)


def gloss(d: str, width: float = 6, opacity: float = 0.6) -> str:
    return _highlight(d, width, opacity)


def grain(cid: str, x0: float, y0: float, x1: float, y1: float, color: str,
          step: float = 15) -> list[str]:  # fmt: skip
    """The grain of a wooden part between the corners given, cut to the clip ``cid``."""
    lines, k = [], 0
    while y0 + k * step <= y1:
        y, bow = y0 + k * step, 5 if k % 2 else -4
        third = (x1 - x0) / 3
        lines.append(
            f"M{x0:g},{y:g} C{x0 + third:g},{y + bow:g} {x1 - third:g},{y - bow:g} {x1:g},{y + 2:g}"
        )
        k += 1
    return [within(cid, ink(d, 1.3 + (i % 3) * 0.5, 0.34, color)) for i, d in enumerate(lines)]


#: The materials a record names that are laid down in their own grain.
GRAINED = frozenset({"Wooden", "Bamboo"})


def _specks(step: float) -> list[tuple[int, float, float]]:
    """Points scattered over the sheet about ``step`` apart, the same on every call."""
    across = int(400 / step)
    return [
        (j * across + i, step * (i + (j * 0.37 + i * j * 0.11) % 0.8), step * (j + (i * 0.43) % 0.7))
        for j in range(across)
        for i in range(across)
    ]


def skin(cid: str, material: str, color: str) -> list[str]:
    """What the surface of a body in ``color`` shows of its ``material``, cut to the clip ``cid``:
    the grain of wood, bamboo's straight fibers and nodes, felt's loose fibers, the pimples of
    soft rubber, the colored flecks of recycled plastic, or the sheen of resin or cast metal. A
    material not named here adds nothing."""
    dark, light = _shade(color, 0.5), _tint(color, 0.6)
    if material == "Wooden":
        return grain(cid, 10, 24, 390, 360, dark, 14)
    if material == "Bamboo":
        fibers = [within(cid, ink(f"M10,{y} L390,{y}", 1.1, 0.3, dark)) for y in range(30, 360, 9)]
        nodes = " ".join(f"M{x},20 L{x},360 M{x + 4},20 L{x + 4},360" for x in range(64, 390, 78))
        return [*fibers, within(cid, ink(nodes, 1.6, 0.4, dark))]
    if material == "Felt":
        return [
            within(cid, ink(f"M{x:.0f},{y:.0f} l{5 - k % 9},{4 - k % 7}", 1.2, 0.34, (dark, light)[k % 2]))
            for k, x, y in _specks(17)
        ]
    if material == "Rubber":
        dots = " ".join(oval(round(x), round(y), 1.3, 1.3) for _, x, y in _specks(19))
        return [within(cid, flat(dots, dark, 0.3))]
    if material == "Recycled Plastic":
        inks = (dark, light, "#7a9cc0", "#d98a6a")
        return [
            within(cid, flat(oval(round(x), round(y), 1.8 + k % 3 * 0.7, 1.5 + k % 2), inks[k % 4], 0.6))
            for k, x, y in _specks(27)
        ]
    if material in ("Resin", "Die-Cast"):
        lean = -60 if material == "Resin" else 60
        bands = ((90, 26), (134, 8), (262, 16))
        sheen = " ".join(f"M{x},0 L{x + w},0 L{x + w + lean},400 L{x + lean},400 Z" for x, w in bands)
        return [within(cid, flat(sheen, LIT, 0.2 if material == "Resin" else 0.26))]
    return []
