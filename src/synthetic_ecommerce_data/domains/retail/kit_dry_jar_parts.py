"""The glass, the contents and the label of the jars of ``kit_jar_goods`` and ``kit_jar_scents``.

A jar is written by its two half widths, the neck's and the body's, and the rows its neck, its
shoulder and its foot stand on (:func:`shell`). What it holds is laid inside its wall
(:func:`filled`) and grained with a tile of its own (:func:`grain`), so coffee granules, a rub, salt
crystals and peppercorns each read as what they are. The light falls from the upper left, as in
:mod:`kit_textured` (gen#1196).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import random
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _mix,
    _panel,
    _path,
    _shade,
    _tint,
)

#: Clear flint glass over a pale paper.
CLEAR = "#dce8ea"

#: The light on a round body, on a flat face and through empty glass.
LIGHTS = (
    '<linearGradient id="jar-round" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".26"/>'
    '<stop offset=".1" stop-color="#ffffff" stop-opacity=".1"/>'
    '<stop offset=".22" stop-color="#ffffff" stop-opacity=".34"/>'
    '<stop offset=".38" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".64" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
    '<linearGradient id="jar-flat" x1="0" y1="0" x2="1" y2=".7">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
)

#: One mark of a grain: its path at ``(x, y)``, by a random source.
Mark = Callable[[random.Random, float, float], str]


def lit(d: str, paint: str, light: str = "jar-round", width: float = LW) -> list[str]:
    """``d`` in ``paint`` under one of :data:`LIGHTS`."""
    return [_path(d, paint, width), f'<path d="{d}" fill="url(#{light})"/>']


def box(x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """A rectangle with corners of radius ``r``, as a path."""
    if not r:
        return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"
    return (
        f"M{x + r:g},{y:g} L{x + w - r:g},{y:g} Q{x + w:g},{y:g} {x + w:g},{y + r:g} "
        f"L{x + w:g},{y + h - r:g} Q{x + w:g},{y + h:g} {x + w - r:g},{y + h:g} "
        f"L{x + r:g},{y + h:g} Q{x:g},{y + h:g} {x:g},{y + h - r:g} L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def disc(cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW_DETAIL) -> str:
    """An ellipse: a surface or a rim seen from a little above."""
    return f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}" stroke="{INK}" stroke-width="{width:g}"/>'


def shell(
    cx: float, neck: float, half: float, mouth: float, shoulder: float, side: float,
    foot: float, r: float = 26,
) -> str:  # fmt: skip
    """A round jar's outline: ``neck`` wide from ``mouth`` to ``shoulder``, ``half`` wide from
    ``side`` down to ``foot``, whose corners are rounded by ``r``."""
    return (
        f"M{cx - neck:g},{mouth:g} L{cx + neck:g},{mouth:g} L{cx + neck:g},{shoulder:g} "
        f"Q{cx + half:g},{shoulder:g} {cx + half:g},{side:g} L{cx + half:g},{foot - r:g} "
        f"Q{cx + half:g},{foot:g} {cx + half - r:g},{foot:g} L{cx - half + r:g},{foot:g} "
        f"Q{cx - half:g},{foot:g} {cx - half:g},{foot - r:g} L{cx - half:g},{side:g} "
        f"Q{cx - half:g},{shoulder:g} {cx - neck:g},{shoulder:g} Z"
    )


@functools.cache
def grain(name: str, tile: int, across: int, marks: tuple[tuple[str, Mark], ...], reach: float) -> str:
    """A tile of ``across`` by ``across`` marks, spread evenly with a jitter, each of the next color
    and kind of ``marks``. A mark, ``reach`` wide, that crosses an edge comes in again opposite."""
    rng, step = random.Random(name), tile / across
    drawn: dict[str, list[str]] = {color: [] for color, _ in marks}
    for n in range(across * across):
        color, mark = marks[rng.randrange(len(marks))]
        x = (n % across + rng.random()) * step
        y = (n // across + rng.random()) * step
        state = rng.getstate()
        for dx in (-tile, 0, tile):
            for dy in (-tile, 0, tile):
                if -reach < x + dx < tile + reach and -reach < y + dy < tile + reach:
                    rng.setstate(state)
                    drawn[color].append(mark(rng, x + dx, y + dy))
    paths = "".join(f'<path d="{" ".join(d)}" fill="{c}"/>' for c, d in drawn.items() if d)
    return f'<pattern id="{name}" width="{tile}" height="{tile}" patternUnits="userSpaceOnUse">{paths}</pattern>'


def chunk(size: float) -> Mark:
    """A broken lump with four or five corners."""

    def mark(rng: random.Random, x: float, y: float) -> str:
        r = size * (0.65 + 0.5 * rng.random())
        pts = [
            (x + r * dx * (0.7 + 0.5 * rng.random()), y + r * dy * (0.7 + 0.5 * rng.random()))
            for dx, dy in ((-1, -0.3), (0.1, -1), (1, -0.2), (0.6, 0.9), (-0.6, 0.8))
        ]
        return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z"

    return mark


def dot(size: float) -> Mark:
    """A round grain."""

    def mark(rng: random.Random, x: float, y: float) -> str:
        r = size * (0.7 + 0.6 * rng.random())
        return f"M{x - r:.1f},{y:.1f} a{r:.1f},{r:.1f} 0 1 0 {2 * r:.1f},0 a{r:.1f},{r:.1f} 0 1 0 {-2 * r:.1f},0 Z"

    return mark


def grained(d: str, paint: str, texture: str, width: float = 1.2) -> list[str]:
    """``d`` in ``paint`` under the tile ``texture`` (:func:`grain`)."""
    name = texture.split('"', 2)[1]
    return [
        texture,
        _path(d, paint, width, stroke=_shade(paint, 0.4)),
        f'<path d="{d}" fill="url(#{name})"/>',
    ]


def filled(
    cx: float, half: float, level: float, foot: float, r: float, paint: str, texture: str | None = None,
    top: str | None = None,
) -> list[str]:  # fmt: skip
    """What a jar holds, ``half`` wide inside its wall, from its surface at ``level`` to ``foot``;
    the surface is ``top``, else a paler ``paint``."""
    ry = round(half * 0.1, 1)
    d = (
        f"M{cx - half:g},{level:g} L{cx + half:g},{level:g} L{cx + half:g},{foot - r:g} "
        f"Q{cx + half:g},{foot:g} {cx + half - r:g},{foot:g} L{cx - half + r:g},{foot:g} "
        f"Q{cx - half:g},{foot:g} {cx - half:g},{foot - r:g} Z"
    )
    surface = (
        f"M{cx - half:g},{level:g} A{half:g},{ry:g} 0 1 1 {cx + half:g},{level:g} "
        f"A{half:g},{ry:g} 0 1 1 {cx - half:g},{level:g} Z"
    )
    own = top or _tint(paint, 0.25)
    if texture is None:
        return [_path(d, paint, 1.2, stroke=_shade(paint, 0.4)), _path(surface, own, 1.2, stroke=_shade(paint, 0.4))]
    name = texture.split('"', 2)[1]
    return [
        *grained(d, paint, texture),
        _path(surface, own, 1.2, stroke=_shade(paint, 0.4)),
        f'<path d="{surface}" fill="url(#{name})"/>',
    ]


def glazed(outline: str) -> list[str]:
    """The light on a glass wall and its outline, over what the jar holds."""
    return [f'<path d="{outline}" fill="url(#jar-round)" stroke="{INK}" stroke-width="{LW}"/>']


def wrapped(
    cx: float, half: float, y: float, h: float, label: str | None, size: float = 34, inset: float = 0,
    head: float = 0, tone: str = "#ffffff",
) -> list[str]:  # fmt: skip
    """A paper label round a body ``half`` wide, shaded toward its far edge. ``head`` is the height
    of a band of ``tone`` over it, for a printed picture; ``inset`` narrows the label."""
    x, w = cx - half + inset, 2 * (half - inset)
    rx, ry = half, round(half * 0.1, 1)

    def paper(top: float, tall: float) -> str:
        return (
            f"M{x:g},{top:g} A{rx:g},{ry:g} 0 0 0 {x + w:g},{top:g} L{x + w:g},{top + tall:g} "
            f"A{rx:g},{ry:g} 0 0 1 {x:g},{top + tall:g} Z"
        )

    band = [_path(paper(y - head, head + 4), tone, LW_DETAIL)] if head else []
    return [
        *band,
        *_panel(x, y, w, h, label, size, rim=(rx, ry)),
        f'<path d="{paper(y - head, h + head)}" fill="url(#jar-round)" fill-opacity=".6"/>',
    ]


def screw_lid(
    cx: float, half: float, top: float, foot: float, color: str, ribs: int = 0, sheen: float = 0.5
) -> list[str]:
    """A round lid seen from a little above, ``top`` the row its flat top stands on: ribbed for the
    hand with ``ribs``, else a rolled metal edge."""
    ry = round(half * 0.1, 1)
    side = f"M{cx - half:g},{top:g} L{cx - half:g},{foot:g} A{half:g},{ry:g} 0 0 0 {cx + half:g},{foot:g} L{cx + half:g},{top:g} Z"
    # the ribs crowd toward the edges, as they do round a cylinder
    lines = " ".join(
        f"M{cx + dx:.1f},{top + 6 + bow:.1f} L{cx + dx:.1f},{foot - 4 + bow:.1f}"
        for dx, bow in (
            (half * u, ry * (1 - u * u) ** 0.5)
            for u in ((2 * k / (ribs + 1) - 1) * (1.45 - 0.45 * (2 * k / (ribs + 1) - 1) ** 2) for k in range(1, ribs + 1))
            if abs(u) < 0.98
        )
    )  # fmt: skip
    edge = f"M{cx - half:g},{foot - 9:g} A{half:g},{ry:g} 0 0 0 {cx + half:g},{foot - 9:g}"
    return [
        *lit(side, color),
        *([_path(lines, "none", 1.3, ' stroke-opacity=".5"', _shade(color, 0.6))] if ribs else [_path(edge, "none", 1.4, ' stroke-opacity=".6"', _shade(color, 0.6))]),
        disc(cx, top, half, ry, _tint(color, 0.22), LW),
        disc(cx, top, half - 9, ry - 2.5, _tint(color, 0.1), 1),
        _highlight(f"M{cx - half * 0.7:g},{top - ry * 0.35:.1f} Q{cx - half * 0.3:g},{top - ry * 0.72:.1f} {cx + half * 0.1:g},{top - ry * 0.72:.1f}", 3, sheen),
    ]  # fmt: skip


def shines(cx: float, half: float, top: float, foot: float) -> list[str]:
    """The window's reflection down the left of a glass wall, and a thin one on its right."""
    x, far = cx - half + 13, cx + half - 9
    return [
        _highlight(f"M{x:g},{top + 34:g} Q{x:g},{top + 8:g} {x + 16:g},{top + 2:g}", 6, 0.75),
        _highlight(f"M{x:g},{foot - 58:g} L{x:g},{foot - 28:g}", 6, 0.5),
        _highlight(f"M{far:g},{top + 26:g} L{far:g},{foot - 40:g}", 2.5, 0.4),
    ]


def paler(color: str, t: float) -> str:
    """``color`` seen through clear glass, or as frosted glass."""
    return _mix(color, CLEAR, t)
