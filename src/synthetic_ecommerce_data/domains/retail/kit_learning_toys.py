"""The four learning toys, lit and shaded (gen#1548): an activity cube, a shape sorter, a learning
tablet and a counting abacus. :mod:`kit_toys_learning` registers the shape and picks the toy by its
kind; the light is :mod:`kit_toy_light`'s. Each toy is in the product's color and prints its theme
on a plate of its own."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _panel,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    BLACK,
    STEEL,
    WHITE,
    _ell,
    _group,
    _rect,
    _star,
)

#: The bright colors of the beads, blocks and keys, whatever the toy's color.
MIX = ("#c8312e", "#3f6fb5", "#5f9a4a", "#f2c94c", "#e07a1f", "#f2a1b8")
LIP = ' fill-opacity=".55"'
#: The depth, front to back, a box's top is drawn to before it is laid back.
DEPTH = 120
#: How many of an abacus row's ten beads are pushed to its left end, row by row.
COUNTED = (3, 7, 5, 8, 4)


def plate(x: float, y: float, w: float, h: float, theme: str) -> list[str]:
    """The white plate that names the toy's theme, standing off the toy."""
    return [light.cast(x, y, w, h, 6, 3), *_panel(x, y, w, h, theme.title() or None, h * 0.62)]


def _colors(fill: Fill) -> list[str]:
    """The bright colors that are not the toy's own, so that a part never melts into the body."""
    return [c for c in MIX if c != fill.base.lower()]


def _on_side(x: float, y: float, right: float, up: float, parts: list[str]) -> str:
    """``parts``, drawn from 0,0, laid on the dark side of a :func:`kit_toy_light.box` whose front
    ends at ``x`` and starts at ``y``."""
    return f'<g transform="matrix(1 {-up / right:.3f} 0 1 {x:g} {y:g})">{"".join(parts)}</g>'


def _on_top(x: float, y: float, right: float, up: float, parts: list[str]) -> str:
    """``parts``, drawn from 0,0 in the box's width and :data:`DEPTH`, laid on its lit top."""
    lean = f"{right / DEPTH:.3f} {-up / DEPTH:.3f}"
    return f'<g transform="matrix(1 0 {lean} {x:g} {y:g})">{"".join(parts)}</g>'


def _outline(form: str, cx: float, cy: float, r: float) -> str:
    """The path of a sorter's ``circle``, ``square``, ``triangle`` or ``hexagon``."""
    if form == "circle":
        k = r * 0.552
        return (f"M{cx - r:.1f},{cy:.1f} C{cx - r:.1f},{cy - k:.1f} {cx - k:.1f},{cy - r:.1f} {cx:.1f},{cy - r:.1f} "
                f"C{cx + k:.1f},{cy - r:.1f} {cx + r:.1f},{cy - k:.1f} {cx + r:.1f},{cy:.1f} "
                f"C{cx + r:.1f},{cy + k:.1f} {cx + k:.1f},{cy + r:.1f} {cx:.1f},{cy + r:.1f} "
                f"C{cx - k:.1f},{cy + r:.1f} {cx - r:.1f},{cy + k:.1f} {cx - r:.1f},{cy:.1f} Z")  # fmt: skip
    sides, turn = {"square": (4, 45), "triangle": (3, -90)}.get(form, (6, 0))
    reach = r * 1.12
    points = [
        (cx + reach * math.cos(math.radians(turn + i * 360 / sides)),
         cy + reach * math.sin(math.radians(turn + i * 360 / sides)))
        for i in range(sides)
    ]  # fmt: skip
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def _hole(form: str, cx: float, cy: float, r: float) -> str:
    """A hole cut for a block: its lower edge catches the light and its upper one is in shade."""
    d = _outline(form, cx, cy, r)
    lip = f'<g transform="translate(1.6 2.2)">{_path(d, WHITE, 0, LIP)}</g>'
    return _group("hole", [lip, _path(d, "#33343c", LW_DETAIL), light.wash(d, "fade")])


def _block(form: str, cx: float, cy: float, r: float, paint: str) -> str:
    """A loose block that matches a hole: its lit face and the depth behind it, on its shadow."""
    d, dark = _outline(form, cx, cy, r), _shade(paint, 0.35)
    depth = [
        f'<g transform="translate({k * 2.4:.1f} {-k * 1.7:.1f})">{_path(d, dark, LW_DETAIL, stroke=ink)}</g>'
        for k, ink in ((5, INK), (4, dark), (3, dark), (2, dark), (1, dark))
    ]
    foot = light.wash_ell(cx + 6, cy + r, r * 1.5, r * 0.3, "spot")
    return _group("block", [foot, *depth, _path(d, paint, LW_DETAIL), light.wash(d, "sheen")])


def _gear(cx: float, cy: float, r: float, paint: str, teeth: int = 9) -> list[str]:
    """A spinning gear with a round knob."""
    points = []
    for i in range(teeth * 4):
        a = math.tau * (i + 0.5) / (teeth * 4)
        reach = r if i % 4 < 2 else r * 0.78
        points.append(f"{cx + reach * math.cos(a):.1f},{cy + reach * math.sin(a):.1f}")
    d = "M" + " L".join(points) + " Z"
    return [
        f'<g transform="translate(3 4)" opacity=".24">{_path(d, light.DARK, 0)}</g>',
        _path(d, paint, LW_DETAIL),
        light.wash(d, "sheen"),
        *light.ball(cx, cy, r * 0.34, WHITE),
    ]


def _clock(cx: float, cy: float, r: float, rim: str) -> list[str]:
    """A play clock with a colored rim, twelve ticks and two hands; it prints no number."""
    ticks = " ".join(
        f"M{cx + r * 0.66 * math.cos(a):.1f},{cy + r * 0.66 * math.sin(a):.1f} "
        f"L{cx + r * 0.78 * math.cos(a):.1f},{cy + r * 0.78 * math.sin(a):.1f}"
        for a in (math.tau * i / 12 for i in range(12))
    )
    return [
        light.wash_ell(cx + 4, cy + 6, r * 1.06, r * 1.06, "spot"),
        *light.ball(cx, cy, r, rim),
        _ell(cx, cy, r * 0.84, r * 0.84, WHITE, LW_DETAIL),
        _line(ticks, 2),
        _line(f"M{cx:g},{cy:g} L{cx:g},{cy - r * 0.55:.1f}", 3.4),
        _line(f"M{cx:g},{cy:g} L{cx + r * 0.38:.1f},{cy + r * 0.2:.1f}", 3.4, stroke=MIX[0]),
        light.wash_ell(cx, cy, r * 0.84, r * 0.84, "sheen"),
        *light.ball(cx, cy, r * 0.1, rim),
    ]


def _wire(d: str, paint: str) -> list[str]:
    """A bead maze's coated wire."""
    return [
        _line(d, 7),
        _line(d, 4.4, stroke=paint),
        _line(d, 1.4, ' stroke-opacity=".7" transform="translate(-.8 -.8)"', WHITE),
    ]


def activity_cube(paint: str, fill: Fill, theme: str) -> list[str]:
    """A cube with a clock, gears and a bead slide on its front, beads on its side and a bead maze
    on its top."""
    x, y, w, h, right, up = 36, 152, 244, 200, 84, 46
    mix = _colors(fill)
    side = [light.wash_rect(8, 14, 68, 172, "fade", 6)]
    for row in range(4):
        v = 42 + row * 40
        side += [_line(f"M10,{v} L74,{v}", 5), _line(f"M10,{v} L74,{v}", 3, stroke=STEEL)]
        side += [part for b in range(3)
                 for part in light.ball(20 + b * 17 + (row % 2) * 10, v, 8, mix[(row + b) % 5], 15)]  # fmt: skip
    return [
        *light.box(x, y, w, h, paint, fill.base, right, up),
        _on_side(x + w, y, right, up, side),
        # the bead maze: two looped wires and the beads that run along them
        light.wash_ell(200, 130, 128, 15, "spot"),
        _group("maze", [
            *_wire("M296,120 C316,20 236,18 226,70 C218,112 168,112 160,66 C154,40 118,30 104,64 L92,136", mix[1]),
            *_wire("M84,124 C80,30 150,24 176,48 C206,78 236,92 262,62 C282,36 318,34 318,70 L318,120", mix[0]),
            *(part for bx, by, c in ((87, 92, 2), (103, 66, 3), (143, 36, 4), (176, 48, 1), (197, 96, 0),
                                     (222, 82, 2), (262, 62, 3), (246, 42, 4), (318, 74, 1), (306, 92, 0))
              for part in light.ball(bx, by, 14, mix[c], 13)),
        ]).replace("<g ", '<g transform="translate(0 6)" ', 1),
        *plate(50, 164, 216, 36, theme),
        *_clock(92, 262, 46, mix[2]),
        *_gear(184, 250, 38, mix[0]),
        *_gear(239, 280, 28, mix[3]),
        # the bead slide along the foot
        light.cast(52, 322, 212, 16, 8, 2), _rect(52, 322, 212, 16, _shade(fill.base, 0.45), 8, LW_DETAIL),
        *(part for i, bx in enumerate((68, 92, 116, 222, 246)) for part in light.ball(bx, 330, 11.5, mix[i])),
    ]  # fmt: skip


def shape_sorter(paint: str, fill: Fill, theme: str) -> list[str]:
    """A box with a hole for each shape in its front, side and lid, a block halfway through the
    lid, and the loose blocks before it."""
    x, y, w, h, right, up = 36, 130, 240, 196, 88, 54
    mix, lid = _colors(fill), _shade(fill.base, 0.2)
    return [
        *light.box(x, y, w, h, paint, fill.base, right, up),
        _on_side(x + w, y, right, up, [_hole("hexagon", 44, 104, 27)]),
        # the lid: a board a little wider than the box
        *light.box(x - 6, y - 14, w + 12, 20, lid, fill.base, right, up),
        light.wash_rect(x, y + 6, w, 14, "fade"),
        _on_top(
            x - 6,
            y - 14,
            right,
            up,
            [
                _hole("circle", 52, 60, 34),
                _hole("square", 132, 60, 40),
                _hole("triangle", 208, 52, 36),
            ],
        ),  # fmt: skip
        *light.box(162, 42, 46, 50, mix[1], mix[1], 18, 11),
        *plate(50, 148, 212, 36, theme),
        _hole("circle", 78, 232, 30),
        _hole("square", 156, 232, 31),
        _hole("triangle", 234, 238, 33),
        _block("triangle", 72, 334, 29, mix[2]),
        _block("circle", 154, 330, 25, mix[0]),
        _block("square", 236, 330, 29, mix[3]),
        _block("hexagon", 322, 332, 24, mix[4]),
    ]


#: The letters of a tablet's keys as strokes in a 20 by 24 box.
LETTERS = (
    "M0,24 L10,0 L20,24 M4,15 L16,15",
    "M2,0 L2,24 M2,1 L10,1 Q18,1 18,6.5 Q18,12 10,12 L2,12 M10,12 Q19,12 19,18 Q19,23 10,23 L2,23",
    "M19,4 Q15,0 10,0 Q1,0 1,12 Q1,24 10,24 Q15,24 19,20",
    "M2,0 L2,24 M2,1 L8,1 Q19,2 19,12 Q19,22 8,23 L2,23",
)


def _letter(i: int, x: float, y: float, scale: float, color: str) -> str:
    where = f'transform="translate({x:g} {y:g}) scale({scale:g})"'
    return f'<g class="letter" {where}>{_line(LETTERS[i], 4, stroke=color)}</g>'


def learning_tablet(paint: str, fill: Fill, theme: str) -> list[str]:
    """A chunky tablet with a carry handle, a lit screen that shows an A and an apple, and raised
    letter keys."""
    mix, dark = _colors(fill), _shade(fill.base, 0.35)
    grip = "M118,74 L118,56 Q118,32 142,32 L258,32 Q282,32 282,56 L282,74"
    apple = "M254,140 Q244,131 233,136 Q219,143 222,163 Q226,185 242,187 Q250,184 256,187 Q273,185 276,163 Q279,143 265,136 Q259,133 254,140 Z"
    out = [
        _line(grip, 23), _line(grip, 18, stroke=dark),
        _line("M114,70 L114,56 Q114,28 142,28 L256,28", 3, ' stroke-opacity=".5" transform="translate(3 3)"', WHITE),
        _rect(34, 74, 332, 280, dark, 34),
        *light.face(34, 66, 332, 276, paint, 34, 3),
        _rect(42, 74, 316, 260, "none", 28, 2).replace(f'stroke="{INK}"', f'stroke="{WHITE}" stroke-opacity=".4"'),
        # the screen in its bezel
        *light.raised(58, 84, 284, 130, BLACK, 14, 3),
        _rect(68, 94, 264, 110, "#bfe3f2", 6, LW_DETAIL),
        _path("M68,176 Q130,150 200,176 T332,170 L332,204 L68,204 Z", "#8cc27a", 0),
        *light.ball(300, 118, 13, MIX[3]),
        _letter(0, 112, 112, 3, MIX[1]),
        light.wash_ell(252, 190, 34, 6, "spot"),
        _path(apple, MIX[0], LW_DETAIL), light.wash(apple, "ball"),
        _line("M254,140 Q253,128 260,121", 4, stroke="#8a5a3a"),
        _path("M258,128 Q268,116 280,122 Q272,133 258,128 Z", MIX[2], 1.2),
        _path("M68,94 L190,94 L120,204 L68,204 Z", WHITE, 0, ' fill-opacity=".22"'),
        *plate(58, 226, 284, 34, theme),
    ]  # fmt: skip
    for i, x in enumerate((58, 117, 176, 235, 294)):
        key = mix[i]
        out += [
            light.cast(x, 276, 48, 50, 12, 3), _rect(x, 276, 48, 50, _shade(key, 0.35), 12, LW_DETAIL),
            *light.face(x, 272, 48, 46, key, 12),
        ]  # fmt: skip
        out.append(
            _letter(i, x + 14, 283, 1, WHITE) if i < len(LETTERS) else _star(x + 24, 296, 16, WHITE)
        )
    return out


def counting_abacus(paint: str, fill: Fill, theme: str) -> list[str]:
    """A wooden frame in the toy's color with ten round beads on each of its five rods, some
    counted off to the left."""
    out = light.box(40, 326, 306, 28, paint, fill.base, 20, 14)
    out += [*light.tube(46, 66, 30, 262, paint), *light.tube(312, 66, 30, 262, paint)]
    for row, counted in enumerate(COUNTED):
        y, color = 112 + row * 45, MIX[row]
        rod = f"M76,{y} L312,{y}"
        out += [_line(rod, 7), _line(rod, 4.6, stroke=STEEL)]
        out.append(_line(f"M76,{y - 1} L312,{y - 1}", 1.2, stroke=WHITE))
        for b in range(10):
            x = 87 + b * 20.4 if b < counted else 301 - (9 - b) * 20.4
            out.append(_group("bead", light.ball(x, y, 10.2, color, 20)))
    return [
        *out,
        *light.box(32, 42, 322, 44, paint, fill.base, 14, 10),
        *plate(62, 47, 262, 34, theme),
    ]


#: The toys by their kind: the cube is drawn for a kind that is none of the others.
TOYS = {
    "shape sorter": shape_sorter,
    "learning tablet": learning_tablet,
    "counting abacus": counting_abacus,
}


def learning_toy(paint: str, fill: Fill, kind: str, theme: str) -> list[str]:
    """The learning toy of ``kind`` in ``paint``, under its light."""
    return [light.LIGHT, *TOYS.get(kind, activity_cube)(paint, fill, theme)]
