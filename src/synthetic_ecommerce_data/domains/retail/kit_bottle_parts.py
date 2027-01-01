"""The parts of a glass bottle and of the carton beside it, shared by the bottle looks (gen#1196).

A bottle is written as the right side of its outline, from the lip down to the foot, in half
widths: :func:`outline` draws both sides of it and :func:`glass` fills it with its liquid. A wall
and a thick foot of clear glass stand round the liquid, whose surface is in the neck. A pack stands
beside it with :func:`carton`. The light falls from the upper left, as in :mod:`kit_textured`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _path,
    _shade,
    _tint,
)

#: One step of a side: the points it bends toward and ends at, each ``(half width, y)``. One point
#: is a straight line, two or three are a curve.
Step = tuple[tuple[float, float], ...]

#: Clear flint glass over a pale paper.
FLINT = "#dfe9ea"

#: The light on a round body: a lit band left of center, the far edges dark.
ROUND_LIGHT = (
    '<linearGradient id="round-light" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".22"/>'
    '<stop offset=".12" stop-color="#ffffff" stop-opacity=".12"/>'
    '<stop offset=".26" stop-color="#ffffff" stop-opacity=".42"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
)
#: The light on a flat face.
FLAT_LIGHT = (
    '<linearGradient id="flat-light" x1="0" y1="0" x2="1" y2=".6">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".34"/>'
    '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
)


def lit(d: str, paint: str, light: str = "round-light", width: float = LW) -> list[str]:
    """``d`` in ``paint`` under one of the two lights above."""
    return [
        _path(d, paint, width),
        f'<path d="{d}" fill="url(#{light})"/>',
    ]


def rect(x: float, y: float, w: float, h: float) -> str:
    """A rectangle as a path."""
    return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"


def outline(cx: float, start: tuple[float, float], side: tuple[Step, ...]) -> str:
    """The closed outline whose right side runs from ``start`` down ``side``, mirrored on ``cx``."""

    def at(p: tuple[float, float], sign: int) -> str:
        return f"{cx + sign * p[0]:g},{p[1]:g}"

    def step(points: Step, sign: int) -> str:
        return "LQC"[len(points) - 1] + " ".join(at(p, sign) for p in points)

    down = " ".join(step(s, 1) for s in side)
    # the left side is the right one read backwards: each step ends where the one before began
    ends = [start, *(s[-1] for s in side)]
    up = " ".join(step((*s[-2::-1], ends[i]), -1) for i, s in reversed(list(enumerate(side))))
    return f"M{at(start, 1)} {down} L{at(ends[-1], -1)} {up} Z"


def glass(
    cx: float,
    lip: tuple[float, float],
    side: tuple[Step, ...],
    liquid: str,
    surface: float,
    tint: str = FLINT,
    wall: float = 5,
    foot: float = 12,
    light: str = "round-light",
) -> list[str]:
    """A bottle of ``tint`` glass holding ``liquid`` up to ``surface``, a row in its neck.

    ``lip`` and ``side`` are its outline (:func:`outline`); ``surface`` is above the first point of
    ``side``, in the straight of the neck. The liquid stands ``wall`` inside it
    and ``foot`` above its base."""
    base = max(p[1] for s in side for p in s)
    inner = tuple(
        tuple((max(x - wall, 0), y - foot if y >= base - foot else y) for x, y in s) for s in side
    )
    body = outline(cx, lip, side)
    neck = max(lip[0] - wall, 4)
    held = outline(cx, (neck, surface), inner)
    return [
        _path(body, tint),
        _path(held, liquid, 1.0, stroke=_shade(liquid, 0.35)),
        # the surface of the liquid, seen from a little above
        f'<ellipse cx="{cx:g}" cy="{surface:g}" rx="{neck:g}" ry="2.4" fill="{_tint(liquid, 0.4)}"/>',
        f'<path d="{body}" fill="url(#{light})"/>',
    ]


def carton(
    x: float, y: float, w: float, h: float, card: str, foil: str, side: float = 20
) -> list[str]:
    """A card carton ``w`` wide with its closed top flap at ``y``, seen a little from its left, its
    front banded in ``foil``."""
    front, foot = x + side, y + h
    top = y + 10
    return [
        _path(
            f"M{x:g},{y:g} L{x + w - side:g},{y:g} L{x + w:g},{top:g} L{front:g},{top:g} Z",
            _tint(card, 0.25), LW_DETAIL,
        ),
        _path(
            f"M{x:g},{y:g} L{front:g},{top:g} L{front:g},{foot:g} L{x:g},{foot - 10:g} Z",
            _shade(card, 0.28),
        ),
        *lit(rect(front, top, w - side, foot - top), card, "flat-light"),
        *(
            _path(rect(front, row, w - side, 5), foil, 0.8)
            for row in (top + 12, foot - 20)
        ),
        _highlight(f"M{front + 5:g},{top + 24:g} L{front + 5:g},{foot - 28:g}", 3, 0.45),
    ]  # fmt: skip


def cork(cx: float, foot: float, half: float, height: float, wood: str = "#c79a63") -> list[str]:
    """A cork stopper standing in the lip at ``foot``, with the flecks of its bark."""
    top = foot - height
    flecks = " ".join(
        f"M{cx + dx * half:.1f},{top + dy * height:.1f} l3,1"
        for dx, dy in ((-0.6, 0.3), (0.1, 0.22), (0.5, 0.5), (-0.25, 0.62), (0.25, 0.8))
    )
    return [
        *lit(rect(cx - half, top, 2 * half, height), wood),
        _path(flecks, "none", 1.4, stroke=_shade(wood, 0.45)),
    ]


def screw_cap(cx: float, foot: float, half: float, height: float, color: str) -> list[str]:
    """A screw cap over the neck, down to ``foot``: its knurled side and its tamper ring."""
    top = foot - height
    ribs = " ".join(
        f"M{cx - half + k * 2 * half / 9:.1f},{top + 7:.1f} L{cx - half + k * 2 * half / 9:.1f},{foot - 8:.1f}"
        for k in range(1, 9)
    )
    d = (
        f"M{cx - half + 3:g},{top:g} L{cx + half - 3:g},{top:g} Q{cx + half:g},{top:g} "
        f"{cx + half:g},{top + 3:g} L{cx + half:g},{foot:g} L{cx - half:g},{foot:g} "
        f"L{cx - half:g},{top + 3:g} Q{cx - half:g},{top:g} {cx - half + 3:g},{top:g} Z"
    )
    return [
        *lit(d, color),
        _path(ribs, "none", 1.0, ' stroke-opacity=".45"', _shade(color, 0.6)),
        _path(f"M{cx - half:g},{foot - 5:g} L{cx + half:g},{foot - 5:g}", "none", 1.2, stroke=INK),
    ]
