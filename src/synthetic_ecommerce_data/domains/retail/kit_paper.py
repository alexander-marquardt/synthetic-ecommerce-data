"""Household paper goods for the retail drawing kit (gen#962): toilet paper, paper towels, tissues.

=================  ===========================================  ================================
shape              draws                                        params
=================  ===========================================  ================================
toilet_roll        an upright roll of toilet paper: its top     roll_size (regular, double,
                   face with the card core and the plies at     mega), ply (2-ply, 3-ply,
                   its edge, and a sheet hanging down the       4-ply), finish (quilted draws
                   front                                        quilting, recycled a leaf mark)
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
"""

from __future__ import annotations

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
TOILET_SIZES = {"regular": (62, 120), "double": (76, 128), "mega": (92, 136)}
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


def _quilting(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """Quilted sheets: a lattice of short diagonal stitches over the face of the roll."""
    out = []
    for y in range(int(y0) + 14, int(y1) - 8, 22):
        for x in range(int(x0) + 12, int(x1) - 12, 22):
            out.append(_line(f"M{x},{y} L{x + 10},{y + 10} M{x + 10},{y} L{x},{y + 10}", 1.0))
    return out


def _emboss(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """Embossed sheets: a grid of raised dots."""
    return [_ell(x, y, 2.2, 2.2, _shade(PAPER, 0.12), 0)
            for y in range(int(y0) + 12, int(y1) - 6, 16)
            for x in range(int(x0) + 10, int(x1) - 6, 16)]  # fmt: skip


def _top(cx: float, cy: float, rx: float, plies: int, paint: str) -> list[str]:
    """A roll's top face: the paper, the plies as rings at its edge and the card core."""
    out = [_ell(cx, cy, rx, rx * 0.32, paint)]
    out += [_ell(cx, cy, rx - 4 * i, (rx - 4 * i) * 0.32, "none", 1.0) for i in range(1, plies)]
    out += [
        _ell(cx, cy, 20, 7, CARD, LW_DETAIL),
        _ell(cx, cy, 15, 5, _shade(CARD, 0.45), LW_DETAIL),
    ]
    return out


def toilet_roll(paint: str, fill: Fill, label: str | None, roll_size: str = "regular",
                ply: str = "2-ply", finish: str = "ultra soft") -> list[str]:  # fmt: skip
    """An upright roll of toilet paper with a sheet hanging down its front."""
    half, height = TOILET_SIZES[roll_size]
    cx, top = 200, 200 - height // 2 - 10
    x0, x1, bottom = cx - half, cx + half, top + height
    out = [
        _path(f"M{x0},{top} L{x0},{bottom} A{half},{half * 0.32} 0 0 0 {x1},{bottom} "
              f"L{x1},{top} Z", paint),  # fmt: skip
        _line(f"M{x1 - 14},{top + 8} L{x1 - 14},{bottom + 2}", LW_DETAIL),
    ]
    if finish == "quilted":
        out += _quilting(x0, top, x1, bottom)
    out.append(_path(f"M{cx - 30},{bottom + 8} L{cx - 30},{bottom + 66} L{cx + 30},{bottom + 66} "
                     f"L{cx + 30},{bottom + 12}", paint))  # fmt: skip
    tear = ' stroke-dasharray="4 4"'
    out.append(_line(f"M{cx - 30},{bottom + 40} L{cx + 30},{bottom + 40}", 1.0, tear))
    if finish == "recycled":
        out += _leaf(cx, top + height // 2 + 4)
    out += _top(cx, top, half, PLIES[ply], paint)
    out.append(_highlight(f"M{x0 + 12},{top + 14} L{x0 + 12},{bottom - 6}", 5, 0.5))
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
