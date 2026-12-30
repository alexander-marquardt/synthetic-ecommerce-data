"""Household paper goods for the retail drawing kit (gen#962): toilet paper, paper towels, tissues.

=================  ===========================================  ================================
shape              draws                                        params
=================  ===========================================  ================================
toilet_roll        an upright roll of soft white paper, its     roll_size (regular, double,
                   top face wound round the card core, its      mega), ply (2-ply, 3-ply,
                   last sheet loose at the right and parting    4-ply), finish (quilted draws
                   into its plies                               quilting, the others embossed
                                                                dimples; recycled adds fibres
                                                                and a leaf mark)
paper_towel_roll   a roll of paper towels lying on its side,    roll_size (regular, double,
                   its end with the card core toward the left,  triple: the roll's girth), sheet
                   and its first sheets unrolled toward the     (full sheet, half sheet: closer
                   viewer, their perforations across them       perforations), finish (embossed
                                                                draws dots, recycled a leaf mark)
tissue_box         a box of facial tissues in the box's color,  box (cube, flat), ply (2-ply,
                   a tissue rising from its oval opening        3-ply)
=================  ===========================================  ================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a roll's ``roll_size`` or a box's ``box`` draws what it states (gen#512). The paper
of a roll is the SKU's color (the rows' white); a tissue box is painted in its color and the
tissue is always white.

THE FILL (gen#1213, slice 2). A tissue box and a roll of towels are drawn large: the box a little
from its left, so its top and side show, lit across its front by ``kit_cleaning._lit``; the roll
laid on its side, lit from above, its sheets unrolled before it. Each stands on a ground shadow
(``class="ground"``), which the fill measure does not count, and paints over half the product area
at every params value (``tests/test_fill_cleaning_1213.py``). An upright towel roll is about twice
as tall as it is wide, so at full height it painted under half; lying down with a sheet pulled out,
as a roll is shown in use, a regular roll paints 59%. The flat tissue box is drawn tall enough
that its four- and twelve-packs, two and three across, still paint 52%.

THE SOFT ROLL (gen#1547, slice 1). A toilet roll is lit from the left by three gradients (round its
body, over its top, across its loose sheet) and its marks follow the roll round, closer together
toward its sides (:func:`_round`). ``tests/test_toilet_paper_1547.py`` holds every size, ply and
finish to a highlight, a shadow and half the product area at every pack sold.
"""

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_cleaning import BASE, _ground, _lit, _side
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label

#: The brown card core of a roll.
CARD = "#b98a5a"
#: The green of a recycled roll's leaf mark.
LEAF = "#5f8f4a"
#: The tissue rising from a box.
TISSUE = "#ffffff"

#: A roll's half width and its height by ``roll_size``: a bigger roll is wider and a little taller.
TOILET_SIZES = {"regular": (62, 124), "double": (76, 140), "mega": (92, 156)}
#: A toilet roll on the page: its axis, its top edge, its half width and its height.
Roll = tuple[int, int, int, int]
#: A toilet roll's top face seen from a little above: the ellipse's height over its width.
TOP_TILT = 0.34
#: The card core's half width.
CORE = 21
#: Where the loose sheet leaves the roll, in degrees round from its front, and how far past the
#: roll's side it reaches.
SHEET_FROM, SHEET_OUT = 34, 10
#: The cool grey that white paper turns in shade, and a fibre in recycled paper.
SHADE, FLECK = "#4a5262", "#8d7a5c"
#: The light on a toilet roll: round its body, over its top face, and across its loose sheet. Bare,
#: not in a ``<defs>``, as ``kit_cleaning._LIT_DEFS``.
_ROLL_DEFS = (
    '<linearGradient id="ppr-round" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#3c4454" stop-opacity=".3"/>'
    '<stop offset=".2" stop-color="#3c4454" stop-opacity=".05"/>'
    '<stop offset=".34" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".5" stop-color="#3c4454" stop-opacity=".05"/>'
    '<stop offset="1" stop-color="#3c4454" stop-opacity=".5"/></linearGradient>'
    '<linearGradient id="ppr-top" x1="0" y1="0" x2="1" y2=".6">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".6"/>'
    '<stop offset="1" stop-color="#3c4454" stop-opacity=".12"/></linearGradient>'
    '<linearGradient id="ppr-loose" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#3c4454" stop-opacity=".34"/>'
    '<stop offset=".3" stop-color="#3c4454" stop-opacity=".1"/>'
    '<stop offset=".7" stop-color="#ffffff" stop-opacity=".6"/>'
    '<stop offset="1" stop-color="#3c4454" stop-opacity=".16"/></linearGradient>'
)
#: A towel roll lying down: its girth (the diameter) by ``roll_size``; its length is the sheet's.
TOWEL_SIZES = {"regular": 150, "double": 172, "triple": 194}
#: A towel roll's ends, its axis left to right; the roll lies with its underside on this line.
TOWEL_LEFT, TOWEL_RIGHT, TOWEL_FLOOR = 100, 320, 240
#: A roll's end seen a little from its left: the ellipse's width over its height.
END_TILT = 0.36
#: The light over a roll lying down (lit on top, shaded under it) and over the sheets unrolled
#: before it (in the roll's shadow at the back, lit at the front).
_TOWEL_DEFS = (
    '<linearGradient id="ppr-roll" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".24"/></linearGradient>'
    '<linearGradient id="ppr-sheet" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".22"/>'
    '<stop offset=".4" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity=".35"/></linearGradient>'
)
#: How many plies each ``ply`` draws at a roll's or a tissue's edge.
PLIES = {"2-ply": 2, "3-ply": 3, "4-ply": 4}


def _leaf(cx: float, cy: float) -> list[str]:
    """A small leaf mark: the recycled roll's sign."""
    return [
        _path(f"M{cx - 14},{cy + 10} Q{cx - 12},{cy - 14} {cx + 14},{cy - 12} "
              f"Q{cx + 12},{cy + 12} {cx - 14},{cy + 10} Z", LEAF, LW_DETAIL),  # fmt: skip
        _line(f"M{cx - 12},{cy + 8} L{cx + 8},{cy - 6}", LW_DETAIL),
    ]


def _emboss(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """Embossed sheets: a grid of raised dots."""
    return [_ell(x, y, 2.2, 2.2, _shade(PAPER, 0.12), 0)
            for y in range(int(y0) + 12, int(y1) - 6, 16)
            for x in range(int(x0) + 10, int(x1) - 6, 16)]  # fmt: skip


def _round(theta: float, v: float, roll: Roll) -> tuple[float, float]:
    """Where the point ``theta`` degrees round the roll from its front, ``v`` under its top edge,
    is on the page."""
    cx, top, half, _ = roll
    turn = math.radians(theta)
    return cx + half * math.sin(turn), top + v + half * TOP_TILT * math.cos(turn)


def _marks(cls: str, d: str, width: float, opacity: float, stroke: str = SHADE) -> str:
    """One finish's marks on the paper, all in one path."""
    return (f'<path class="{cls}" d="{d}" fill="none" stroke="{stroke}" stroke-width="{width:g}" '
            f'stroke-linecap="round" stroke-opacity="{opacity:g}"/>')  # fmt: skip


def _dimples(roll: Roll) -> list[str]:
    """Embossed paper: staggered rows of small dents, each shaded above and lit below."""
    dark, light = [], []
    for row, v in enumerate(range(12, roll[3] - 4, 12)):
        for theta in range(-78 + 6 * (row % 2), 79, 12):
            x, y = _round(theta, v, roll)
            wide = 2.6 * math.cos(math.radians(theta)) + 0.3
            arc = f"{x - wide:.1f},{{0:.1f}} q{wide:.1f},{{1}} {2 * wide:.1f},0"
            dark.append("M" + arc.format(y, -3))
            light.append("M" + arc.format(y + 1.6, 3))
    return [
        _marks("dimples", " ".join(dark), 1.3, 0.4),
        _marks("dimples-light", " ".join(light), 1.3, 0.95, "#ffffff"),
    ]


def _quilting(roll: Roll) -> list[str]:
    """Quilted paper: stitched seams crossing round the roll in diamonds, each with a lit edge."""
    height, seams = roll[3], []
    for start in range(-80 - 20 * (height // 20), 81, 20):
        for way in (1, -1):
            points = [
                _round(way * (start + v), v, roll)
                for v in range(0, height + 1, 4)
                if -84 <= start + v <= 84
            ]
            if len(points) > 1:
                seams.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points))
    d = " ".join(seams)
    lit = _marks("quilting-light", d, 1.8, 0.95, "#ffffff")
    return [f'<g transform="translate(1.4 1.8)">{lit}</g>', _marks("quilting", d, 1.5, 0.42)]


def _flecks(roll: Roll) -> list[str]:
    """Recycled paper: short fibres of the old paper left in the sheet."""
    rng = random.Random("recycled")
    d = []
    for _ in range(46):
        x, y = _round(rng.uniform(-76, 76), rng.uniform(6, roll[3] - 6), roll)
        d.append(f"M{x:.1f},{y:.1f} l{rng.uniform(-4, 4):.1f},{rng.uniform(-2.5, 2.5):.1f}")
    return [_marks("flecks", " ".join(d), 1.2, 0.6, FLECK)]


def _top(roll: Roll, plies: int, paint: str) -> list[str]:
    """A roll's top face: the paper wound round the card core, lit from the left, and the hollow
    of the core. The plies part at its edge."""
    cx, cy, half, _ = roll
    out = [
        _ell(cx, cy, half, half * TOP_TILT, paint),
        f'<ellipse class="roll-top" cx="{cx}" cy="{cy}" rx="{half}" ry="{half * TOP_TILT:g}" '
        'fill="url(#ppr-top)"/>',
    ]
    turns = [half - 3 * i for i in range(1, plies)]
    turns += list(range(CORE + 7, half - 3 * plies, 6))
    out += [
        f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * TOP_TILT:.1f}" fill="none" '
        f'stroke="{SHADE}" stroke-width="1" stroke-opacity=".22"/>'
        for r in turns
    ]
    return out + [
        _ell(cx, cy, CORE, CORE * TOP_TILT, CARD, LW_DETAIL),
        _ell(cx, cy + 1, CORE - 4, (CORE - 4) * TOP_TILT, _shade(CARD, 0.55), 0),
        f'<path d="M{cx - CORE + 5},{cy + 2} A{CORE - 4},{(CORE - 4) * TOP_TILT:g} 0 0 0 '
        f'{cx + CORE - 5},{cy + 2}" fill="none" stroke="{_tint(CARD, 0.25)}" stroke-width="2"/>',
    ]


def _loose_sheet(roll: Roll, plies: int, paint: str) -> list[str]:
    """The roll's last sheet, come away at the right: its fold in shade, its torn edge lit, and
    the plies parting at that edge."""
    height = roll[3]
    x0, y0 = _round(SHEET_FROM, 0, roll)
    x1, y1 = roll[0] + roll[2] + SHEET_OUT, y0 - 2
    out = []
    for i in range(plies - 1, -1, -1):  # the innermost ply first, a little longer each time
        x, y = x1 + 3.5 * i, y1 - 2.5 * i
        d = (f"M{x0:.1f},{y0:.1f} Q{(x0 + x) / 2 + 4:.1f},{y0 - 7:.1f} {x:.1f},{y:.1f} "
             f"q-5,{height / 2:g} 1,{height - 4} "
             f"Q{(x0 + x) / 2 + 4:.1f},{y0 + height - 7:.1f} "
             f"{x0:.1f},{y0 + height:.1f} Z")  # fmt: skip
        out.append(_path(d, paint, LW_DETAIL, ' class="ply"'))
    out.append(f'<path class="sheet-light" d="{d}" fill="url(#ppr-loose)"/>')
    # the perforation the sheet tears along
    out.append(_line(f"M{x0 + 6:.1f},{y0 + 2:.1f} v{height - 6}", 1.0, ' stroke-dasharray="4 4"'))
    return out


def toilet_roll(paint: str, fill: Fill, label: str | None, roll_size: str = "regular",
                ply: str = "2-ply", finish: str = "ultra soft") -> list[str]:  # fmt: skip
    """An upright roll of soft paper, lit from the left, its last sheet come loose."""
    half, height = TOILET_SIZES[roll_size]
    cx, top = 200, 200 - height // 2 - 10
    roll = (cx, top, half, height)
    x0, x1, bottom = cx - half, cx + half, top + height
    body = (f"M{x0},{top} L{x0},{bottom} A{half},{half * TOP_TILT:g} 0 0 0 {x1},{bottom} "
            f"L{x1},{top} Z")  # fmt: skip
    foot = bottom + half * TOP_TILT - 3
    out = [
        _ROLL_DEFS,
        f'<ellipse class="ground" cx="{cx + 8}" cy="{foot:g}" rx="{half + 14}" ry="9" '
        'fill="#000000" fill-opacity=".14"/>',
        _path(body, paint),
        f'<path class="roll-light" d="{body}" fill="url(#ppr-round)"/>',
    ]
    if finish == "quilted":
        out += _quilting(roll)
    else:
        out += _dimples(roll)
    if finish == "recycled":
        out += _flecks(roll)
        out += _leaf(cx - half // 4, top + height // 2 + round(half * TOP_TILT))
    out += _loose_sheet(roll, PLIES[ply], paint)
    out += _top(roll, PLIES[ply], paint)
    return _label(out, label)


def paper_towel_roll(paint: str, fill: Fill, label: str | None, roll_size: str = "regular",
                     sheet: str = "full sheet",
                     finish: str = "extra absorbent") -> list[str]:  # fmt: skip
    """A roll of paper towels lying on its side, its first sheets unrolled toward the viewer:
    the perforations across them, closer for a half sheet, and the card core in its left end."""
    ry = TOWEL_SIZES[roll_size] / 2
    rx = ry * END_TILT
    xl, xr, bottom = TOWEL_LEFT, TOWEL_RIGHT, TOWEL_FLOOR
    top, cy = bottom - 2 * ry, bottom - ry
    # the sheets come off the roll's underside and lie flat, widening toward the viewer
    sl, sr = xl - 36, xr + 30
    sheets = f"M{xl},{bottom - 12} L{xr},{bottom - 12} L{sr},{BASE:g} L{sl},{BASE:g} Z"

    def edge(y: float) -> tuple[float, float]:  # the sheets' left and right edge at height y
        t = (y - bottom + 12) / (BASE - bottom + 12)
        return xl + (sl - xl) * t, xr + (sr - xr) * t

    step = 28 if sheet == "half sheet" else 56
    perforations = [y for y in range(int(BASE) - 12, bottom, -step)][:4]
    body = f"M{xl},{top:g} L{xr},{top:g} A{rx:g},{ry:g} 0 0 1 {xr},{bottom} L{xl},{bottom} Z"
    out = [_TOWEL_DEFS, _ground(sl + 8, sr - 8), _path(sheets, paint)]
    if finish == "embossed":
        out += [_ell(x, y, 2.2, 1.6, _shade(PAPER, 0.12), 0)
                for y in range(bottom + 6, int(BASE) - 6, 12)
                for x in range(int(edge(y)[0]) + 12, int(edge(y)[1]) - 8, 16)]  # fmt: skip
    out.append(f'<path class="lit" d="{sheets}" fill="url(#ppr-sheet)"/>')
    out.append(_line(" ".join(f"M{edge(y)[0]:.1f},{y} L{edge(y)[1]:.1f},{y}" for y in perforations),
                     1.2, ' stroke-dasharray="5 4"'))  # fmt: skip
    out.append(_path(body, paint))
    if finish == "embossed":
        out += _emboss(xl + 6, top + 8, xr, bottom)
    out.append(f'<path class="lit" d="{body}" fill="url(#ppr-roll)"/>')
    # the roll's last turn, where the sheets leave it
    out.append(_line(f"M{xl},{bottom - 12} L{xr},{bottom - 12}", 1.0))
    if finish == "recycled":
        out += _leaf((xl + xr) / 2 + 40, cy)
    # its left end: the paper wound round the card core
    out += [
        _ell(xl, cy, rx, ry, _shade(paint, 0.04) if paint.startswith("#") else paint),
        *[_ell(xl, cy, rx * f, ry * f, "none", 0.8) for f in (0.8, 0.6)],
        _ell(xl, cy, 24 * END_TILT + 3, 26, CARD, LW_DETAIL),
        _ell(xl, cy, 16 * END_TILT + 2, 18, _shade(CARD, 0.45), LW_DETAIL),
    ]
    if label:
        out += _panel(xl + 60, cy - 18, 140, 36, label, 22)
    out.append(_highlight(f"M{xl + 20},{top + 12:g} L{xr - 10},{top + 12:g}", 6, 0.6))
    return out


def tissue_box(paint: str, fill: Fill, label: str | None, box: str = "cube",
               ply: str = "2-ply") -> list[str]:  # fmt: skip
    """A box of tissues in the box's color, a little from its left: its front, top and side,
    the oval opening in its top and a tissue rising from it."""
    if box == "cube":
        x0, x1, y0, dx, dy = 60, 276, 132, 56, 60
    else:
        x0, x1, y0, dx, dy = 44, 318, 192, 48, 80
    y1 = BASE
    front = f"M{x0},{y0} L{x1},{y0} L{x1},{y1:g} L{x0},{y1:g} Z"
    out = [
        _ground(x0, x1 + dx - 10),
        _side(f"M{x1},{y0} L{x1 + dx},{y0 - dy} L{x1 + dx},{y1 - dy:g} L{x1},{y1:g} Z", fill),
        _path(f"M{x0},{y0} L{x0 + dx},{y0 - dy} L{x1 + dx},{y0 - dy} L{x1},{y0} Z",
              _tint(fill.base, 0.12) if fill.pattern == "solid" else paint),  # fmt: skip
        _path(front, paint),
        *_lit(front),
    ]
    # the opening, centered in the top face, and the tissue rising from it
    cx, cy = (x0 + x1 + dx) / 2, y0 - dy / 2
    out.append(_ell(cx, cy, (x1 - x0) * 0.3, dy * 0.26, _shade(fill.base, 0.5), LW_DETAIL))
    plies = PLIES[ply]
    tip = cy - 68
    for i in range(plies - 1, -1, -1):
        d = 7 * i
        out.append(_path(
            f"M{cx - 34 + d},{cy} Q{cx - 34 + d},{tip + 34} {cx - 6 + d},{tip} "
            f"Q{cx + 30 + d},{tip + 26} {cx + 34 + d},{cy} Z", TISSUE, LW_DETAIL))  # fmt: skip
    out.append(_highlight(f"M{cx - 24},{cy - 10} Q{cx - 22},{tip + 30} {cx - 8},{tip + 10}", 3,
                          0.0 + 0.5))  # fmt: skip
    if label:
        out += _panel(x0 + 24, y1 - 64, (x1 - x0) * 0.6, 36, label, 22)
    out.append(_highlight(f"M{x0 + 10},{y1 - 12:g} L{x0 + 10},{y0 + 12}", 6, 0.55))
    return out


SHAPES = {
    "toilet_roll": toilet_roll,
    "paper_towel_roll": paper_towel_roll,
    "tissue_box": tissue_box,
}
register(SHAPES)
