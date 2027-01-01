"""The light on a large appliance: enamel or brushed fronts, metal handles, dark glass (gen#1549).

A kit draws its appliance from these parts, so a fridge and a dishwasher take one light: it falls
from the upper left, runs down the left of each front in a soft band and leaves the right and the
foot in shade. The gradients are in the box of the part they lie on, so one set of definitions
(:data:`LIGHT`, once in each drawing) serves every part.

The finish follows the record's fill: a grey one of middling lightness is steel and is brushed
(:func:`is_steel`), any other is enamel and takes the sheen alone.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import (
    BLACK,
    STEEL,
    STEEL_DARK,
    _rect,
)


def _gradient(name: str, down: bool, *stops: tuple[float, str, float]) -> str:
    """A linear gradient across a part, or ``down`` it; a stop is (offset, w or k, opacity)."""
    ink = {"w": "#ffffff", "k": "#000000"}
    marks = "".join(
        f'<stop offset="{at:g}" stop-color="{ink[c]}" stop-opacity="{alpha:g}"/>'
        for at, c, alpha in stops
    )
    x2, y2 = (0, 1) if down else (1, 0)
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">{marks}</linearGradient>'


#: ``la-sheen`` runs across a front, ``la-fall`` down it; ``la-post`` lights an upright round bar
#: and ``la-rail`` a level one; ``la-glass`` is the reflection down a dark pane.
LIGHT = (
    "<defs>"
    + _gradient(
        "la-sheen", False,
        (0, "k", 0.16), (0.05, "w", 0.3), (0.16, "w", 0.5), (0.34, "w", 0.06), (0.55, "k", 0.02),
        (0.8, "k", 0.13), (0.95, "k", 0.24), (1, "k", 0.38),
    )
    + _gradient("la-fall", True, (0, "w", 0.22), (0.3, "w", 0), (0.62, "k", 0), (1, "k", 0.2))
    + _gradient("la-post", False, (0, "k", 0.2), (0.3, "w", 0.85), (0.55, "w", 0), (1, "k", 0.5))
    + _gradient("la-rail", True, (0, "k", 0.05), (0.28, "w", 0.85), (0.55, "w", 0), (1, "k", 0.5))
    + _gradient("la-glass", True, (0, "w", 0.42), (0.45, "w", 0.1), (0.5, "w", 0), (1, "k", 0.2))
    + "</defs>"
)  # fmt: skip


#: What marks the bar of a handle in the drawing.
HANDLE = ' class="handle"'


def is_steel(fill: Fill) -> bool:
    """Whether ``fill`` is a metal grey: near neutral, between black and white enamel."""
    rgb = [int(fill.base[i : i + 2], 16) for i in (1, 3, 5)]
    return max(rgb) - min(rgb) <= 24 and 110 <= sum(rgb) / 3 <= 225


def light(x: float, y: float, w: float, h: float, name: str, rx: float = 0) -> str:
    """The light ``name`` of :data:`LIGHT` over a part; the part draws its own outline."""
    return (
        f'<rect class="lit" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="{rx:.1f}" fill="url(#{name})"/>'
    )


def shade(x: float, y: float, w: float, h: float, opacity: float, rx: float = 0) -> str:
    """A soft dark part: a gap between doors, or what a handle throws on the front behind it."""
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
        f'fill="#000000" fill-opacity="{opacity:g}"/>'
    )


def _brushed(x: float, y: float, w: float, h: float) -> str:
    """The grain of brushed steel: fine level lines, light and dark by turns, in two strokes."""
    out = []
    for first, ink, alpha in ((2.0, "#ffffff", 0.3), (4.5, "#000000", 0.09)):
        rows = [y + first + 5 * i for i in range(int((h - first - 1) // 5) + 1)]
        d = " ".join(f"M{x + 2:.1f},{r:.1f} L{x + w - 2:.1f},{r:.1f}" for r in rows)
        out.append(_line(d, 0.8, f' stroke-opacity="{alpha:g}"', ink))
    return f'<g class="brushed">{"".join(out)}</g>'


def surface(
    x: float, y: float, w: float, h: float, paint: str, fill: Fill, rx: float = 5,
    width: float = LW, extra: str = "",
) -> list[str]:  # fmt: skip
    """A lit face in the record's fill, brushed when it is steel."""
    out = [_rect(x, y, w, h, paint, rx, width, extra)]
    if is_steel(fill):
        out.append(_brushed(x, y, w, h))
    return [*out, light(x, y, w, h, "la-sheen", rx), light(x, y, w, h, "la-fall", rx)]


def front(x: float, y: float, w: float, h: float, paint: str, fill: Fill) -> list[str]:
    """A door, a lid or a drawer front: a lit face with a rounded edge that catches the light."""
    edge = _highlight(f"M{x + 5:.1f},{y + 4:.1f} L{x + w - 6:.1f},{y + 4:.1f}", 2.2, 0.75)
    return [*surface(x, y, w, h, paint, fill, extra=' class="front"'), edge]


def upright_handle(x: float, y: float, h: float) -> list[str]:
    """An upright steel bar handle on its two mounts, and what it throws on the door."""
    out = [shade(x + 6, y + 6, 9, h, 0.22, 4)]
    out += [_rect(x - 1, y + at, 11, 8, STEEL_DARK, 2, 1) for at in (8, h - 16)]
    return [
        *out,
        _rect(x, y, 9, h, STEEL, 4.5, LW_DETAIL, HANDLE),
        light(x, y, 9, h, "la-post", 4.5),
    ]


def level_handle(x: float, y: float, w: float, thick: float = 10) -> list[str]:
    """A level steel bar handle on its two mounts, and what it throws on the front."""
    out = [shade(x + 3, y + 7, w, thick, 0.22, thick / 2)]
    out += [_rect(x + at, y - 1, 8, thick + 2, STEEL_DARK, 2, 1) for at in (10, w - 18)]
    out.append(_rect(x, y, w, thick, STEEL, thick / 2, LW_DETAIL, HANDLE))
    return [*out, light(x, y, w, thick, "la-rail", thick / 2)]


def glass(x: float, y: float, w: float, h: float, rx: float = 3) -> list[str]:
    """A dark glass display with the room's light across its upper half."""
    return [_rect(x, y, w, h, BLACK, rx, LW_DETAIL), light(x, y, w, h, "la-glass", rx)]


def plinth(x: float, y: float, w: float, h: float, fill: Fill) -> list[str]:
    """The recessed plinth an appliance stands on, in the shade of the body, with its vents."""
    slots = " ".join(
        f"M{x + 14:.1f},{y + at:.1f} L{x + w - 14:.1f},{y + at:.1f}" for at in (h * 0.45, h * 0.7)
    )
    return [
        _rect(x, y, w, h, _shade(fill.base, 0.55), 1, LW_DETAIL),
        _line(slots, 1.4, ' stroke-opacity=".5"', "#000000"),
        shade(x, y, w, h * 0.35, 0.3),
    ]


def recess(x: float, y: float, w: float, h: float, fill: Fill, rx: float = 4) -> list[str]:
    """A panel set into a front: dark along the edges the light comes over, light on the others."""
    sunk = f"M{x:.1f},{y + h:.1f} L{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f}"
    lit = f"M{x + w:.1f},{y + 1:.1f} L{x + w:.1f},{y + h:.1f} L{x + 1:.1f},{y + h:.1f}"
    return [
        _rect(x, y, w, h, _tint(fill.base, 0.06), rx, 0),
        light(x, y, w, h, "la-sheen", rx),
        _line(sunk, 2.4, ' stroke-opacity=".42"', "#000000"),
        _line(lit, 2.4, ' stroke-opacity=".7"', "#ffffff"),
    ]
