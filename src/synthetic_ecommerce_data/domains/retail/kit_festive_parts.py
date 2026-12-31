"""The outlines, the glass, the glitter, the twine and the pots that the decoration, tree, ornament
and garden kits share (gen#1197).

A decoration is an outline in one of the four finishes a record names (:func:`finished`): glitter
lies on it as specks, gilding runs round its edge, paint is a pattern on it and frost whitens it. The
light falls from the upper left, as in :mod:`kit_textured`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)

GOLD = "#d2a53a"
SILVER = "#c9ced4"
JUTE = "#b8945c"

Point = tuple[float, float]


def light(gid: str, lit: float = 0.42, dark: float = 0.34) -> str:
    """The gradient ``gid``: light from the upper left, shade at the lower right."""
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2=".8">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".44" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".58" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient>'
    )


def turned(gid: str, lit: float = 0.34, dark: float = 0.34) -> str:
    """The gradient ``gid`` of an upright round body: a band of light at its left."""
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000000" stop-opacity="{dark * 0.5:g}"/>'
        f'<stop offset=".26" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".52" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient>'
    )


def globe(gid: str, lit: float = 0.7, dark: float = 0.42) -> str:
    """The gradient ``gid`` of a ball: a soft light at its upper left, shade round its far edge."""
    return (
        f'<radialGradient id="{gid}" cx=".36" cy=".3" r=".78">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></radialGradient>'
    )


def washed(d: str, gid: str) -> str:
    """The light ``gid`` over ``d``."""
    return f'<path d="{d}" fill="url(#{gid})"/>'


def moved(transform: str, part: str) -> str:
    """``part`` in a group that ``transform`` moves."""
    return f'<g transform="{transform}">{part}</g>'


def dot(x: float, y: float, r: float, fill: str, width: float = 0, extra: str = "") -> str:
    """A round spot, outlined where ``width`` is given."""
    edge = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{fill}"{edge}{extra}/>'


def rounded(points: list[Point], r: float, valley: float | None = None) -> str:
    """The closed polygon through ``points`` with each corner rounded over ``r`` of its sides, or
    every second one over ``valley``."""
    d: list[str] = []
    for i, (x, y) in enumerate(points):
        over = r if valley is None or i % 2 == 0 else valley
        ends = []
        for px, py in (points[i - 1], points[(i + 1) % len(points)]):
            far = math.hypot(px - x, py - y)
            t = min(over, far * 0.48) / far
            ends.append((x + (px - x) * t, y + (py - y) * t))
        (ax, ay), (bx, by) = ends
        d.append(f"{'L' if d else 'M'}{ax:.1f},{ay:.1f} Q{x:.1f},{y:.1f} {bx:.1f},{by:.1f}")
    return " ".join(d) + " Z"


def star(cx: float, cy: float, outer: float, inner: float, turn: float = 0) -> list[Point]:
    """The ten corners of a five-pointed star, the top point first, turned ``turn`` degrees."""
    out = []
    for k in range(10):
        r = inner if k % 2 else outer
        a = math.pi * k / 5 - math.pi / 2 + math.radians(turn)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


#: The half of a snowflake's arm from its tip to the notch before the next arm, as (along, across)
#: shares of the flake's radius: a cut-glass one with a plated tip and a side branch, and a felt one
#: whose ends are rounded lobes.
ARMS = {
    "cut": ((1, 0), (0.9, 0.13), (0.79, 0.12), (0.77, 0.2), (0.87, 0.36), (0.74, 0.42), (0.6, 0.27), (0.55, 0.3)),
    "soft": ((1, 0), (1, 0.14), (0.78, 0.13), (0.84, 0.31), (0.68, 0.39), (0.54, 0.2), (0.4, 0.231)),
}  # fmt: skip


def flake(cx: float, cy: float, r: float, arm: str) -> list[Point]:
    """The corners of a six-armed snowflake of radius ``r`` with arms of one of :data:`ARMS`."""
    half = ARMS[arm]
    around = [*half, *((u, -v) for u, v in reversed(half[1:]))]
    out = []
    for k in range(6):
        a = math.radians(60 * k - 90)
        out += [
            (cx + r * (u * math.cos(a) - v * math.sin(a)), cy + r * (u * math.sin(a) + v * math.cos(a)))
            for u, v in (around[len(half) :] + around[: len(half)])
        ]
    return out


# --------------------------------------------------------------------------
# Finishes
# --------------------------------------------------------------------------

#: The finishes a decoration's record can name.
FINISHES = ("Glitter", "Gilded", "Painted", "Frosted")


@functools.cache
def specks(gid: str, colors: tuple[str, ...], n: int, size: float, tile: int = 64) -> str:
    """A tile of ``n`` specks in turn of each of ``colors``: glitter, frost or a felt's fibers."""
    rng = random.Random(gid)
    out = []
    for i in range(n):
        x, y = size + rng.random() * (tile - 2 * size), size + rng.random() * (tile - 2 * size)
        r = size * (0.5 + 0.5 * rng.random())
        out.append(
            f'<path d="M{x:.1f},{y - r:.1f} L{x + r * 0.7:.1f},{y:.1f} L{x:.1f},{y + r:.1f} L{x - r * 0.7:.1f},{y:.1f} Z" fill="{colors[i % len(colors)]}"/>'
        )
    return f'<pattern id="{gid}" width="{tile}" height="{tile}" patternUnits="userSpaceOnUse">{"".join(out)}</pattern>'


def contrast(base: str) -> str:
    """The color a pattern is painted in: white, or red on a pale ``base``."""
    r, g, b = (int(base[i : i + 2], 16) for i in (1, 3, 5))
    return "#b8342f" if 0.3 * r + 0.59 * g + 0.11 * b > 170 else "#ffffff"


def finished(
    d: str, inner: str, paint: str, base: str, finish: str, gid: str, spots: list[Point],
    width: float = LW, scale: float = 1.0,
) -> list[str]:  # fmt: skip
    """The outline ``d`` in ``paint`` under the light ``gid``, in ``finish``. ``inner`` is a smaller
    outline within it, or empty for none, and ``spots`` the places a painted pattern dots;
    ``scale`` sizes both."""
    tone = base.lstrip("#")
    body = [_path(d, paint, width), washed(d, gid)]

    def within(stroke: float, extra: str, color: str) -> list[str]:
        return [_line(inner, stroke * scale, extra, color)] if inner else []

    if finish == "Glitter":
        name = f"glitter-{tone}"
        colors = ("#ffffff", _tint(base, 0.6), _shade(base, 0.35), "#fff4c8", _shade(base, 0.18))
        return [specks(name, colors, 120, 2.6), *body, washed(d, name)]
    if finish == "Gilded":
        # leaf laid over the edge, and a fine line of it inside
        rim = [
            _path(d, INK, width + 9 * scale + 2),
            _path(d, GOLD, width + 5 * scale, stroke=GOLD),
        ]
        return [
            *rim,
            *body,
            _line(d, 3.4 * scale, "", GOLD),
            *within(4.6, "", _shade(GOLD, 0.4)),
            *within(3, "", _tint(GOLD, 0.2)),
        ]
    if finish == "Painted":
        color = contrast(base)
        return [
            *body,
            *within(5, "", color),
            *[dot(x, y, 5.5 * scale, color) for x, y in spots],
        ]
    if finish == "Frosted":
        return [
            specks("frost", ("#ffffff", "#eef6fb"), 90, 2.0),
            *body,
            f'<path d="{d}" fill="#ffffff" fill-opacity=".2"/>',
            washed(d, "frost"),
            *within(10, ' stroke-opacity=".22"', "#ffffff"),
        ]
    return body


# --------------------------------------------------------------------------
# Loops, twine and pots
# --------------------------------------------------------------------------


def twine(d: str, width: float = 4.5, color: str = JUTE) -> list[str]:
    """A two-ply cord along ``d``."""
    return [
        _line(d, width + 2.2),
        _line(d, width, "", color),
        _line(d, width, ' stroke-opacity=".35" stroke-dasharray="2 4"', "#3a2a14"),
    ]


def ribbon_bow(x: float, y: float, color: str, s: float = 1.0) -> list[str]:
    """A satin bow tied at (x, y), ``s`` times its size."""
    out = []
    for k in (-1, 1):
        out += [
            _path(f"M{x:g},{y:g} L{x + k * 24 * s:g},{y + 40 * s:g} L{x + k * 33 * s:g},{y + 30 * s:g} L{x + k * 40 * s:g},{y + 34 * s:g} Q{x + k * 24 * s:g},{y + 10 * s:g} {x:g},{y:g} Z", _shade(color, 0.12), LW_DETAIL),
            _path(f"M{x:g},{y:g} Q{x + k * 26 * s:g},{y - 28 * s:g} {x + k * 44 * s:g},{y - 14 * s:g} Q{x + k * 50 * s:g},{y + 12 * s:g} {x:g},{y:g} Z", color, LW_DETAIL),
            _highlight(f"M{x + k * 14 * s:g},{y - 9 * s:g} Q{x + k * 28 * s:g},{y - 18 * s:g} {x + k * 38 * s:g},{y - 9 * s:g}", 3 * s, 0.55),
        ]
    return [*out, _path(rounded([(x - 9 * s, y - 9 * s), (x + 9 * s, y - 9 * s), (x + 8 * s, y + 9 * s), (x - 8 * s, y + 9 * s)], 5 * s), _tint(color, 0.12), LW_DETAIL)]  # fmt: skip


def pot(
    cx: float, top: float, foot: float, wide: float, narrow: float, color: str, rim: float = 20,
) -> list[str]:  # fmt: skip
    """A round flower pot seen from a little above, ``wide`` half across its rim and ``narrow``
    half across its foot, open and full of soil. Its light is the gradient ``pot-light``."""
    ry, fy = wide * 0.12, narrow * 0.12
    lip = f"M{cx - wide:g},{top:g} L{cx - wide:g},{top + rim:g} A{wide:g},{ry:g} 0 0 0 {cx + wide:g},{top + rim:g} L{cx + wide:g},{top:g} Z"
    body = f"M{cx - wide + 7:g},{top + rim - 4:g} L{cx - narrow:g},{foot - fy:g} A{narrow:g},{fy:g} 0 0 0 {cx + narrow:g},{foot - fy:g} L{cx + wide - 7:g},{top + rim - 4:g} Z"
    return [
        turned("pot-light"),
        _path(body, color),
        washed(body, "pot-light"),
        _path(lip, color),
        washed(lip, "pot-light"),
        f'<ellipse cx="{cx:g}" cy="{top:g}" rx="{wide:g}" ry="{ry:g}" fill="{_shade(color, 0.25)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<ellipse cx="{cx:g}" cy="{top + 1:g}" rx="{wide - 9:g}" ry="{ry - 3:g}" fill="#46352a"/>',
    ]
