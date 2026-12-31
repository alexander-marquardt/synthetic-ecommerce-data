"""The light, the tray, the film and the label shared by the drawings of :mod:`tray_looks` (gen#1195).

A tray is seen from above and a little in front: its rim, the well the food lies in, and its front
wall. Every drawing starts with :func:`stage`, the gradients its parts are lit by. Food is outlined
in a darker tone of itself, not in the brand's ink, so a dashed brand does not dash a steak.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

Point = tuple[float, float]
BLACK = "#33363b"
CREAM = "#f6ead2"
#: The well of :func:`tray`: x0, y0, x1, y1.
WELL = (52.0, 66.0, 348.0, 298.0)


def _stops(stops: tuple[tuple[float, str, float], ...]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{opacity:g}"/>'
        for at, color, opacity in stops
    )


def stage(y: float, rx: float) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``y``."""
    lump = _stops(((0, "#ffffff", 0.5), (0.45, "#ffffff", 0.04), (0.7, "#000000", 0.05), (1, "#000000", 0.36)))
    side = _stops(((0, "#ffffff", 0.26), (0.4, "#ffffff", 0.02), (0.65, "#000000", 0.03), (1, "#000000", 0.28)))
    fall = _stops(((0, "#ffffff", 0.16), (0.35, "#ffffff", 0), (0.7, "#000000", 0.02), (1, "#000000", 0.26)))
    well = _stops(((0, "#000000", 0), (0.74, "#000000", 0.02), (1, "#000000", 0.4)))
    return [
        f'<radialGradient id="food-lump" cx=".36" cy=".28" r=".8">{lump}</radialGradient>',
        f'<linearGradient id="food-side" x1="0" y1="0" x2="1" y2="0">{side}</linearGradient>',
        f'<linearGradient id="food-fall" x1="0" y1="0" x2="0" y2="1">{fall}</linearGradient>',
        f'<radialGradient id="food-well" cx=".5" cy=".5" r=".72">{well}</radialGradient>',
        light.ground(y, rx),
    ]


def over(d: str, gid: str) -> str:
    """The light of gradient ``gid`` laid over ``d``."""
    return f'<path d="{d}" fill="url(#food-{gid})"/>'


def box(x0: float, y0: float, x1: float, y1: float, r: float = 18) -> str:
    """A rounded rectangle as a path."""
    return (
        f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} "
        f"L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} "
        f"L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} "
        f"L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"
    )


def curve(pts: Sequence[Point]) -> str:
    """The smooth closed outline that rounds off the corners of the polygon ``pts``."""
    mids = [((ax + bx) / 2, (ay + by) / 2) for (ax, ay), (bx, by) in pairwise([*pts, pts[0]])]
    out = f"M{mids[-1][0]:.1f},{mids[-1][1]:.1f}"
    for i, (x, y) in enumerate(pts):
        mx, my = mids[i]
        out += f" Q{x:.1f},{y:.1f} {mx:.1f},{my:.1f}"
    return out + " Z"


def at(pts: Sequence[Point], cx: float, cy: float, scale: float = 1.0, turn: float = 0.0) -> list[Point]:
    """``pts``, drawn about (0, 0), scaled, turned ``turn`` degrees and moved to (cx, cy)."""
    c, s = math.cos(math.radians(turn)) * scale, math.sin(math.radians(turn)) * scale
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def pebble(rng: random.Random, cx: float, cy: float, rx: float, ry: float, turn: float = 0.0, wobble: float = 0.12) -> str:
    """An uneven oval: a chunk, a bean, a potato."""
    ring = []
    for i in range(9):
        a = math.tau * i / 9
        r = 1.08 + rng.uniform(-wobble, wobble)
        ring.append((math.cos(a) * rx * r, math.sin(a) * ry * r))
    return curve(at(ring, cx, cy, 1.0, turn))


def lump(d: str, color: str, width: float = 1.8, drop: float = 4.0) -> list[str]:
    """A rounded piece of food ``d``: its shadow, itself, and the light on it."""
    return [
        f'<g transform="translate({drop * 0.5:g} {drop:g})">{_dim(d, 0.28)}</g>',
        _path(d, color, width, stroke=_shade(color, 0.42)),
        over(d, "lump"),
    ]


def specks(rng: random.Random, n: int, area: tuple[float, float, float, float], color: str, size: float = 3.0) -> str:
    """``n`` small flecks (pepper, herbs) in the oval that ``area`` (x0, y0, x1, y1) holds, one path."""
    x0, y0, x1, y1 = area
    d = []
    for _ in range(n):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random())
        x = (x0 + x1) / 2 + math.cos(a) * r * (x1 - x0) / 2
        y = (y0 + y1) / 2 + math.sin(a) * r * (y1 - y0) / 2
        t = rng.uniform(0, math.tau)
        dx, dy = math.cos(t) * size, math.sin(t) * size
        d.append(f"M{x - dx / 2:.1f},{y - dy / 2:.1f} L{x + dx / 2:.1f},{y + dy / 2:.1f}")
    return _line(" ".join(d), size * 0.8, stroke=color)


def scatter(rng: random.Random, n: int, area: tuple[float, float, float, float], gap: float) -> list[Point]:
    """Up to ``n`` points in ``area``, each at least ``gap`` from the others, back to front."""
    x0, y0, x1, y1 = area
    out: list[Point] = []
    for _ in range(n * 30):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if len(out) < n and all(math.hypot(x - a, y - b) >= gap for a, b in out):
            out.append((x, y))
    return sorted(out, key=lambda p: p[1])


def tray(color: str, floor: str) -> list[str]:
    """A plastic tray: its front wall, its rim, and its well with a floor of color ``floor``."""
    wall = "M38,290 L362,290 L346,326 Q344,334 334,334 L66,334 Q56,334 54,326 Z"
    rim, well = box(34, 50, 366, 312, 26), box(*WELL, 20)
    return [
        _path(wall, _shade(color, 0.25)),
        over(wall, "side"),
        _path(rim, _tint(color, 0.16)),
        over(rim, "side"),
        _highlight("M60,56 L340,56", 2.6, 0.6),
        _path(well, floor, 1.8),
    ]


def sunk(d: str | None = None) -> str:
    """The shade of the well's sides on the food that lies in it."""
    return over(d or box(*WELL, 20), "well")


def film() -> list[str]:
    """The clear film sealed over the tray: broad streaks of light, and its creases at the corners."""
    return [
        _lit("M84,68 L132,68 L66,180 L54,180 L54,118 Z", 0.2),
        _lit("M148,68 L164,68 L62,240 L56,236 Z", 0.16),
        _lit("M330,82 L342,96 L342,190 L300,232 L292,226 Z", 0.12),
        _highlight("M44,92 Q52,74 74,64 M356,92 Q348,74 326,64 M46,250 Q50,276 66,292", 2.2, 0.55),
    ]


def card(x: float, y: float, w: float, h: float, label: str | None, size: float, trim: str) -> list[str]:
    """The label: a band in the brand's color ``trim`` over the white panel, or nothing for a product
    that has no label."""
    if not label:
        return []
    band = box(x, y - 12, x + w, y + 12, 6)
    return [
        _dim(box(x + 3, y - 7, x + w + 3, y + h + 4, 6), 0.26),
        _path(band, trim, 1.6),
        *_panel(x, y, w, h, label, size, rx=2),
    ]


def packed(color: str, floor: str, food: list[str], label: str | None, trim: str) -> list[str]:
    """A tray of ``food`` under film, with its label at the lower right."""
    return [
        *stage(336, 150),
        *tray(color, floor),
        *food,
        sunk(),
        *film(),
        *card(138, 236, 206, 68, label, 40, trim),
    ]
