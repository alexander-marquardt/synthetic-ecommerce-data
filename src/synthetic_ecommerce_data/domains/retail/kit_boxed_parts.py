"""The light, the cartons and the print shared by the boxed goods' drawings (gen#1195):
:mod:`kit_boxed_lunch`, :mod:`kit_boxed_drinks`, :mod:`kit_boxed_bakes`, :mod:`kit_boxed_chocolate`,
:mod:`kit_boxed_laundry`, :mod:`kit_boxed_sockets` and :mod:`kit_boxed_car`.

Every drawing starts with :func:`stage`: the gradients of the pouch drawings (light from the left,
shade at the right) and a round one for biscuits, beans and coins.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import hashlib
import math
import random

from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

Point = tuple[float, float]
CREAM = "#fbf6ea"
DARK = "#33291f"
GOLD = "#e2b04a"

_BALL = (
    '<radialGradient id="boxed-ball" cx=".36" cy=".28" r=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".36" stop-color="#ffffff" stop-opacity=".06"/>'
    '<stop offset=".7" stop-color="#000000" stop-opacity=".05"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".32"/></radialGradient>'
)


def stage(y: float = 356, rx: float = 160) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``y``."""
    return [_BALL, *pouch.stage(y, rx)]


def ball(d: str) -> str:
    """The light of a round thing laid over ``d``."""
    return f'<path d="{d}" fill="url(#boxed-ball)"/>'


def rounded(d: str, paint: str, width: float = 1.8) -> list[str]:
    """``d`` in ``paint``, lit as a round thing."""
    return [_path(d, paint, width), ball(d)]


def shaded(d: str, paint: str, width: float = 2.0) -> list[str]:
    """``d`` in ``paint``, lit as an upright cylinder."""
    return [_path(d, paint, width), pouch.over(d, "round")]


def poly(*points: Point) -> str:
    """A closed path through ``points``."""
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path of four curves, so a gradient can be laid on it."""
    kx, ky = 0.5523 * rx, 0.5523 * ry
    return (
        f"M{cx - rx:.1f},{cy:.1f} "
        f"C{cx - rx:.1f},{cy - ky:.1f} {cx - kx:.1f},{cy - ry:.1f} {cx:.1f},{cy - ry:.1f} "
        f"C{cx + kx:.1f},{cy - ry:.1f} {cx + rx:.1f},{cy - ky:.1f} {cx + rx:.1f},{cy:.1f} "
        f"C{cx + rx:.1f},{cy + ky:.1f} {cx + kx:.1f},{cy + ry:.1f} {cx:.1f},{cy + ry:.1f} "
        f"C{cx - kx:.1f},{cy + ry:.1f} {cx - rx:.1f},{cy + ky:.1f} {cx - rx:.1f},{cy:.1f} Z"
    )


def ring(cx: float, cy: float, r: float, waves: int, depth: float, squash: float = 1.0) -> str:
    """A round outline with ``waves`` scallops ``depth`` deep: a biscuit's or a blossom's edge."""
    points = []
    for i in range(waves * 6):
        a = math.tau * i / (waves * 6)
        at = r + depth * math.cos(waves * a)
        points.append((cx + at * math.sin(a), cy - at * squash * math.cos(a)))
    return poly(*points)


def at(
    x: float, y: float, parts: list[str], scale: float = 1.0, turn: float = 0, cls: str = ""
) -> str:
    """``parts``, drawn about their own origin, at (x, y): one ``cls`` item when it is named."""
    name = f' class="{cls}"' if cls else ""
    return f'<g{name} transform="translate({x:.1f} {y:.1f}) rotate({turn:g}) scale({scale:.3g})">{"".join(parts)}</g>'


class Stamp:
    """A part drawn many times: ``defs`` holds it once and :meth:`at` places a copy, so a box of
    coins is one coin's worth of file. Its id is its own content's, so two drawings on one page
    never swap parts."""

    def __init__(self, drawn: list[str]) -> None:
        body = "".join(drawn)
        self.name = f"boxed-{hashlib.sha256(body.encode()).hexdigest()[:10]}"
        self.defs = f'<defs><g id="{self.name}">{body}</g></defs>'

    def at(self, x: float, y: float, scale: float, turn: float, cls: str) -> str:
        """A copy at (x, y), one ``cls`` item."""
        return f'<use class="{cls}" href="#{self.name}" transform="translate({x:.1f} {y:.1f}) rotate({turn:.1f}) scale({scale:.3g})"/>'


def specks(
    seed: str, n: int, spot: tuple[float, float, float, float], long: float, width: float, ink: str
) -> str:
    """``n`` short strokes ``long`` at most, scattered in the oval ``spot`` (its center and radii):
    crumbs, zest, crystals or felt. ``seed`` keeps them where they are."""
    dice = random.Random(seed)
    cx, cy, rx, ry = spot
    d = []
    for _ in range(n):
        a, r = dice.uniform(0, math.tau), math.sqrt(dice.random())
        lean = dice.uniform(0, math.pi)
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        d.append(f"M{x:.1f},{y:.1f} l{long * math.cos(lean):.1f},{long * math.sin(lean) * 0.7:.1f}")
    return _line(" ".join(d), width, "", ink)


def is_dark(paint: str) -> bool:
    """Whether light print reads better than dark on ``paint``."""
    r, g, b = (int(paint[i : i + 2], 16) for i in (1, 3, 5))
    return 0.3 * r + 0.59 * g + 0.11 * b < 140


def print_on(paint: str) -> str:
    """The ink of the words printed on ``paint``."""
    return CREAM if is_dark(paint) else DARK


#: The longest text set on one line where two may be used.
ONE_LINE = 14


def lines_of(text: str, most: int) -> list[str]:
    """``text`` on one line, or broken between two words where ``most`` allows a second line and
    it is long: into the two lines nearest in length, every word of it kept."""
    row = text.split()
    if most == 1 or len(text) <= ONE_LINE or len(row) == 1:
        return [text]
    breaks = [[" ".join(row[:i]), " ".join(row[i:])] for i in range(1, len(row))]
    return min(breaks, key=lambda two: max(map(len, two)))


def words(
    text: str, cx: float, y: float, width: float, height: float, ink: str, most: int = 2
) -> list[str]:
    """``text`` set in at most ``most`` lines centered on ``cx``, filling the band ``height`` tall
    below ``y``; nothing for no text."""
    if not text:
        return []
    lines = lines_of(text, most)
    step = height / len(lines)
    size = min(step * 0.82, *(width / (0.62 * len(one)) for one in lines))
    pitch = min(step, size * 1.3)
    first = y + height / 2 - pitch * (len(lines) - 1) / 2
    return [_word(one, cx, first + pitch * i, width, size, ink) for i, one in enumerate(lines)]


def carton(
    x0: float, y0: float, x1: float, y1: float, paint: str, dx: float = 36, dy: float = 18
) -> list[str]:
    """A closed carton: its front, its right side and its top with the tuck flap's slit."""
    side = poly((x1, y0), (x1 + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1))
    top = poly((x0, y0), (x0 + dx, y0 - dy), (x1 + dx, y0 - dy), (x1, y0))
    front = poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    return [
        _path(side, _shade(paint, 0.24), 2.6),
        pouch.over(side, "fall"),
        _path(top, _tint(paint, 0.26), 2.6),
        _line(f"M{x0 + dx * 0.75:.1f},{y0 - dy * 0.75:.1f} L{x1 + dx * 0.75:.1f},{y0 - dy * 0.75:.1f}", 1.3, ' stroke-opacity=".5"'),
        *pouch.cloth(front, paint, 2.8),
        _highlight(f"M{x0 + 5:g},{y0 + 5:g} L{x1 - 5:g},{y0 + 5:g}", 2, 0.5),
        _highlight(f"M{x0 + 5:g},{y0 + 8:g} L{x0 + 5:g},{y1 - 8:g}", 2.4, 0.45),
        _highlight(f"M{x1:g},{y0 + 3:g} L{x1:g},{y1 - 3:g}", 1.2, 0.35),
    ]  # fmt: skip


def open_box(
    back: float, rim: float, paint: str, lining: str, foot: float = 356, lid: float = 34,
    x0: float = 34, x1: float = 366, inset: float = 24,
) -> tuple[list[str], list[str]]:  # fmt: skip
    """A box open at the top, seen from in front and above: what stands behind its contents (the
    raised lid and the well, from ``back`` down to ``rim``) and what stands before them (the front
    wall, down to ``foot``)."""
    bx0, bx1 = x0 + inset, x1 - inset
    flap = poly((bx0, back), (bx0 + 6, lid), (bx1 - 6, lid), (bx1, back))
    well = poly((bx0, back), (bx1, back), (x1, rim), (x0, rim))
    front = poly((x0, rim), (x1, rim), (x1 - 8, foot), (x0 + 8, foot))
    behind = [
        *pouch.cloth(flap, paint, 2.6),
        _highlight(f"M{bx0 + 11:g},{lid + 5:g} L{bx1 - 11:g},{lid + 5:g}", 2, 0.5),
        _path(well, lining, 2.6),
        _dim(poly((bx0, back), (bx1, back), (bx1 + 4, back + 16), (bx0 - 4, back + 16)), 0.3),
        _dim(poly((bx1, back), (x1, rim), (x1 - 16, rim), (bx1 - 12, back)), 0.18),
        _lit(poly((bx0, back), (x0, rim), (x0 + 12, rim), (bx0 + 10, back)), 0.22),
    ]
    before = [
        _dim(poly((x0 + 6, rim - 9), (x1 - 6, rim - 9), (x1, rim), (x0, rim)), 0.25),
        *pouch.cloth(front, paint, 2.8),
        _highlight(f"M{x0 + 5:g},{rim + 5:g} L{x1 - 5:g},{rim + 5:g}", 2.4, 0.6),
    ]
    return behind, before


def slab(
    outline: str, paint: str, deep: float, top: list[str] | None = None, width: float = 1.8
) -> list[str]:
    """A flat thick thing seen from above: its edge ``deep`` below its lit face, and what lies on
    the face."""
    edge = _shade(paint, 0.3)
    return [
        f'<g transform="translate(2 {deep + 4:g})">{_dim(outline, 0.22)}</g>',
        *[
            f'<g transform="translate(0 {deep * step:.1f})">{_path(outline, edge, width)}</g>'
            for step in (1, 0.5)
        ],
        *rounded(outline, paint, width),
        *(top or []),
    ]
