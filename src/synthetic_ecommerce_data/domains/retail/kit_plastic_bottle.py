"""The parts of a molded plastic bottle, shared by the household and car-care looks (gen#1196).

A symmetric bottle is written as the right side of its outline in half widths (:func:`outline`);
:func:`molded` lights it from the upper left. The closures are the ones these products are sold
under: a trigger head, a screw cap and a flip cap. :func:`sticker` is the stuck-on label, and the
small printed signs (a gleam, a drop, a car) are what the labels show.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)

#: One step of a side: the points it bends toward and ends at, each ``(half width, y)``. One point
#: is a straight line, two or three are a curve.
Step = tuple[tuple[float, float], ...]

STEEL = "#c9d0d6"
WATER = "#6db7e0"
RUBBER = "#26292e"
LEAF = "#5f8f4a"

#: The lights: ``side`` on a round body, ``head`` on what is lit from above, ``sheet`` on a label.
LIGHTS = (
    '<linearGradient id="side-light" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".24"/>'
    '<stop offset=".12" stop-color="#ffffff" stop-opacity=".32"/>'
    '<stop offset=".32" stop-color="#ffffff" stop-opacity=".08"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
    '<linearGradient id="head-light" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".42"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></linearGradient>'
    '<linearGradient id="sheet-light" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".1"/>'
    '<stop offset=".2" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".7" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".18"/></linearGradient>'
)


def luma(color: str) -> float:
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.3 * r + 0.59 * g + 0.11 * b


def printed(fill: Fill) -> str:
    """The ink a label is printed in: the bottle's color, darkened where it is too pale."""
    return fill.base if luma(fill.base) < 190 else _shade(fill.base, 0.42)


def lit(d: str, paint: str, light: str = "side-light", width: float = LW_DETAIL) -> list[str]:
    """``d`` in ``paint`` under one of :data:`LIGHTS`."""
    return [_path(d, paint, width), f'<path d="{d}" fill="url(#{light})"/>']


def box(x: float, y: float, w: float, h: float) -> str:
    return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"


def outline(cx: float, start: tuple[float, float], side: tuple[Step, ...]) -> str:
    """The closed outline whose right side runs from ``start`` down ``side``, mirrored on ``cx``."""

    def step(points: Step, sign: int) -> str:
        return "LQC"[len(points) - 1] + " ".join(f"{cx + sign * x:g},{y:g}" for x, y in points)

    ends = [start, *(s[-1] for s in side)]
    down = " ".join(step(s, 1) for s in side)
    # the left side is the right one read backwards: each step ends where the one before began
    up = " ".join(step((*s[-2::-1], ends[i]), -1) for i, s in reversed(list(enumerate(side))))
    return f"M{cx + start[0]:g},{start[1]:g} {down} {step((ends[-1],), -1)} {up} Z"


def molded(d: str, paint: str) -> list[str]:
    """The bottle itself, in the record's fill."""
    return [_path(d, paint, LW, ' class="bottle"'), f'<path d="{d}" fill="url(#side-light)"/>']


def sticker(d: str, fill: Fill, ground: str = "#ffffff") -> list[str]:
    """A label stuck on the bottle: white, or tinted on a bottle as pale as a label."""
    plain = _tint(fill.accent, 0.85) if ground == "#ffffff" and luma(fill.base) > 240 else ground
    return lit(d, plain, "sheet-light")


# --------------------------------------------------------------------------
# Closures
# --------------------------------------------------------------------------

_SHROUD = "M114,72 Q112,34 152,31 L260,30 Q285,30 298,40 L320,43 L320,79 L296,82 Q262,86 248,95 L246,113 L154,113 Q152,101 137,95 Q116,90 114,72 Z"
_LEVER = "M262,84 L291,82 Q300,104 292,128 Q286,148 272,161 Q264,167 258,160 Q255,155 260,147 Q271,126 262,106 Q256,98 250,94 Z"


def trigger(color: str, foam: bool = False) -> list[str]:
    """A trigger head seen from the side, on the neck of a bottle that begins at row 132: the
    shroud, the lever, the nozzle (with the mesh of a ``foam`` nozzle) and the ribbed collar."""
    tip = _shade(color, 0.28) if luma(color) > 70 else _tint(color, 0.3)
    ribs = " ".join(f"M{x},113 L{x + (x - 200) * 0.04:.1f},134" for x in range(160, 246, 9))
    mesh = [
        *lit(box(338, 32, 20, 58), STEEL, "head-light", 2),
        _line("M345,34 L345,88 M352,34 L352,88 M339,46 L357,46 M339,61 L357,61 M339,76 L357,76", 1, ' stroke-opacity=".55"'),
    ]  # fmt: skip
    return [
        *lit(_LEVER, tip, "head-light", 2),
        _highlight("M284,92 Q289,112 280,134", 3, 0.45),
        *lit(_SHROUD, color, "head-light", LW),
        *lit("M318,40 L340,37 L340,85 L318,82 Z", tip, "head-light", 2),
        _line("M325,41 L325,81 M332,40 L332,83", 1.2, ' stroke-opacity=".5"'),
        *(mesh if foam else []),
        _line("M136,80 Q192,70 290,70", 1.4, ' stroke-opacity=".5"'),
        _highlight("M126,58 Q130,41 156,39 L260,38", 5, 0.55),
        *lit("M152,110 L248,110 L252,136 L148,136 Z", _shade(color, 0.12), "side-light", 2),
        _line(ribs, 1.4, ' stroke-opacity=".45"'),
    ]


def screw_cap(cx: float, foot: float, half: float, height: float, color: str) -> list[str]:
    """A ribbed screw cap down to ``foot``, with its tamper ring."""
    top, step = foot - height, 2 * half / 11
    side = (((half, top), (half, top + 6)), ((half, foot),))
    ribs = " ".join(
        f"M{cx - half + k * step:.1f},{top + 9:g} L{cx - half + k * step:.1f},{foot - 9:g}"
        for k in range(1, 11)
    )
    return [
        *lit(outline(cx, (half - 6, top), side), color, width=LW),
        _line(ribs, 1.4, ' stroke-opacity=".4"'),
        _line(f"M{cx - half:g},{foot - 6:g} L{cx + half:g},{foot - 6:g}", 1.4),
    ]


def flip_cap(cx: float, foot: float, half: float, height: float, color: str) -> list[str]:
    """A smooth cap whose lid flips up on a hinge: the seam under the lid and its thumb notch."""
    top = foot - height
    seam = top + height * 0.42
    side = (((half - 1, top), (half, top + 9)), ((half + 3, foot),))
    return [
        *lit(outline(cx, (half - 10, top), side), color, width=LW),
        _line(f"M{cx - half - 1:g},{seam:g} L{cx + half + 1:g},{seam:g}", 1.8),
        _path(f"M{cx - 15:g},{seam:g} Q{cx:g},{seam + 13:g} {cx + 15:g},{seam:g} Z", _shade(color, 0.35), 1.2),
        _highlight(f"M{cx - half * 0.72:g},{top + 7:g} L{cx + half * 0.5:g},{top + 7:g}", 3, 0.5),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# What the labels show
# --------------------------------------------------------------------------


def disk(cx: float, cy: float, r: float, color: str, width: float = 1.2) -> str:
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{color}" stroke="{INK}" stroke-width="{width:g}"/>'


def gleam(x: float, y: float, r: float, color: str = "#ffffff") -> str:
    """A four-pointed star of light."""
    s = r * 0.2
    return _path(
        f"M{x:g},{y - r:g} L{x + s:g},{y - s:g} L{x + r:g},{y:g} L{x + s:g},{y + s:g} L{x:g},{y + r:g} L{x - s:g},{y + s:g} L{x - r:g},{y:g} L{x - s:g},{y - s:g} Z",
        color, 1,
    )  # fmt: skip


def drop(x: float, y: float, r: float, color: str = WATER) -> str:
    return _path(
        f"M{x:g},{y - r * 1.6:g} Q{x + r:g},{y - r * 0.3:g} {x + r:g},{y + r * 0.2:g} Q{x + r:g},{y + r:g} {x:g},{y + r:g} Q{x - r:g},{y + r:g} {x - r:g},{y + r * 0.2:g} Q{x - r:g},{y - r * 0.3:g} {x:g},{y - r * 1.6:g} Z",
        color, 1.2,
    )  # fmt: skip


def bubbles(spots: tuple[tuple[float, float, float], ...], color: str = "") -> list[str]:
    """Soap bubbles, each ``(x, y, radius)`` with its own glint."""
    paint = color or _tint(WATER, 0.7)
    return [
        part
        for x, y, r in spots
        for part in (disk(x, y, r, paint), _highlight(f"M{x - r * 0.55:g},{y - r * 0.1:g} Q{x - r * 0.5:g},{y - r * 0.6:g} {x:g},{y - r * 0.6:g}", max(1.0, r * 0.2), 0.9))
    ]  # fmt: skip


def slice_of(cx: float, cy: float, r: float, rind: str, flesh: str) -> list[str]:
    """A cut round of citrus: its rind, its pith and eight segments."""
    wedge = f"M{cx:g},{cy - r * 0.1:g} L{cx + r * 0.27:g},{cy - r * 0.68:g} Q{cx:g},{cy - r * 0.86:g} {cx - r * 0.27:g},{cy - r * 0.68:g} Z"
    return [
        disk(cx, cy, r, rind, LW_DETAIL),
        disk(cx, cy, r * 0.86, "#fffbe6", 0.6),
        *(
            f'<path d="{wedge}" transform="rotate({a} {cx:g} {cy:g})" fill="{flesh}" stroke="{_shade(flesh, 0.3)}" stroke-width=".7" stroke-linejoin="round"/>'
            for a in range(0, 360, 45)
        ),
    ]


def car(x: float, y: float, k: float, color: str) -> list[str]:
    """A car from the side, its nose to the right, ``k`` times 120 wide and 52 tall."""
    shell = "M3,35 Q4,25 18,22 L31,8 Q36,2 46,2 L72,2 Q79,2 85,8 L97,20 L111,24 Q118,26 118,36 L116,43 L4,43 Z"
    return [
        f'<g transform="translate({x:g} {y:g}) scale({k:g})">',
        *lit(shell, color, "head-light", 2),
        _path("M36,20 L45,8 L59,8 L59,20 Z M64,8 L72,8 L86,20 L64,20 Z", _tint(WATER, 0.55), 1.2),
        _line("M61,8 L61,41 M66,26 L73,26", 1, ' stroke-opacity=".6"'),
        _path("M109,26 L117,30 L110,31 Z", "#fff3b8", 0.8),
        *(part for wheel in (28, 93) for part in (disk(wheel, 42, 10, RUBBER, 1.4), disk(wheel, 42, 4.8, STEEL))),
        _highlight("M9,30 L104,30", 2, 0.6),
        "</g>",
    ]  # fmt: skip
