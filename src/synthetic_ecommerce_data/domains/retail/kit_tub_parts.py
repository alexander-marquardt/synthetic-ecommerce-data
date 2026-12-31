"""The light, the plastic and the printed pictures of the tubs, pots and blocks of
``kit_tub_dairy`` and ``kit_tub_goods`` (gen#1195).

A round tub is seen from a little above, written by its half width, the depth of its rim's ellipse
and the rows its rim and its foot stand on. The light falls from the upper left, as in
:mod:`kit_textured`. What a pack prints of its food (a strawberry, a lemon, a scoop) is drawn here,
so that a flavor looks the same on every pack.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow, kit
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    _highlight,
    _line,
    _path,
    _shade,
    _word,
)

PAPER = "#fdfbf5"
GREY_TEXT = "#4c525a"

#: Gradient -> its direction and its stops: a round side, a lid seen from above, a flat face, the
#: fall of light down a face, and a ball of food.
_LIGHTS = (
    ("tub-round", 'x2="1" y2="0"', ((0, "#000000", 0.26), (0.08, "#ffffff", 0.05), (0.2, "#ffffff", 0.42), (0.36, "#ffffff", 0), (0.62, "#000000", 0), (0.93, "#000000", 0.3), (1, "#000000", 0.2))),
    ("tub-lid", 'x2="1" y2=".6"', ((0, "#ffffff", 0.2), (0.26, "#ffffff", 0.5), (0.46, "#ffffff", 0.04), (0.7, "#000000", 0.04), (1, "#000000", 0.22))),
    ("tub-flat", 'x2="1" y2=".7"', ((0, "#ffffff", 0.36), (0.45, "#ffffff", 0), (1, "#000000", 0.22))),
    ("tub-fall", 'x2="0" y2="1"', ((0, "#ffffff", 0.14), (0.4, "#ffffff", 0), (1, "#000000", 0.24))),
)  # fmt: skip


def stage(y: float, rx: float) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at the row ``y``."""
    out = []
    for gid, ends, stops in _LIGHTS:
        marks = "".join(
            f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{opacity:g}"/>'
            for at, color, opacity in stops
        )
        out.append(f'<linearGradient id="{gid}" x1="0" y1="0" {ends}>{marks}</linearGradient>')
    out.append(
        '<radialGradient id="tub-ball" cx=".34" cy=".28" r=".8">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".62"/>'
        '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity=".26"/></radialGradient>'
    )
    return [*out, ground_shadow.ellipse(200, y, rx, 9, opacity=0.18)]


def over(d: str, light: str) -> str:
    """The light of the gradient ``light`` laid over ``d``."""
    return f'<path d="{d}" fill="url(#{light})"/>'


def lit(d: str, paint: str, light: str = "tub-round", width: float = LW, extra: str = "") -> list[str]:
    """``d`` in ``paint`` under one of the lights of :func:`stage`."""
    return [_path(d, paint, width, extra), over(d, light)]


def shade(d: str, opacity: float = 0.2) -> str:
    """A soft shadow over ``d``."""
    return f'<path d="{d}" fill="#000000" fill-opacity="{opacity:g}"/>'


def _bow(cx: float, half: float, depth: float, y: float, way: int) -> str:
    """Half an ellipse as two curves (``sheet_cover`` reads no arc): from the left end of the row
    ``y`` to its right end (``way`` 1) or back (-1). A ``depth`` below 0 bows up."""
    k, near, far = 0.5523, half * way, depth
    return (
        f"C{cx - near:.1f},{y + far * k:.1f} {cx - near * k:.1f},{y + far:.1f} {cx:g},{y + far:.1f} "
        f"C{cx + near * k:.1f},{y + far:.1f} {cx + near:.1f},{y + far * k:.1f} {cx + near:.1f},{y:g}"
    )


def oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as path data."""
    return f"M{cx - rx:.1f},{cy:g} {_bow(cx, rx, -ry, cy, 1)} {_bow(cx, rx, ry, cy, -1)} Z"


def side(cx: float, top: tuple[float, float, float], foot: tuple[float, float, float]) -> str:
    """The side of a round tub: ``top`` and ``foot`` are each (half width, the ellipse's depth,
    its row). Both edges bow toward the viewer."""
    (b, rb, y1) = foot
    return f"{arc(cx, top)} L{cx + b:.1f},{y1:g} {_bow(cx, b, rb, y1, -1)} Z"


def across(
    top: tuple[float, float, float], foot: tuple[float, float, float], y: float
) -> tuple[float, float, float]:
    """The (half width, depth, row) of a tapering side at the row ``y``, for a band round it."""
    t = (y - top[2]) / (foot[2] - top[2])
    return (
        round(top[0] + (foot[0] - top[0]) * t, 1),
        round(top[1] + (foot[1] - top[1]) * t, 1),
        y,
    )


def arc(cx: float, at: tuple[float, float, float]) -> str:
    """The front edge of a round side at one row of it."""
    half, depth, y = at
    return f"M{cx - half:.1f},{y:g} {_bow(cx, half, depth, y, 1)}"


def box(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rectangle with corners of radius ``r``, as a path."""
    return (
        f"M{x + r:g},{y:g} L{x + w - r:g},{y:g} Q{x + w:g},{y:g} {x + w:g},{y + r:g} "
        f"L{x + w:g},{y + h - r:g} Q{x + w:g},{y + h:g} {x + w - r:g},{y + h:g} "
        f"L{x + r:g},{y + h:g} Q{x:g},{y + h:g} {x:g},{y + h - r:g} L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def moved(parts: list[str], x: float, y: float, sx: float, sy: float | None = None, turn: float = 0) -> str:
    """``parts``, drawn about the origin, at (x, y) and scaled."""
    turned = f" rotate({turn:g})" if turn else ""
    return f'<g transform="translate({x:g} {y:g}) scale({sx:g} {sx if sy is None else sy:g}){turned}">{"".join(parts)}</g>'


# --------------------------------------------------------------------------
# Print
# --------------------------------------------------------------------------


def on(color: str) -> str:
    """The ink that reads on ``color``: white on a dark one, the kit's ink on a light one."""
    red, green, blue = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return "#ffffff" if 0.3 * red + 0.59 * green + 0.11 * blue < 140 else INK


def rows(text: str, longest: int) -> list[str]:
    """``text`` on one row, or past ``longest`` letters on two, broken where they are most even."""
    words = text.split()
    if len(text) <= longest or len(words) == 1:
        return [text]
    halves = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return list(min(halves, key=lambda half: max(map(len, half))))


def line_name(cx: float, y: float, width: float, color: str, size: float = 15) -> list[str]:
    """The name of the pack's range, on one row or two, centered on the row ``y``."""
    named = rows(kit._MARKS.get("line", ""), 26)
    return [
        _word(text, cx, y + (i - (len(named) - 1) / 2) * size * 1.1, width, size, color)
        for i, text in enumerate(named)
    ]


def chips(cx: float, y: float, width: float) -> list[str]:
    """The colors of the flavors the range is sold in, as a row of dots; none for a single one."""
    colors = kit._MARKS.get("chips", "").split(",")
    if len(colors) == 1:
        return []
    step = width / len(colors)
    return [
        f'<circle class="chip" cx="{cx - width / 2 + (i + 0.5) * step:.1f}" cy="{y:g}" r="5.5" fill="{color}" stroke="{INK}" stroke-width="1"/>'
        for i, color in enumerate(colors)
    ]


# --------------------------------------------------------------------------
# The food on the label, each drawn about the origin, about 60 units across
# --------------------------------------------------------------------------


def strawberry() -> list[str]:
    berry = "M-23,-12 Q-14,-24 0,-20 Q14,-24 23,-12 Q27,6 11,24 Q0,36 -11,24 Q-27,6 -23,-12 Z"
    seeds = ((-13, -6), (-2, -9), (10, -6), (-8, 5), (4, 3), (15, 4), (-4, 15), (7, 14), (1, 24))
    leaves = "M0,-19 Q-10,-11 -21,-15 Q-14,-21 -10,-23 Q-12,-29 -13,-33 Q-4,-30 0,-25 Q4,-31 14,-32 Q12,-27 10,-23 Q15,-20 22,-15 Q10,-11 0,-19 Z"
    return [
        *lit(berry, "#d42a35", "tub-ball", 1.8, ' class="fruit"'),
        *(f'<ellipse cx="{x}" cy="{y}" rx="1.5" ry="2.3" fill="#f7dd7c"/>' for x, y in seeds),
        *lit(leaves, "#4a9a3d", "tub-flat", 1.4),
        _highlight("M-16,-8 Q-18,2 -11,13", 3.4, 0.6),
    ]


def lemon() -> list[str]:
    """A whole lemon behind a cut half."""
    whole = "M-36,-6 Q-32,-10 -29,-14 Q-16,-30 4,-26 Q22,-22 24,-8 Q28,-4 31,-2 Q28,2 24,4 Q14,18 -6,16 Q-24,14 -30,0 Z"
    segments = " ".join(
        f"M8,14 L{8 + 17 * math.cos(a):.1f},{14 + 17 * math.sin(a):.1f}"
        for a in (math.pi * k / 4 for k in range(8))
    )
    return [
        *lit(whole, "#f4d03a", "tub-ball", 1.8, ' class="fruit"'),
        *lit(oval(8, 14, 23, 22), "#f4d03a", "tub-flat", 1.8),
        _path(oval(8, 14, 19.5, 18.5), "#fffbe6", 0.8),
        _path(oval(8, 14, 17, 16), "#f9e36b", 0.8),
        _line(segments, 2, stroke="#fffbe6"),
        _highlight("M-22,-10 Q-12,-20 2,-19", 3.6, 0.75),
    ]


def coconut() -> list[str]:
    """A coconut cut in half, its flesh to the front."""
    hair = " ".join(f"M{x},{y} l{dx},{dy}" for x, y, dx, dy in ((-24, 12, 7, 9), (-13, 20, 5, 8), (0, 23, 1, 8), (13, 20, -4, 8), (24, 12, -7, 9)))
    return [
        *lit("M-32,-4 Q-31,32 0,34 Q31,32 32,-4 Z", "#74502f", "tub-ball", 1.8, ' class="fruit"'),
        _line(hair, 1.6, stroke="#4a3018"),
        *lit(oval(0, -4, 32, 17), "#5d3f24", "tub-flat", 1.8),
        *lit(oval(0, -4, 28, 14), "#ffffff", "tub-flat", 1.2),
        _path(oval(0, -1, 20, 9), "#dfe3dc", 1),
        _highlight("M-20,-9 Q-10,-14 4,-14", 2.6, 0.9),
    ]


def vanilla() -> list[str]:
    """A vanilla flower and two pods."""
    pods = "M-30,28 Q-6,20 30,-22 M-20,33 Q6,24 36,-10"
    petal = "M0,0 Q-9,-13 0,-27 Q9,-13 0,0 Z"
    return [
        _line(pods, 7, stroke="#2c1a10"),
        _line(pods, 4.4, stroke="#5b3a22"),
        _highlight("M-26,25 Q-4,18 26,-18", 1.2, 0.6),
        '<g transform="translate(-6 -4)">',
        *(
            f'<g transform="rotate({72 * k})">{"".join(lit(petal, "#fffaf0", "tub-flat", 1.4))}</g>'
            for k in range(5)
        ),
        *lit(oval(0, 0, 7, 7), "#f2c84b", "tub-ball", 1.4, ' class="flower"'),
        "</g>",
    ]


def honey() -> list[str]:
    """A wooden dipper with honey running off it."""
    drop = "M-16,2 Q-22,26 -8,30 Q-3,31 -4,20 Q-3,14 2,18 Q4,34 12,28 Q16,16 16,0 Z"
    return [
        _line("M6,-10 L30,-36", 7, stroke=INK),
        _line("M6,-10 L30,-36", 4.4, stroke="#c99255"),
        *lit("M-20,-2 Q-18,-20 2,-20 Q20,-18 20,0 Q18,16 0,17 Q-18,15 -20,-2 Z", "#c99255", "tub-ball", 1.8),
        _line("M-18,-8 Q0,0 18,-10 M-20,0 Q0,9 20,-2 M-16,9 Q0,16 17,6", 2, stroke="#8a5a28"),
        *lit(drop, "#e9a01f", "tub-ball", 1.6, ' class="honey"'),
        _highlight("M-12,8 Q-15,18 -11,24", 2.6, 0.8),
    ]


def mint() -> list[str]:
    """Two mint leaves and a square of dark chocolate."""
    leaf = "M0,0 Q-20,-8 -30,-30 Q-6,-28 0,0 Z"
    return [
        *lit("M-14,4 L16,-2 L22,24 L-8,30 Z", "#4a2a1a", "tub-flat", 1.6, ' class="chocolate"'),
        _line("M1,1 L7,27 M-11,17 L19,11", 1.4, stroke="#2e180e"),
        *lit(leaf, "#4fa36b", "tub-flat", 1.6),
        *lit("M2,0 Q-2,-22 16,-36 Q24,-14 2,0 Z", "#5fb37b", "tub-flat", 1.6),
        _line("M-2,-3 Q-14,-12 -26,-27 M3,-4 Q6,-18 15,-31", 1.2, stroke="#2f7348"),
    ]


def comb() -> list[str]:
    """Broken pieces of honeycomb toffee, their bubbles showing."""
    pieces = (
        ("M-32,18 L-24,-12 L-2,-18 L8,2 L-4,24 Z", ((-20, 2, 4), (-8, -6, 3), (-10, 10, 5), (-22, 13, 2.6))),
        ("M2,26 L12,-4 L30,-8 L34,16 L20,30 Z", ((14, 10, 4), (24, 2, 3), (24, 18, 4.4), (12, 22, 2.4))),
        ("M-4,-14 L4,-34 L22,-30 L20,-12 Z", ((6, -20, 3.4), (14, -25, 2.4))),
    )  # fmt: skip
    out: list[str] = []
    for d, holes in pieces:
        out += lit(d, "#dd9a2b", "tub-flat", 1.8, ' class="honeycomb"')
        out += [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#a8660f"/>' for x, y, r in holes]
    return out


def caramel() -> list[str]:
    """Two soft caramels and grains of salt."""
    salt = ((-30, 26), (-20, 31), (30, 28), (22, 33), (-6, 33), (6, 30))
    out: list[str] = []
    for x, y in ((-30, -4), (0, -22)):
        out += lit(f"M{x},{y} l12,-9 l24,0 l-12,9 Z", "#e0a04c", "tub-flat", 1.6)
        out += lit(f"M{x + 24},{y} l12,-9 l0,24 l-12,9 Z", "#9b5d1c", "tub-flat", 1.6)
        out += lit(f"M{x},{y} l24,0 l0,24 l-24,0 Z", "#c67f2e", "tub-flat", 1.6, ' class="caramel"')
    out += [
        f'<path d="M{x},{y} l5,-2 l3,4 l-5,3 Z" fill="#ffffff" stroke="{INK}" stroke-width=".8"/>'
        for x, y in salt
    ]
    return out


def ripple(x: float, y: float, r: float, color: str) -> str:
    """A sauce rippled through a scoop of radius ``r``."""
    return _line(
        f"M{x - r * 0.72:.1f},{y - r * 0.1:.1f} Q{x - r * 0.3:.1f},{y - r * 0.62:.1f} {x + r * 0.08:.1f},{y - r * 0.16:.1f} "
        f"Q{x + r * 0.4:.1f},{y + r * 0.24:.1f} {x + r * 0.78:.1f},{y - r * 0.2:.1f} M{x - r * 0.5:.1f},{y + r * 0.42:.1f} Q{x:.1f},{y + r * 0.1:.1f} {x + r * 0.5:.1f},{y + r * 0.46:.1f}",
        r * 0.16,
        ' class="ripple"',
        color,
    )


def scoop(x: float, y: float, r: float, color: str) -> list[str]:
    """One scoop of ice cream: a ball with the scoop's drag lines and a ruffled foot."""
    ruffle = " ".join(
        f"Q{x - r + (i + 0.5) * r / 3:.1f},{y + r * (1.12 if i % 2 else 1.0):.1f} {x - r + (i + 1) * r / 3:.1f},{y + r * 0.74:.1f}"
        for i in range(6)
    )
    ball = (
        f"M{x - r:.1f},{y + r * 0.74:.1f} Q{x - r * 1.14:.1f},{y + r * 0.5:.1f} {x - r * 0.98:.1f},{y + r * 0.3:.1f} "
        f"A{r:g},{r:g} 0 1 1 {x + r * 0.98:.1f},{y + r * 0.3:.1f} Q{x + r * 1.14:.1f},{y + r * 0.5:.1f} {x + r:.1f},{y + r * 0.74:.1f}"
    )
    foot = f"M{x - r:.1f},{y + r * 0.74:.1f} {ruffle} Z"
    drag = (
        f"M{x - r * 0.7:.1f},{y + r * 0.3:.1f} Q{x - r * 0.2:.1f},{y + r * 0.52:.1f} {x + r * 0.3:.1f},{y + r * 0.34:.1f} "
        f"M{x - r * 0.1:.1f},{y - r * 0.5:.1f} Q{x + r * 0.4:.1f},{y - r * 0.4:.1f} {x + r * 0.66:.1f},{y:.1f}"
    )
    return [
        *lit(foot, _shade(color, 0.06), "tub-fall", 1.8),
        *lit(f"{ball} Z", color, "tub-ball", 1.8, ' class="scoop"'),
        _line(drag, 1.8, ' stroke-opacity=".5"', _shade(color, 0.3)),
        _highlight(f"M{x - r * 0.66:.1f},{y - r * 0.24:.1f} Q{x - r * 0.5:.1f},{y - r * 0.66:.1f} {x - r * 0.08:.1f},{y - r * 0.78:.1f}", r * 0.1, 0.75),
    ]


def swirl(color: str) -> list[str]:
    """A dollop of yogurt or cream with a curled tip, about the origin, 90 units across."""
    d = (
        "M-46,20 Q-50,0 -30,-6 Q-32,-20 -12,-22 Q-10,-38 10,-42 Q4,-32 14,-24 "
        "Q34,-20 30,-6 Q50,0 46,20 Q24,32 0,32 Q-24,32 -46,20 Z"
    )
    return [
        f'<path class="yogurt" d="{d}" fill="{color}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>',
        over(d, "tub-ball"),
        _line("M-30,-5 Q-4,8 30,-5 M-12,-21 Q4,-12 16,-22 M-40,14 Q0,28 40,14", 1.8, ' stroke-opacity=".55"', _shade(color, 0.28)),
        _highlight("M-24,-10 Q-22,-17 -8,-19 M-41,8 Q-40,2 -30,0", 3, 0.9),
    ]


def panel_text(rows_: list[tuple[str, float, float, float, str]], cx: float) -> list[str]:
    """Rows of (text, row, width, largest size, color) centered on ``cx``; an empty one is left out."""
    return [_word(text, cx, y, width, size, color) for text, y, width, size, color in rows_ if text]
