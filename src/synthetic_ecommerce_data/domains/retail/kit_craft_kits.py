"""The craft kits, lit and shaded (gen#1548): the open box of the craft tub (beads, mosaic tiles,
gems or pom-poms in its trays) and the contents of the painting, bead, slime, knitting and coloring
kits. :mod:`kit_toys_learning` registers the tub; :mod:`kit_toys_craft` registers the kits, reads
their counts and passes them here, where each piece counted is drawn (``class="piece"``). The light
is :mod:`kit_toy_light`'s."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_learning_toys import MIX, plate
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    BLACK,
    RAINBOW,
    STEEL,
    WHITE,
    WOOD,
    _ell,
    _group,
    _rect,
    _star,
)

RED, GLASS = "#d93b30", "#e3eef0"


def _piece(parts: list[str]) -> str:
    return _group("piece", parts)


# --- the craft tub -------------------------------------------------------------------------


def _bead(cx: float, cy: float, r: float, color: str) -> list[str]:
    """A round bead with its threading hole."""
    return [*light.ball(cx, cy, r, color), _ell(cx, cy, r * 0.3, r * 0.3, _shade(color, 0.55), 0.8)]


def _tile(cx: float, cy: float, r: float, color: str) -> list[str]:
    """A glazed mosaic tile, turned a little as it lies."""
    a, turn = r * 0.86, (cx * 7 + cy * 3) % 40 - 20
    tile = [light.cast(cx - a, cy - a, a * 2, a * 2, 2, 1.5),
            *light.face(cx - a, cy - a, a * 2, a * 2, color, 2)]  # fmt: skip
    return [f'<g transform="rotate({turn:.0f} {cx:.1f} {cy:.1f})">{"".join(tile)}</g>']


def _gem(cx: float, cy: float, r: float, color: str) -> list[str]:
    """A cut gem from above: lit facets at its upper left, dark ones at its lower right, and the
    flat table in the middle."""

    def at(i: int, reach: float) -> str:
        a = math.tau * (i + 0.5) / 8
        return f"{cx + reach * math.cos(a):.1f},{cy + reach * math.sin(a):.1f}"

    def facets(first: int, last: int) -> str:
        rim = [at(i, r) for i in range(first, last + 1)]
        table = [at(i, r * 0.54) for i in range(last, first - 1, -1)]
        return "M" + " L".join(rim + table) + " Z"

    cuts = " ".join(f"M{at(i, r * 0.54)} L{at(i, r)}" for i in range(8))
    return [
        _path("M" + " L".join(at(i, r) for i in range(8)) + " Z", color, 1.2),
        _path(facets(3, 6), _tint(color, 0.55), 0),
        _path(facets(0, 2), _shade(color, 0.38), 0),
        _path("M" + " L".join(at(i, r * 0.54) for i in range(8)) + " Z", _tint(color, 0.22), 0),
        _line(cuts, 0.7, stroke=_tint(color, 0.75)),
    ]


def _pom(cx: float, cy: float, r: float, color: str) -> list[str]:
    """A fluffy pom-pom: a ragged edge, a second ring of tufts and a soft light."""

    def tufts(reach: float, n: int) -> str:
        at = [(reach * (1 if i % 2 else 0.84), math.tau * i / (n * 2)) for i in range(n * 2)]
        return (
            "M"
            + " L".join(f"{cx + d * math.cos(a):.1f},{cy + d * math.sin(a):.1f}" for d, a in at)
            + " Z"
        )

    return [
        _path(tufts(r * 1.06, 15), _shade(color, 0.16), 1.1),
        _path(tufts(r * 0.74, 11), color, 0),
        light.wash_ell(cx, cy, r, r, "ball"),
    ]


Piece = Callable[[float, float, float, str], list[str]]


def _garland(draw: Piece) -> list[str]:
    """A string of pieces hung across the lid: a finished bead necklace."""
    cord = "M76,96 Q200,176 324,96"
    at = [(t / 11, MIX[t % len(MIX)]) for t in range(12)]
    return [
        _line(cord, 2.4),
        *(part for t, c in at for part in draw(76 + 248 * t, 96 + 160 * t * (1 - t), 11, c)),
    ]


def _mosaic(draw: Piece) -> list[str]:
    """A finished mosaic: three rows of set tiles in a wave of colors."""
    return [
        part
        for row in range(3)
        for col in range(15)
        for part in draw(74 + col * 18, 99 + row * 18, 9.4, MIX[(col + row % 2) // 2 % len(MIX)])
    ]


def _gem_picture(draw: Piece) -> list[str]:
    """A finished gem picture: two rows of set gems, each row in step with the other."""
    return [
        part
        for row in range(2)
        for col in range(10)
        for part in draw(76 + col * 27.2, 104 + row * 27, 13, MIX[(col + row * 3) % len(MIX)])
    ]


def _caterpillar(draw: Piece) -> list[str]:
    """A finished pom-pom caterpillar with two eyes."""
    body = [part for i in range(6)
            for part in draw(106 + i * 34, 124 - (i % 2) * 8, 20, MIX[i % len(MIX)])]  # fmt: skip
    head = [
        _line("M300,104 Q300,90 292,86 M312,104 Q314,90 322,87", 2.4),
        *draw(306, 118, 24, MIX[2]),
        *(part for x in (299, 314) for part in (_ell(x, 114, 5, 6, WHITE, 1.2), _ell(x + 1, 115, 2, 2.6, INK, 0))),
        _line("M299,126 Q306,132 313,126", 2),
    ]  # fmt: skip
    return [*body, *head]


#: How each craft's piece is drawn, and what its lid shows made of them.
CRAFTS: dict[str, tuple[Piece, Callable[[Piece], list[str]]]] = {
    "mosaic": (_tile, _mosaic),
    "gem art": (_gem, _gem_picture),
    "pom-pom": (_pom, _caterpillar),
}


def craft_tub(paint: str, fill: Fill, kind: str, theme: str) -> list[str]:
    """A craft kit's open box: the lid stands behind with the theme and a finished make on it, and
    the craft's pieces lie heaped in the four trays. Beads are drawn for any other craft."""
    draw, made = CRAFTS.get(kind, (_bead, _garland))
    out = [
        light.LIGHT,
        *light.box(46, 36, 304, 124, paint, fill.base, 10, 6),
        _rect(56, 84, 284, 68, _tint(fill.base, 0.82), 8, LW_DETAIL),
        light.wash_rect(56, 84, 284, 10, "fade", 4),
        *plate(64, 42, 268, 36, theme),
        *made(draw),
        # the box: its rim, the trays sunk in it, and its front wall
        *light.face(32, 158, 336, 168, _tint(fill.base, 0.6), 10, 3),
        *light.face(32, 322, 336, 34, paint, 4, 3),
        light.wash_rect(33, 323, 334, 8, "fade"),
    ]
    for i in range(4):
        x, y = 42 + (i % 2) * 161, 166 + (i // 2) * 77
        out += [
            _rect(x, y, 155, 71, _tint(fill.base, 0.85), 8, LW_DETAIL),
            light.wash_rect(x, y, 155, 24, "fade", 8),
        ]
        # two rows side by side, and four more pieces heaped on them
        heap = [(20 + c * 28.5, 21 + r * 30) for r in range(2) for c in range(5)]
        heap += [(34 + c * 28.5, 36) for c in range(4)]
        for j, (dx, dy) in enumerate(heap):
            color = MIX[(i * 2 + j) % len(MIX)]
            out.append(_group("heaped", draw(x + dx, y + dy, 14, color)))
    return out


# --- the counted kits ----------------------------------------------------------------------


def _brush(x: float, y: float, turn: float, color: str) -> str:
    """A paint brush: a lacquered handle, a steel ferrule and a tip wet with ``color``."""
    handle = f"M{x:.1f},{y:.1f} Q{x + 60:.1f},{y - 12:.1f} {x + 166:.1f},{y - 7:.1f} L{x + 166:.1f},{y + 7:.1f} Q{x + 60:.1f},{y + 12:.1f} {x:.1f},{y:.1f} Z"
    tip = f"M{x + 196:.1f},{y - 8:.1f} Q{x + 222:.1f},{y - 9:.1f} {x + 238:.1f},{y:.1f} Q{x + 222:.1f},{y + 9:.1f} {x + 196:.1f},{y + 8:.1f} Z"
    return _piece([
        f'<g transform="rotate({turn:g} {x:.1f} {y:.1f})">',
        light.wash_rect(x + 8, y + 6, 226, 11, "spot", 5),
        _path(handle, RED, LW_DETAIL), light.wash(handle, "fade"),
        _line(f"M{x + 14:.1f},{y - 1.5:.1f} Q{x + 70:.1f},{y - 7:.1f} {x + 158:.1f},{y - 3:.1f}", 2.2, ' stroke-opacity=".7"', WHITE),
        *light.face(x + 166, y - 8, 30, 16, STEEL, 1), _line(f"M{x + 174:.1f},{y - 8:.1f} L{x + 174:.1f},{y + 8:.1f} M{x + 186:.1f},{y - 8:.1f} L{x + 186:.1f},{y + 8:.1f}", 1.2),
        _path(tip, color, LW_DETAIL), light.wash(tip, "sheen"), "</g>",
    ])  # fmt: skip


def _water_pot(x: float, y: float) -> str:
    """A clear pot of water."""
    glass = f"M{x:.1f},{y:.1f} L{x + 78:.1f},{y:.1f} L{x + 68:.1f},{y + 86:.1f} Q{x + 39:.1f},{y + 94:.1f} {x + 10:.1f},{y + 86:.1f} Z"
    water = f"M{x + 4:.1f},{y + 32:.1f} L{x + 74:.1f},{y + 32:.1f} L{x + 67:.1f},{y + 85:.1f} Q{x + 39:.1f},{y + 92:.1f} {x + 11:.1f},{y + 85:.1f} Z"
    return _piece([
        light.wash_ell(x + 44, y + 88, 44, 7, "spot"),
        _path(glass, GLASS), _path(water, _tint("#2f8fc4", 0.45), 1.2), light.wash(glass, "tube"),
        _ell(x + 39, y + 32, 35, 6, _tint("#2f8fc4", 0.7), 1), _ell(x + 39, y, 39, 8, _tint(GLASS, 0.5), LW_DETAIL),
    ])  # fmt: skip


def painting(paint: str, fill: Fill, pans: int, brushes: int, pots: int) -> list[str]:
    """An open tin of paint pans under its lid, whose inside is for mixing, with brushes and a
    water pot before it."""
    rows = 1 if pans <= 6 else 2
    cols = max(1, math.ceil(pans / rows))
    out = [
        *light.face(32, 32, 312, 92, paint, 12, 3),
        _rect(42, 41, 292, 76, WHITE, 8, LW_DETAIL),
        light.wash_rect(42, 41, 292, 76, "sheen", 8),
    ]
    for i, well in enumerate((90, 188, 286)):  # the mixing wells, a little paint left in each
        out += [_ell(well, 79, 42, 29, "#e9ecee", 1.4), light.wash_ell(well, 76, 40, 25, "fade")]
        out += [
            _ell(well + 5, 87, 24, 12, _tint(RAINBOW[i * 2 + 1], 0.25), 0),
            light.wash_ell(well + 5, 87, 24, 12, "ball"),
        ]
    out += [
        *light.face(32, 128, 312, 142, paint, 12, 3),
        _rect(42, 136, 292, 118, "#3a3f4a", 6, LW_DETAIL),
        light.wash_rect(42, 136, 292, 24, "fade", 6),
        light.wash_rect(33, 258, 310, 11, "fade", 4),
        *(part for x in (78, 274) for part in light.tube(x, 121, 26, 11, STEEL)),
    ]
    pw, ph = 284 / cols, 112 / rows
    for i in range(pans):
        x, y = 46 + pw * (i % cols), 139 + ph * (i // cols)
        w, h, c = pw - 5, ph - 5, RAINBOW[i % len(RAINBOW)]
        out.append(_piece([
            _rect(x, y, w, h, WHITE, 5, 1.4), _rect(x + 4, y + 4, w - 8, h - 8, c, 5, 1),
            light.wash_rect(x + 4, y + 4, w - 8, h - 8, "sheen", 5),
            _path(f"M{x + 10:.1f},{y + h - 14:.1f} L{x + 10:.1f},{y + 14:.1f} Q{x + 10:.1f},{y + 10:.1f} {x + 15:.1f},{y + 10:.1f} L{x + w - 14:.1f},{y + 10:.1f}", "none", 2.6, ' stroke-opacity=".7"', stroke=WHITE),
        ]))  # fmt: skip
    for i in range(brushes):
        out.append(_brush(36, 300 + i * 30, -2 + i * 3, RAINBOW[i * 4 % len(RAINBOW)]))
    return [*out, *(_water_pot(286, 262) for _ in range(pots))]


def beads(paint: str, fill: Fill, tubs: int, cords: int, trays: int) -> list[str]:
    """A sorting tray with a clear tub of beads in each place, and the elastic cords before it."""
    out = [
        _piece([
            *light.face(32, 34, 336, 232, paint, 14, 3),
            _rect(43, 45, 314, 202, _tint(fill.base, 0.5), 8, LW_DETAIL),
            light.wash_rect(43, 45, 314, 20, "fade", 8), light.wash_rect(33, 252, 334, 13, "fade", 6),
        ])
        for _ in range(trays)
    ]  # fmt: skip
    cols = max(1, math.ceil(tubs / 2))
    tw = 310 / cols
    for i in range(tubs):
        x, y, c = 47 + tw * (i % cols), 49 + 98 * (i // cols), RAINBOW[i % len(RAINBOW)]
        w, tub_beads = tw - 4, []
        across = max(4, round(w / 24))
        step = (w - 26) / (across - 1)
        for k in range(across * 4):
            bx = x + 13 + (k % across) * step
            tub_beads += _bead(bx, y + 16 + (k // across) * 21, min(9, step * 0.52), c)
        out.append(_piece([
            light.cast(x, y, w, 94, 8, 3), _rect(x, y, w, 94, WHITE, 8, 1.6), *tub_beads,
            _path(f"M{x + 6:.1f},{y + 6:.1f} L{x + w * 0.42:.1f},{y + 6:.1f} L{x + w * 0.2:.1f},{y + 88:.1f} L{x + 6:.1f},{y + 88:.1f} Z", WHITE, 0, ' fill-opacity=".28"'),
        ]))  # fmt: skip
    for i in range(cords):
        y = 284 + i * 20
        c = RAINBOW[(i * 3 + 1) % len(RAINBOW)]
        d = f"M{40 + i * 6},{y} C110,{y - 22} 130,{y + 24} 200,{y + 2} S300,{y - 18} {360 - i * 5},{y + 6}"
        out.append(_piece([
            f'<g transform="translate(3 5)" opacity=".2">{_line(d, 6, stroke=light.DARK)}</g>',
            _line(d, 7.5), _line(d, 5, stroke=c), _line(d, 1.5, ' stroke-opacity=".7" transform="translate(-.6 -1)"', WHITE),
        ]))  # fmt: skip
    return out


def _slime_tub(cx: float, y: float, color: str) -> str:
    """A clear tub with glossy slime in it, and its lid."""
    tub = f"M{cx - 31:.1f},{y + 16:.1f} L{cx + 31:.1f},{y + 16:.1f} L{cx + 27:.1f},{y + 92:.1f} Q{cx:.1f},{y + 99:.1f} {cx - 27:.1f},{y + 92:.1f} Z"
    slime = f"M{cx - 30:.1f},{y + 36:.1f} Q{cx - 14:.1f},{y + 26:.1f} {cx:.1f},{y + 36:.1f} T{cx + 30:.1f},{y + 34:.1f} L{cx + 27:.1f},{y + 92:.1f} Q{cx:.1f},{y + 99:.1f} {cx - 27:.1f},{y + 92:.1f} Z"
    return _piece([
        light.wash_ell(cx + 4, y + 94, 34, 6, "spot"),
        _path(tub, GLASS), _path(slime, _tint(color, 0.2), 1.2), light.wash(tub, "tube"),
        _path(f"M{cx - 20:.1f},{y + 46:.1f} Q{cx - 21:.1f},{y + 66:.1f} {cx - 17:.1f},{y + 82:.1f}", "none", 5, ' stroke-opacity=".65"', stroke=WHITE),
        *light.tube(cx - 34, y, 68, 20, color, 5), light.wash_rect(cx - 30, y + 20, 60, 7, "fade"),
    ])  # fmt: skip


def _glitter(x: float, y: float, color: str) -> str:
    """A clear pot of glitter with a screw top."""
    flecks = "".join(
        f'<circle cx="{x + 6 + (k * 8) % 21:.1f}" cy="{y + 32 + (k * 11) % 47:.1f}" r="{1.5 + k % 3 * 0.5:g}" '
        f'fill="{("#f2c94c", color, WHITE)[k % 3]}"/>'
        for k in range(24)
    )  # fmt: skip
    return _piece([
        light.wash_ell(x + 18, y + 84, 20, 5, "spot"),
        _rect(x, y + 14, 32, 70, _tint(color, 0.55), 5, LW_DETAIL), flecks,
        light.wash_rect(x, y + 14, 32, 70, "tube", 5), *light.tube(x - 1, y, 34, 19, color, 4),
    ])  # fmt: skip


def slime(paint: str, fill: Fill, tubs: int, glitters: int, cups: int) -> list[str]:
    """The kit's box with a splash of slime on it, and its tubs, glitter pots and cup before it."""
    splash = "M76,92 Q70,58 112,60 Q138,44 162,58 Q196,42 226,58 Q262,44 288,62 Q328,60 322,92 Q326,112 300,110 Q292,112 290,124 Q286,136 278,124 Q274,108 246,112 Q232,112 230,120 Q224,130 218,118 Q200,106 172,114 Q160,116 158,128 Q150,138 146,122 Q140,108 112,114 Q78,116 76,92 Z"
    goo = _tint(fill.base, 0.55)
    out = [
        *light.box(32, 42, 324, 104, paint, fill.base, 12, 10),
        f'<g transform="translate(3 4)" opacity=".24">{_path(splash, light.DARK, 0)}</g>',
        _path(splash, goo, LW_DETAIL), light.wash(splash, "sheen"),
        _line("M90,84 Q94,70 116,72 M170,70 Q192,58 212,68", 5, ' stroke-opacity=".7"', WHITE),
        *(_star(x, y, r, "#f2c94c", 1.2) for x, y, r in ((130, 92, 11), (206, 90, 14), (278, 86, 11))),
    ]  # fmt: skip
    cols = max(1, math.ceil(tubs / 2))
    for i in range(tubs):
        color = RAINBOW[(i * 2) % len(RAINBOW)]
        out.append(_slime_tub(66 + (i % cols) * 72, 152 + (i // cols) * 102, color))
    for i in range(glitters):
        out.append(_glitter(252 + i * 39, 156, RAINBOW[(i * 3) % len(RAINBOW)]))
    cup = "M262,262 L362,262 L350,346 Q312,358 274,346 Z"
    for _ in range(cups):
        out.append(_piece([
            light.wash_ell(316, 348, 48, 8, "spot"), _path(cup, WHITE), light.wash(cup, "tube"),
            _ell(312, 262, 50, 9, _tint(STEEL, 0.5), LW_DETAIL), light.wash_ell(312, 263, 46, 7, "fade"),
            _line("M322,290 L350,290 M328,306 L348,306 M322,322 L346,322", 2),
        ]))  # fmt: skip
    return out


def _yarn_ball(cx: float, cy: float, r: float, color: str) -> str:
    """A ball of chunky yarn: strands wound one way, and a band wound across them."""

    def strand(turn: float, t: float) -> str:
        half = math.acos(t)
        ends = [
            (cx + r * math.cos(turn + s * half), cy + r * math.sin(turn + s * half))
            for s in (-1, 1)
        ]
        bulge = r * (t + 0.3 * (1 - abs(t)))
        (x0, y0), (x1, y1) = ends
        return (f"M{x0:.1f},{y0:.1f} Q{cx + bulge * math.cos(turn):.1f},{cy + bulge * math.sin(turn):.1f} "
                f"{x1:.1f},{y1:.1f}")  # fmt: skip

    def wound(turn: float, ts: list[float]) -> list[str]:
        d = " ".join(strand(turn, t) for t in ts)
        return [_line(d, 2, stroke=_shade(color, 0.38)),
                _line(d, 2, ' stroke-opacity=".5" transform="translate(-2.4 -2.4)"', _tint(color, 0.7))]  # fmt: skip

    band = [-0.42 + i * 0.14 for i in range(7)]
    lens = f"{strand(0.9, band[0])} L{strand(0.9 + math.pi, -band[-1])[1:]} Z"
    return _piece([
        light.wash_ell(cx + 6, cy + r - 3, r, r * 0.14, "spot"),
        _ell(cx, cy, r, r, color), *wound(-0.7, [-0.88 + i * 0.147 for i in range(13)]),
        _path(lens, color, 0),
        *wound(0.9, band),
        light.wash_ell(cx, cy, r, r, "ball"), _ell(cx, cy, r, r, "none"),
    ])  # fmt: skip


def knitting(paint: str, fill: Fill, needles: int, balls: int, books: int) -> list[str]:
    """A pattern booklet, balls of chunky yarn and a pair of bamboo needles stuck through one."""
    tails = "M96,98 L120,98 L122,160 L98,160 Z M122,98 L142,98 L146,142 L125,144 Z"
    neck = "M76,84 Q76,70 92,70 Q113,78 134,70 Q150,70 150,84 Q150,102 134,102 Q113,108 92,102 Q76,102 76,84 Z"
    out = [
        _piece([
            light.cast(30, 36, 158, 212, 4, 4), _rect(34, 40, 158, 212, "#f4f1ea", 3, LW_DETAIL),
            *light.face(30, 36, 158, 212, paint, 4, 3), light.wash_rect(30, 36, 14, 212, "tube"),
            *light.raised(52, 54, 122, 136, "#fbf9f4", 4, 2),
            _line("M100,160 L100,172 M107,160 L107,172 M114,160 L114,172 M121,160 L121,172 M128,144 L129,155 M135,143 L136,154 M143,142 L144,153", 3, stroke=RED),
            _path(tails, RED, LW_DETAIL), light.wash(tails, "sheen"),
            _line("M98,116 L119,116 M98,130 L120,130 M99,144 L120,144 M125,114 L142,113 M126,128 L143,127", 4.5, stroke="#f4f1ea"),
            _path(neck, RED, LW_DETAIL), light.wash(neck, "sheen"),
            _line("M90,72 Q86,86 90,101 M102,75 Q98,90 102,104 M124,75 Q128,90 124,104 M136,72 Q140,86 136,101", 4.5, stroke="#f4f1ea"),
            _line("M56,206 L170,206 M56,220 L170,220 M56,234 L136,234", 4, ' stroke-opacity=".8"', WHITE),
        ])
        for _ in range(books)
    ]  # fmt: skip
    for i in range(balls):
        cx, cy, r = ((284, 112, 74), (116, 290, 64), (276, 284, 72))[i % 3]
        step = i // 3 * 20
        color = _tint(fill.base, 0.1 + 0.25 * i) if fill.pattern == "solid" else RAINBOW[i]
        out.append(_yarn_ball(cx + step, cy - step, r, color))
    for i in range(needles):
        x0, y0, x1, y1 = (206, 42, 366, 226) if i % 2 == 0 else (358, 42, 202, 226)
        d = f"M{x0},{y0} L{x1},{y1}"
        out.append(_piece([
            f'<g transform="translate(4 6)" opacity=".22">{_line(d, 9, stroke=light.DARK)}</g>',
            _line(d, 11), _line(d, 8, stroke=WOOD), _line(d, 2, ' stroke-opacity=".7" transform="translate(-1 -1.6)"', WHITE),
            *light.ball(x0, y0, 12, RED),
        ]))  # fmt: skip
    return out


def _pencil(x: float, y: float, w: float, h: float, color: str) -> str:
    """A sharpened pencil in its six-sided barrel: a lit edge, its color, a dark edge."""
    neck, mid = y + w * 1.9, x + w / 2
    return _piece([
        _rect(x, neck, w, h - w * 1.9, color, 1, 1),
        _path(f"M{x:.1f},{neck:.1f} L{mid:.1f},{y:.1f} L{x + w:.1f},{neck:.1f} Z", WOOD, 0.8),
        _path(f"M{x + w * 0.32:.1f},{y + w * 0.68:.1f} L{mid:.1f},{y:.1f} L{x + w * 0.68:.1f},{y + w * 0.68:.1f} Z", color, 0.6),
        light.wash_rect(x, neck, w, h - w * 1.9, "tube"),
    ])  # fmt: skip


def coloring(paint: str, fill: Fill, pencils: int, sharpeners: int, books: int) -> list[str]:
    """An open tin of pencils, and a coloring book and a sharpener before it."""
    out = [
        *light.face(30, 38, 340, 206, paint, 12, 3),
        _rect(42, 50, 316, 174, _tint(fill.base, 0.7), 6, LW_DETAIL),
        light.wash_rect(42, 50, 316, 26, "fade", 6),
        light.wash_rect(31, 230, 338, 13, "fade", 5),
    ]
    pw = 306 / max(pencils, 1)
    out += [
        _pencil(47 + i * pw, 58, pw - 1, 160, RAINBOW[i % len(RAINBOW)]) for i in range(pencils)
    ]
    for _ in range(books):
        page = "M58,346 L58,266 L240,266 L240,346 Z"
        out.append(_piece([
            light.cast(36, 256, 214, 98, 4, 4), _rect(40, 259, 214, 97, "#e6e2d8", 3, LW_DETAIL),
            *light.face(36, 254, 214, 98, paint, 4), light.wash_rect(36, 254, 12, 98, "tube"),
            _path(page, WHITE, LW_DETAIL), _star(150, 308, 34, "none", 2.2), _line("M88,272 L88,275 M70,290 L73,290 M103,290 L106,290 M88,305 L88,308", 2),
            _ell(88, 290, 11, 11, "#f2c94c", 2), _line("M206,336 Q214,312 224,336 M78,334 Q96,318 112,334", 2),
            light.wash(page, "sheen"),
        ]))  # fmt: skip
    for _ in range(sharpeners):
        wedge = "M276,286 L352,278 L352,336 L276,328 Z"
        out.append(_piece([
            light.wash_ell(318, 338, 48, 7, "spot"), _path(wedge, STEEL), light.wash(wedge, "sheen"),
            *light.raised(290, 292, 46, 20, _tint(STEEL, 0.6), 2, 2), *light.ball(314, 302, 5, BLACK),
            _line("M284,320 L284,326 M294,321 L294,327 M304,322 L304,328 M324,324 L324,330 M334,325 L334,331", 2),
        ]))  # fmt: skip
    return out
