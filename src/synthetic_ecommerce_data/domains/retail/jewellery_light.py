"""The light, links and stones of the fine jewelry and watch kits (gen#1418).

:mod:`kit_fine_jewellery` and :mod:`kit_watch_straps` lay these over the record's own metal, so
each piece keeps the color it is sold in and only the light changes it. :data:`LIGHT` goes once in
a drawing; its ids are fixed, because every copy of it is the same. The light comes from the upper
left, as in :mod:`ground_shadow`.

- :func:`metal` paints a polished part: bands of light and shade across the record's metal.
- :func:`links` lays a chain of links along a line, a link seen flat and then one seen on its edge.
- :func:`brilliant` is a round or oval cut stone from above: its table, kites and girdle facets,
  each as light as it faces the light. :func:`set_stone` holds one in a collet by its claws.
- :func:`pearl` is a round pearl.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import STONES

GOLD, STEEL, PEARL = "#d4af37", "#cfd5da", "#f4efe6"
WHITE, BLACK = "#ffffff", "#000000"
Point = tuple[float, float]


def choice(what: str, value: str, options: tuple[str, ...]) -> str:
    """``value``, refused when it is not one of ``options``."""
    if value not in options:
        raise ValueError(f"unknown {what} {value!r}; {', '.join(options)}")
    return value


def stone_color(stone: str, what: str) -> str:
    """The color of ``stone``; a stone the kit has no color for is refused."""
    return STONES[choice(f"{what} stone", stone.lower(), tuple(STONES))]


def _stops(*stops: tuple[float, str, float]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{ink}" stop-opacity="{alpha:g}"/>'
        for at, ink, alpha in stops
    )


def _linear(gid: str, x2: int, y2: int, *stops: tuple[float, str, float]) -> str:
    return (
        f'<linearGradient id="fine-{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
        f"{_stops(*stops)}</linearGradient>"
    )


#: ``metal`` lies over a polished part, ``round`` over a bead or a dome, ``pearl`` over a pearl,
#: ``cloth`` over a card or a velvet pad and ``band`` over a strap bent round from left to right.
LIGHT = (
    _linear("metal", 1, 1, (0, WHITE, 0.72), (0.2, WHITE, 0.12), (0.38, BLACK, 0.2),
            (0.55, WHITE, 0.5), (0.74, BLACK, 0.06), (1, BLACK, 0.42))
    + _linear("cloth", 1, 1, (0, WHITE, 0.26), (0.45, WHITE, 0.04), (0.6, BLACK, 0.04),
              (1, BLACK, 0.34))
    + _linear("band", 1, 0, (0, BLACK, 0.34), (0.16, WHITE, 0.06), (0.3, WHITE, 0.42),
              (0.44, WHITE, 0.04), (0.7, BLACK, 0.1), (1, BLACK, 0.46))
    + '<radialGradient id="fine-round" cx=".5" cy=".5" r=".56" fx=".32" fy=".28">'
    + _stops((0, WHITE, 0.9), (0.24, WHITE, 0.24), (0.58, BLACK, 0.04), (0.86, BLACK, 0.4),
             (1, BLACK, 0.24))
    + '</radialGradient><radialGradient id="fine-pearl" cx=".5" cy=".5" r=".56" fx=".34" fy=".3">'
    + _stops((0, WHITE, 1), (0.3, WHITE, 0.5), (0.62, "#c9a9b8", 0.2), (0.88, "#5f5a72", 0.44),
             (1, "#b9b2c4", 0.3))
    + "</radialGradient>"
)  # fmt: skip


def wash(d: str, light: str, extra: str = "") -> str:
    """The path ``d`` painted with :data:`LIGHT`'s gradient ``light``."""
    return f'<path d="{d}" fill="url(#fine-{light})" stroke="none"{extra}/>'


def shadow(d: str, dx: float = 5, dy: float = 7, dark: float = 0.28) -> str:
    """The shadow the part ``d`` throws on what it lies on."""
    return (
        f'<path class="cast" d="{d}" fill="{BLACK}" fill-opacity="{dark:g}" '
        f'transform="translate({dx:g} {dy:g})"/>'
    )


def oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """A closed ellipse as two half arcs, which the sheet checks measure at their true size."""
    left, right = f"{cx - rx:.1f},{cy:.1f}", f"{cx + rx:.1f},{cy:.1f}"
    return f"M{left} A{rx:.1f},{ry:.1f} 0 0 1 {right} A{rx:.1f},{ry:.1f} 0 0 1 {left} Z"


def metal(d: str, paint: str, width: float = 2.4, extra: str = "") -> list[str]:
    """The polished metal part ``d`` in ``paint``."""
    rule = ' fill-rule="evenodd"' if "evenodd" in extra else ""
    return [_path(d, paint, width, extra), wash(d, "metal", rule)]


def bead(cx: float, cy: float, r: float, paint: str, width: float = 1.8) -> list[str]:
    """A polished round bead or dome."""
    d = oval(cx, cy, r, r)
    return [_path(d, paint, width, ' class="bead"'), wash(d, "round")]


def pearl(cx: float, cy: float, r: float) -> list[str]:
    """A round pearl."""
    d = oval(cx, cy, r, r)
    spot = oval(cx - r * 0.34, cy - r * 0.38, r * 0.17, r * 0.13)
    return [
        _path(d, PEARL, 1.8, ' class="pearl"'),
        wash(d, "pearl"),
        f'<path d="{spot}" fill="{WHITE}" fill-opacity=".95"/>',
    ]


def loop(cx: float, cy: float, rx: float, ry: float, wire: float, paint: str) -> list[str]:
    """A ring of wire: a jump ring, a bail or an extender's link."""
    d = oval(cx, cy, rx, ry)
    shine = f"M{cx - rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 0 1 {cx:.1f},{cy - ry:.1f}"
    return [
        _line(d, wire + 3),
        _line(d, wire, "", paint),
        _highlight(shine, wire * 0.4, 0.85),
    ]


def _walk(line: list[Point], step: float) -> list[tuple[float, float, float]]:
    """(x, y, direction) every ``step`` along ``line``, the step fitted to its whole length."""
    lengths = [math.dist(a, b) for a, b in zip(line, line[1:], strict=False)]
    count = max(2, round(sum(lengths) / step))
    fitted, out, k, gone = sum(lengths) / count, [], 0, 0.0
    for i in range(count):
        at = (i + 0.5) * fitted
        while k < len(lengths) - 1 and gone + lengths[k] < at:
            gone += lengths[k]
            k += 1
        (x0, y0), (x1, y1) = line[k], line[k + 1]
        t = (at - gone) / lengths[k]
        out.append((x0 + t * (x1 - x0), y0 + t * (y1 - y0), math.atan2(y1 - y0, x1 - x0)))
    return out


def links(line: list[Point], paint: str, size: float = 9.0) -> list[str]:
    """A chain along ``line``: open oval links ``size`` long in half, each through a link seen on
    its edge."""
    flat, edge, shine = [], [], []
    for i, (x, y, turn) in enumerate(_walk(line, size * 1.22)):
        ux, uy = math.cos(turn), math.sin(turn)
        if i % 2:
            reach = size * 0.72
            edge.append(f"M{x - reach * ux:.1f},{y - reach * uy:.1f} L{x + reach * ux:.1f},{y + reach * uy:.1f}")
            continue
        a, b = f"{x - size * ux:.1f},{y - size * uy:.1f}", f"{x + size * ux:.1f},{y + size * uy:.1f}"
        arc = f"A{size:.1f},{size * 0.62:.1f} {math.degrees(turn):.0f}"
        flat.append(f"M{a} {arc} 0 1 {b} {arc} 0 1 {a} Z")
        sign = 1 if uy * 0.45 - ux * 0.9 < 0 else -1  # the side of the link that faces the light
        nx, ny = sign * uy * size * 0.62, -sign * ux * size * 0.62
        shine.append(f"M{x + nx - ux * size * 0.35:.1f},{y + ny - uy * size * 0.35:.1f} L{x + nx + ux * size * 0.35:.1f},{y + ny + uy * size * 0.35:.1f}")
    wire = size * 0.36
    rings, bars, light = " ".join(flat), " ".join(edge), " ".join(shine)
    return [
        f'<g class="chain" fill="none" transform="translate(3 5)" stroke="{BLACK}" stroke-opacity=".3" stroke-width="{wire + 1:.1f}"><path d="{rings} {bars}"/></g>',
        _line(rings, wire + 2.6),
        _line(rings, wire, ' class="links"', paint),
        _highlight(light, wire * 0.55, 0.9),
        _line(bars, wire + 3.4),
        _line(bars, wire + 0.8, "", _shade(paint, 0.24)),
        _highlight(bars, wire * 0.3, 0.6),
    ]  # fmt: skip


def arc(cx: float, cy: float, rx: float, ry: float, start: float, end: float) -> list[Point]:
    """Points of an ellipse from ``start`` to ``end`` degrees, clockwise from the top."""
    turns = [math.radians(start + (end - start) * k / 72) for k in range(73)]
    return [(cx + rx * math.sin(t), cy - ry * math.cos(t)) for t in turns]


def clasp(x: float, y: float, size: float, paint: str) -> list[str]:
    """A lobster clasp hung from ``(x, y)``, ``size`` tall: its claw, its lever and its ring."""
    u = size / 60
    at = lambda px, py: f"{x + px * u:.1f},{y + py * u:.1f}"  # noqa: E731
    claw = (
        f"M{at(-6, 6)} C{at(-20, 12)} {at(-23, 34)} {at(-15, 48)} C{at(-8, 60)} {at(12, 60)} {at(16, 46)} "
        f"L{at(8, 42)} C{at(4, 50)} {at(-5, 49)} {at(-8, 42)} C{at(-12, 32)} {at(-8, 20)} {at(2, 18)} L{at(6, 6)} Z"
    )
    gate = f"M{at(0, 17)} C{at(12, 20)} {at(18, 32)} {at(15, 47)} L{at(8, 44)} C{at(10, 34)} {at(7, 27)} {at(-1, 25)} Z"
    lever = f"M{at(9, 18)} L{at(20, 12)} L{at(24, 18)} L{at(14, 26)} Z"
    return [
        shadow(claw, 3, 5),
        *metal(lever, paint, 1.6),
        *metal(gate, _shade(paint, 0.1), 1.6),
        *metal(claw, paint, 2, ' class="clasp"'),
        *loop(x, y, 7 * u, 7 * u, 4 * u, paint),
        _highlight(f"M{at(-15, 22)} Q{at(-17, 34)} {at(-11, 46)}", 2.6 * u, 0.85),
    ]


def _facet(color: str, x: float, y: float) -> str:
    """``color`` on a facet that faces ``(x, y)``: lighter to the upper left, darker away."""
    lit = (-0.55 * x - 0.83 * y) / max(1e-6, math.hypot(x, y))
    return _tint(color, 0.18 + 0.5 * lit) if lit > 0 else _shade(color, 0.08 - 0.42 * lit)


def brilliant(cx: float, cy: float, rx: float, ry: float, color: str) -> list[str]:
    """A brilliant cut stone in ``color`` seen from above, round or oval."""

    def at(turn: float, far: float) -> Point:
        a = math.radians(turn)
        return cx + rx * far * math.sin(a), cy - ry * far * math.cos(a)

    def cut(points: list[Point], n: int) -> str:
        mx = sum(p[0] for p in points) / len(points) - cx
        my = sum(p[1] for p in points) / len(points) - cy
        ink = _facet(color, mx, my)
        ink = _tint(ink, 0.16) if n % 2 else ink
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"
        return f'<path d="{d}" fill="{ink}" stroke="{_shade(color, 0.4)}" stroke-width=".8" stroke-opacity=".6" stroke-linejoin="round"/>'

    out = [_path(oval(cx, cy, rx, ry), _shade(color, 0.3), 1.6, ' class="stone"')]
    for k in range(8):
        a = 45 * k
        out += [
            cut([at(a - 22.5, 0.98), at(a - 11, 0.98), at(a, 0.78)], k),
            cut([at(a + 22.5, 0.98), at(a + 11, 0.98), at(a, 0.78)], k + 1),
            cut([at(a - 11, 0.98), at(a, 1.0), at(a + 11, 0.98), at(a, 0.78)], k),
            cut([at(a - 22.5, 0.98), at(a, 0.78), at(a - 22.5, 0.52)], k + 1),
            cut([at(a + 22.5, 0.98), at(a, 0.78), at(a + 22.5, 0.52)], k),
            cut([at(a - 22.5, 0.52), at(a, 0.78), at(a + 22.5, 0.52)], k),
        ]
    table = [at(22.5 + 45 * k, 0.52) for k in range(8)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in table) + " Z"
    out += [_path(d, _tint(color, 0.14), 1, "", _shade(color, 0.4)), wash(d, "metal")]
    gx, gy = at(-38, 0.66)
    s = min(rx, ry) * 0.3
    glint = f"M{gx:.1f},{gy - s:.1f} L{gx + s * 0.16:.1f},{gy - s * 0.16:.1f} L{gx + s:.1f},{gy:.1f} L{gx + s * 0.16:.1f},{gy + s * 0.16:.1f} L{gx:.1f},{gy + s:.1f} L{gx - s * 0.16:.1f},{gy + s * 0.16:.1f} L{gx - s:.1f},{gy:.1f} L{gx - s * 0.16:.1f},{gy - s * 0.16:.1f} Z"
    return [*out, f'<path d="{glint}" fill="{WHITE}" fill-opacity=".95"/>']


def set_stone(cx: float, cy: float, r: float, paint: str, color: str, ry: float = 0) -> list[str]:
    """A brilliant in a polished collet, held by its claws."""
    ry = ry or r
    out = metal(oval(cx, cy, r, ry), paint, 2.4, ' class="setting"')
    out += brilliant(cx, cy, r * 0.84, ry * 0.84, color)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        out += bead(
            cx + r * 0.87 * math.sin(a), cy - ry * 0.87 * math.cos(a), max(2.4, r * 0.085), paint, 1.2
        )
    return out
