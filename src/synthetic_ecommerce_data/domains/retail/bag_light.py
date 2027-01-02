"""The light, the seams and the metal of a bag's drawing (gen#1372), shared by the bags of
:mod:`kit_bags` and :mod:`kit_bags_carry` and the card holder.

A bag is one closed outline, straight or curved. :func:`body` paints it in the record's own fill and
lays the light over it: lit from the left, shaded to the right and along the bottom. The bands are
cut out of the outline itself (:func:`cut`), so they follow a slouched or rounded bag to its edge
and leave a pattern in the fill showing through.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import re
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import INK, _highlight, _line, _path
from synthetic_ecommerce_data.domains.retail.kit_accessories import (
    HARDWARE,
    HARDWARE_DARK,
    _circle,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

Point = tuple[float, float]
#: The straight pieces one curve of an outline is cut into.
STEPS = 10
STITCH = ' stroke-dasharray="6 4" stroke-opacity=".6"'
ZIP = ' stroke-dasharray="5 3"'
_COMMAND = re.compile(r"([MLQCZ])([^MLQCZ]*)")


def points(d: str) -> list[Point]:
    """The closed outline ``d`` (absolute ``M L Q C Z``) as a polygon."""
    out: list[Point] = []
    for command, tail in _COMMAND.findall(d):
        nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", tail)]
        pairs = list(zip(nums[0::2], nums[1::2], strict=True))
        order = {"Q": 2, "C": 3}.get(command, 1)
        for i in range(0, len(pairs), order):
            if order == 1:
                out.append(pairs[i])
            else:
                hull = [out[-1], *pairs[i : i + order]]
                out += [_on_curve(hull, step / STEPS) for step in range(1, STEPS + 1)]
    return out


def _on_curve(hull: list[Point], t: float) -> Point:
    """The point at ``t`` of the curve whose control points are ``hull`` (de Casteljau)."""
    while len(hull) > 1:
        hull = [
            (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            for a, b in zip(hull, hull[1:], strict=False)
        ]
    return hull[0]


def cut(poly: list[Point], axis: int, low: float, high: float) -> str:
    """The path of the part of ``poly`` between ``low`` and ``high`` across ``axis`` (0 x, 1 y),
    given as shares of its extent."""
    start = min(p[axis] for p in poly)
    span = max(p[axis] for p in poly) - start
    for edge, side in ((start + low * span, 1), (start + high * span, -1)):
        kept: list[Point] = []
        for a, b in pairwise([*poly, *poly[:1]]):
            da, db = side * (a[axis] - edge), side * (b[axis] - edge)
            if da >= 0:
                kept.append(a)
            if da * db < 0:
                t = da / (da - db)
                kept.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = kept
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"


def body(d: str, paint: str) -> list[str]:
    """The outline ``d`` in ``paint``, lit from the left and shaded to the right and the bottom."""
    return [_path(d, paint), *shading(d), _line(d, 3.4)]


def shading(d: str) -> list[str]:
    """The light :func:`body` lays over the outline ``d``, without its fill or its ink line, for a
    part whose edge is drawn apart from it (a jewel's, gen#1198)."""
    poly = points(d)
    return [
        _lit(cut(poly, 0, 0.0, 0.26), 0.16),
        _lit(cut(poly, 0, 0.05, 0.14), 0.2),
        _dim(cut(poly, 0, 0.7, 1.0), 0.12),
        _dim(cut(poly, 0, 0.88, 1.0), 0.14),
        _dim(cut(poly, 1, 0.84, 1.0), 0.12),
    ]


def panel(d: str, paint: str, drop: float = 7) -> list[str]:
    """A flap or a pocket ``d`` laid on a bag: it throws a shadow ``drop`` units down, and is a
    touch lighter than the bag, with its own light and shade."""
    poly = points(d)
    fallen = "M" + " L".join(f"{x:.1f},{y + drop:.1f}" for x, y in poly) + " Z"
    return [
        _dim(fallen, 0.24),
        _path(d, paint, 2.6),
        _lit(d, 0.12),
        _lit(cut(poly, 0, 0.04, 0.24), 0.16),
        _dim(cut(poly, 0, 0.76, 1.0), 0.14),
        _line(d, 2.6),
    ]


def zipper(x0: float, x1: float, y: float) -> list[str]:
    """A zip along ``y``: its tape, its teeth, and its pull hanging near the right end."""
    return [
        _line(f"M{x0:g},{y:g} L{x1:g},{y:g}", 9, stroke=INK),
        _line(f"M{x0:g},{y:g} L{x1:g},{y:g}", 4, ZIP, HARDWARE),
        *pull(x1 - 16, y),
    ]


def pull(x: float, y: float) -> list[str]:
    """A zip's slider and the tab that hangs from it."""
    return [_rect(x - 8, y - 6, 16, 12, HARDWARE, 3, 1.6), _rect(x - 4, y + 5, 8, 22, HARDWARE, 3, 1.6),
            _highlight(f"M{x - 1:g},{y + 9:g} L{x - 1:g},{y + 22:g}", 1.6, 0.8)]  # fmt: skip


def lock(x: float, y: float, w: float = 44, h: float = 28) -> list[str]:
    """A metal turn-lock: a plate with a glint, and the bar that turns on it."""
    return [_rect(x - w / 2, y - h / 2, w, h, HARDWARE, 6, 2),
            _highlight(f"M{x - w / 2 + 6:g},{y - h / 2 + 5:g} L{x + w / 2 - 8:g},{y - h / 2 + 5:g}", 2.4, 0.8),
            _rect(x - 5, y - h / 4, 10, h / 2 + 2, HARDWARE_DARK, 3, 1.4)]  # fmt: skip


def buckle(x: float, y: float, w: float, h: float, strap: str) -> list[str]:
    """A square buckle around a strap of color ``strap``, with its prong."""
    return [_rect(x - w / 2, y - h / 2, w, h, HARDWARE, 4, 1.8),
            _rect(x - w / 2 + 6, y - h / 2 + 6, w - 12, h - 12, strap, 2, 1.4),
            _line(f"M{x:g},{y - h / 2 + 3:g} L{x:g},{y + h / 2 - 3:g}", 3, stroke=HARDWARE_DARK)]  # fmt: skip


def anchor(x: float, y: float, dark: str) -> list[str]:
    """Where a strap meets the bag at (x, y): a stitched tab, and the ring it holds."""
    return [_rect(x - 13, y - 8, 26, 34, dark, 4, 2), _circle(x, y + 16, 3.4, HARDWARE, 1.2),
            _rect(x - 16, y - 12, 32, 11, HARDWARE, 5, 1.8)]  # fmt: skip


def stitch(d: str, ink: str) -> str:
    return _line(d, 1.8, STITCH, ink)


def ground(y: float, rx: float) -> str:
    """The shadow the bag stands on (``class="ground"``: not a part of the figure)."""
    return ground_shadow.ellipse(200, y, rx, 9, opacity=0.16)
