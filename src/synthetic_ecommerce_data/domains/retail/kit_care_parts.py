"""The parts of a body-care or fragrance bottle, shared by its looks (gen#1196).

A bottle's outline is written as its right side, from its mouth down to its foot, in half widths:
:func:`silhouette` draws both sides of it. The closures (a pump, a dropper), the wrapped label and
the carton beside a bottle are here too. The light falls from the upper left, as in
:mod:`kit_textured`: ``care-round`` on a round body, ``care-flat`` on a flat face.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import re

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _panel,
    _panel_word,
    _path,
    _shade,
    _tint,
)

#: One stretch of a side: the points it bends toward and the one it ends at, ``(half width, y)``.
Bend = tuple[tuple[float, float], ...]


def _stops(*stops: tuple[float, str, float]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>'
        for at, color, alpha in stops
    )


#: Both lights. They have no ``<defs>`` of their own: a pack puts the drawing inside one.
LIGHTS = (
    '<linearGradient id="care-round" x1="0" y1="0" x2="1" y2="0">'
    + _stops(
        (0, "#000000", 0.2), (0.1, "#ffffff", 0.1), (0.24, "#ffffff", 0.45), (0.4, "#ffffff", 0),
        (0.64, "#000000", 0), (0.94, "#000000", 0.32), (1, "#000000", 0.22),
    )
    + '</linearGradient><linearGradient id="care-flat" x1="0" y1="0" x2="1" y2=".7">'
    + _stops((0, "#ffffff", 0.36), (0.45, "#ffffff", 0), (0.6, "#000000", 0), (1, "#000000", 0.24))
    + "</linearGradient>"
)  # fmt: skip


def silhouette(cx: float, mouth: tuple[float, float], side: tuple[Bend, ...]) -> str:
    """The closed outline whose right side runs from ``mouth`` down ``side``, mirrored on ``cx``."""

    def bend(points: Bend, sign: int) -> str:
        return "LQC"[len(points) - 1] + " ".join(f"{cx + sign * x:g},{y:g}" for x, y in points)

    corners = [mouth, *(b[-1] for b in side)]
    right = [bend(b, 1) for b in side]
    # the left side climbs back: each stretch ends at the corner it started from on the right
    left = [bend((*side[i][-2::-1], corners[i]), -1) for i in reversed(range(len(side)))]
    foot = bend((corners[-1],), -1)
    return " ".join([f"M{cx + mouth[0]:g},{mouth[1]:g}", *right, foot, *left, "Z"])


def box_path(x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """A rectangle with corners of radius ``r``, as a path."""
    if not r:
        return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"
    x1, y1 = x + w, y + h
    return (
        f"M{x + r:g},{y:g} L{x1 - r:g},{y:g} Q{x1:g},{y:g} {x1:g},{y + r:g} L{x1:g},{y1 - r:g} "
        f"Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x + r:g},{y1:g} Q{x:g},{y1:g} {x:g},{y1 - r:g} "
        f"L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def shone(d: str, paint: str, light: str = "care-round", width: float = LW) -> list[str]:
    """``d`` in ``paint``, under one of the two lights."""
    return [_path(d, paint, width), f'<path d="{d}" fill="url(#{light})"/>']


def shone_over(parts: list[str], light: str = "care-round") -> list[str]:
    """``parts`` drawn by another kit, each filled part under the light."""
    out = []
    for part in parts:
        out.append(part)
        if part.startswith(("<path", "<rect", "<circle")) and 'fill="none"' not in part:
            out.append(re.sub(r' stroke="[^"]*"', "", re.sub(r'fill="[^"]*"', f'fill="url(#{light})"', part)))
    return out


def liquid(d: str, paint: str, base: str) -> str:
    """What a clear bottle holds, inside its wall."""
    return _path(d, paint, 1.0, stroke=_shade(base, 0.35))


def dip_tube(x: float, top: float, foot: float, width: float = 7) -> list[str]:
    """The tube of a pump or an atomizer, seen through what it stands in."""
    d = f"M{x:g},{top:g} L{x:g},{foot:g}"
    return [_line(d, width, ' stroke-opacity=".38"', "#ffffff"), _line(d, 1, ' stroke-opacity=".3"')]


def beads(points: tuple[tuple[float, float, float], ...], alpha: float = 0.5) -> list[str]:
    """Air bubbles held in a gel, each ``(x, y, radius)``."""
    return [
        f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="#ffffff" fill-opacity="{alpha * 0.45:.2f}" stroke="#ffffff" stroke-opacity="{alpha:g}" stroke-width="1"/>'
        for x, y, r in points
    ]


def ribbed_collar(cx: float, y: float, half: float, h: float, color: str) -> list[str]:
    """A screw collar with a ribbed grip."""
    step = 2 * half / 12
    ribs = " ".join(f"M{cx - half + k * step:.1f},{y + 5:g} L{cx - half + k * step:.1f},{y + h - 5:g}" for k in range(1, 12))
    return [
        *shone(box_path(cx - half, y, 2 * half, h, 4), color),
        _line(ribs, 1.1, ' stroke-opacity=".4"', _shade(color, 0.55)),
    ]


def pump_head(cx: float, foot: float, color: str, half: float = 40, reach: float = 96, k: float = 1.0) -> list[str]:
    """A lotion pump on its collar, which stands on ``foot``: its stem, and its head with a spout
    that reaches ``reach`` to the left. ``k`` scales its height, which is 92."""
    top, collar = foot - 92 * k, 36 * k
    neck = foot - collar
    head = (
        f"M{cx - reach:g},{top + 22 * k:g} Q{cx - reach:g},{top + 13 * k:g} {cx - reach + 12 * k:g},{top + 11 * k:g} "
        f"L{cx - 30 * k:g},{top + 3 * k:g} Q{cx:g},{top - 3 * k:g} {cx + 30 * k:g},{top + 4 * k:g} "
        f"Q{cx + 40 * k:g},{top + 8 * k:g} {cx + 38 * k:g},{top + 36 * k:g} L{cx - 32 * k:g},{top + 36 * k:g} "
        f"Q{cx - 38 * k:g},{top + 27 * k:g} {cx - 50 * k:g},{top + 26 * k:g} L{cx - reach + 11 * k:g},{top + 28 * k:g} "
        f"L{cx - reach + 10 * k:g},{top + 38 * k:g} L{cx - reach:g},{top + 38 * k:g} Z"
    )
    return [
        *shone(box_path(cx - 11 * k, top + 34 * k, 22 * k, neck - top - 32 * k), _tint(color, 0.15), width=LW_DETAIL),
        *shone(head, color, "care-flat"),
        _highlight(f"M{cx - reach + 14 * k:g},{top + 16 * k:g} L{cx - 26 * k:g},{top + 8 * k:g} Q{cx:g},{top + 3 * k:g} {cx + 22 * k:g},{top + 8 * k:g}", 3 * k, 0.6),
        *ribbed_collar(cx, neck, half, collar, color),
    ]


def dropper_top(cx: float, foot: float, half: float, rubber: str, metal: str) -> list[str]:
    """A dropper's rubber bulb over its metal collar, which stands on ``foot``."""
    y = foot - 34
    bulb = f"M{cx - 13:g},{y:g} L{cx - 13:g},{y - 16:g} Q{cx - 24:g},{y - 58:g} {cx:g},{y - 62:g} Q{cx + 24:g},{y - 58:g} {cx + 13:g},{y - 16:g} L{cx + 13:g},{y:g} Z"
    return [
        *shone(bulb, rubber),
        _highlight(f"M{cx - 9:g},{y - 24:g} Q{cx - 12:g},{y - 46:g} {cx - 4:g},{y - 53:g}", 3, 0.6),
        *ribbed_collar(cx, y, half, 34, metal),
    ]


def wrapped_label(
    cx: float, half: float, y: float, h: float, label: str | None, size: float = 34, inset: float = 0, tilt: float = 0.1
) -> list[str]:
    """A paper label round a body ``half`` wide, ``inset`` in from each side, lit as the body is."""
    x, w = cx - half + inset, 2 * (half - inset)
    ry = round(half * tilt, 1)
    sag = ry * (1 - (1 - (w / 2 / half) ** 2) ** 0.5)
    paper = f"M{x:g},{y:g} A{half:g},{ry:g} 0 0 0 {x + w:g},{y:g} L{x + w:g},{y + h:g} A{half:g},{ry:g} 0 0 1 {x:g},{y + h:g} Z"
    return [
        *_panel(x, y, w, h, None, rim=(half, ry)),
        # the light is on the paper, under the print, so no letter is washed out
        f'<path d="{paper}" fill="url(#care-round)" fill-opacity=".55"/>',
        *_panel_word(x, y + sag, w, h - sag, label, size),
    ]


def carton(x: float, y: float, w: float, h: float, card: str, foil: str, depth: float = 22) -> list[str]:
    """The carton a bottle is boxed in, seen from a little above and to its right: its lid, its side
    in shade, and its front, framed in ``foil``. ``x``, ``y`` is its back top left corner."""
    front, top, foot = w - depth, y + 12, y + h
    x1 = x + front
    return [
        _path(f"M{x:g},{top:g} L{x + depth:g},{y:g} L{x + w:g},{y:g} L{x1:g},{top:g} Z", _tint(card, 0.35), LW_DETAIL),
        _path(f"M{x1:g},{top:g} L{x + w:g},{y:g} L{x + w:g},{foot - 12:g} L{x1:g},{foot:g} Z", _shade(card, 0.26)),
        *shone(box_path(x, top, front, foot - top), card, "care-flat"),
        _line(box_path(x + 9, top + 9, front - 18, foot - top - 18), 2, stroke=foil),
        _highlight(f"M{x + 4.5:g},{top + 12:g} L{x + 4.5:g},{foot - 14:g}", 3, 0.5),
    ]


def drop(cx: float, y: float, r: float) -> str:
    """The outline of a drop ``2 r`` wide, its tip at ``y``."""
    return (
        f"M{cx:g},{y:g} C{cx + 0.35 * r:g},{y + 0.9 * r:g} {cx + r:g},{y + 1.3 * r:g} {cx + r:g},{y + 2 * r:g} "
        f"A{r:g},{r:g} 0 0 1 {cx - r:g},{y + 2 * r:g} C{cx - r:g},{y + 1.3 * r:g} {cx - 0.35 * r:g},{y + 0.9 * r:g} {cx:g},{y:g} Z"
    )


def leaf(x: float, y: float, turn: float, long: float, wide: float, color: str) -> str:
    """One leaf growing from (x, y)."""
    return (
        f'<path transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f})" d="M0,0 Q{long / 2:g},{-wide:g} {long:g},0 Q{long / 2:g},{wide:g} 0,0 Z M0,0 L{long * 0.8:g},0" '
        f'fill="{color}" stroke="{_shade(color, 0.45)}" stroke-width="1" stroke-linejoin="round"/>'
    )


__all__ = [
    "INK", "LIGHTS", "beads", "box_path", "carton", "dip_tube", "drop", "dropper_top", "leaf", "liquid",
    "pump_head", "ribbed_collar", "shone", "shone_over", "silhouette", "wrapped_label",
]  # fmt: skip
