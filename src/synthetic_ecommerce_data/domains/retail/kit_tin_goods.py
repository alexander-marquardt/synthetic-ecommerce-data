"""Olive oil, paint, tea, coffee, candles and a softening cream, each in the tin it is sold in
(gen#1195).

================  =====================================================================
look              what is drawn
================  =====================================================================
oil tin           a tall oblong tin with a pouring spout, an olive branch on its front
paint, ...        a lever-lid tin with a wire handle; the label shows the surface it is
                  for, painted in the shade. The 750 ml tin is small and has no handle
tea caddy         a square caddy with a tight lift-off lid
tea gift tin      a round printed tin tied with a ribbon
tea pouch         a resealable stand-up pouch: the record says it is one
coffee tin, ...   a round tin under a press-on lid
travel candle     a shallow tin, open, with its lid leaning on it
tin candle        a deeper tin of wax with its wick
candle refill     a bare block of wax with its wick, in a paper sleeve
softening cream   a low screw-lid tin with a knitted jumper on its lid
================  =====================================================================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_tin_parts import (
    BRASS,
    LIGHTS,
    PAPER,
    STEEL,
    band,
    box,
    gloss,
    hoops,
    leaf,
    lit,
    oval,
    ribs,
    say,
    side,
)

GREY = "#4c545c"
WAX = "#f6ecd2"

# --------------------------------------------------------------------------
# Olive oil
# --------------------------------------------------------------------------


def _branch(x: float, y: float, s: float) -> str:
    """An olive branch hanging from (x, y) with its fruit."""
    parts = [_line("M-52,-34 C-20,-30 18,-10 50,34", 3, "", "#6b5a30")]
    for px, py, dx, dy in (
        (-44, -33, 22, -20), (-34, -31, 12, 30), (-20, -26, 30, -18), (-8, -20, 6, 34), (8, -10, 32, -14),
        (18, -2, 4, 34), (30, 10, 30, -4), (40, 22, 2, 28), (50, 34, 20, 18),
    ):  # fmt: skip
        parts += leaf(px, py, dx, dy, "#7d9a4c")
    for px, py, ink in ((-24, 2, "#6f8a2c"), (0, 14, "#4a3550"), (24, 30, "#6f8a2c"), (-46, -8, "#4a3550")):
        parts += [
            _path(oval(px, py, 10, 13), ink, 1.6),
            _highlight(f"M{px - 4},{py - 6} l0,6", 2.6, 0.8),
        ]
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(parts)}</g>'


def oil_tin(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A tall oblong tin with rolled seams, seen from its corner: its spout, its brand branch."""
    x0, x1, x2, top, foot, rise = 82, 262, 330, 74, 352, 22
    front = box(x0, top, x1 - x0, foot - top)
    flank = f"M{x1},{top} L{x2},{top - rise} L{x2},{foot - rise} L{x1},{foot} Z"
    roof = f"M{x0},{top} L{x0 + x2 - x1},{top - rise} L{x2},{top - rise} L{x1},{top} Z"
    mid = (x0 + x1) / 2
    return [
        LIGHTS,
        _shadow(206, 352, 128),
        *lit(roof, STEEL, "tin-lid"),
        # the spout: its collar, its neck and its red-brown screw cap, in the record's accent
        *lit(oval(150, 63, 23, 7), _shade(STEEL, 0.12), "tin-lid", 1.6),
        *lit(side(150, 15, 4.6, 46, 61), STEEL, "tin-steel", 2),
        *lit(side(150, 19, 5.6, 32, 50), fill.accent, "tin-round", 2),
        _line(" ".join(f"M{150 + dx},{37 + bow} L{150 + dx},{52 + bow}" for dx, bow in ((-14, 1), (-9, 2.6), (-3, 3.6), (3, 3.6), (9, 2.6), (14, 1))), 1.1, ' stroke-opacity=".5"'),
        *lit(oval(150, 32, 19, 5.6), _tint(fill.accent, 0.3), "tin-lid", 2),
        _path(flank, paint),
        _dim(flank, 0.3),
        *lit(front, paint, "tin-flat"),
        # the side's own print: two rules and an upright word
        _line(f"M{x1 + 12},{top + 18} L{x2 - 12},{top + 11} M{x1 + 12},{foot - 26} L{x2 - 12},{foot - 33}", 2, ' stroke-opacity=".8"', fill.accent),
        f'<g transform="translate({(x1 + x2) / 2} {(top + foot - rise) / 2}) matrix(1 -.324 0 1 0 0) rotate(-90)">{_word("ITALIAN", 0, 0, 170, 25, fill.accent)}</g>',
        # the front: a cream panel in a ruled frame
        _path(box(x0 + 14, top + 22, x1 - x0 - 28, foot - top - 46, 10), PAPER, LW_DETAIL),
        _line(box(x0 + 20, top + 28, x1 - x0 - 40, foot - top - 58, 7), 1.6, "", fill.base),
        _branch(mid - 2, top + 88, 1),
        *say([(label or "Olive Oil", 29, INK), ("Extra Virgin", 17, _shade(fill.base, 0.1)), ("Italian", 14, GREY), *([(size, 13, INK)] if size else [])], mid, 236, 134),
        # the rolled seams at the top and the foot
        *lit(box(x0 - 3, top - 4, x1 - x0 + 6, 9, 3), STEEL, "tin-steel", 1.6),
        *lit(box(x0 - 3, foot - 6, x1 - x0 + 6, 9, 3), STEEL, "tin-steel", 1.6),
        _path(f"M{x1 + 3},{top - 4} L{x2 + 3},{top - rise - 4} L{x2 + 3},{top - rise + 5} L{x1 + 3},{top + 5} Z", _shade(STEEL, 0.25), 1.6),
        _path(f"M{x1 + 3},{foot - 6} L{x2 + 3},{foot - rise - 6} L{x2 + 3},{foot - rise + 3} L{x1 + 3},{foot + 3} Z", _shade(STEEL, 0.25), 1.6),
        _highlight(f"M{x0 + 7},{top + 14} L{x0 + 7},{foot - 16}", 5, 0.5),
        _highlight(f"M{x1},{top + 12} L{x1},{foot - 14}", 2.4, 0.6),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Paint
# --------------------------------------------------------------------------


def _wall(paint: str) -> list[str]:
    """A roller laying the shade on a wall."""
    return [
        _path(box(-88, -34, 176, 68), "#aab4ba", 1.4),
        _path("M-88,-34 L28,-34 L28,20 Q20,26 14,20 Q6,12 0,22 Q-8,30 -16,20 L-88,20 Z", paint, 1.4),
        *lit(box(10, -30, 28, 58, 7), paint, "tin-round", 2),
        _line("M24,28 L24,34 L58,34 L58,8", 3.4, "", "#4c545c"),
        *lit(box(51, -18, 14, 32, 5), "#8a5a34", "tin-round", 1.8),
    ]


def _ceiling(paint: str) -> list[str]:
    """A room seen up into its painted ceiling, a lamp hanging from it."""
    return [
        _path(box(-88, -34, 176, 68), "#aab4ba", 1.4),
        _path("M-88,-34 L88,-34 L52,2 L-52,2 Z", paint, 1.6),
        _line("M-52,2 L-52,34 M52,2 L52,34", 1.6, ' stroke-opacity=".6"'),
        _line("M0,-18 L0,8", 2),
        *lit("M-16,22 L-9,8 L9,8 L16,22 Z", BRASS, "tin-flat", 1.6),
    ]


def _planks(paint: str, shine: float) -> list[str]:
    """Boards of wood painted in the shade over their bare end, as glossy as ``shine``."""
    out = [_path(box(-88, -34, 176, 68), "#b9824a", 1.4)]
    out.append(_line("M40,-24 q20,6 48,0 M44,-6 q18,-6 44,0 M42,12 q22,6 46,0 M46,26 q18,-4 42,0 M66,-15 q10,-4 22,0 M62,4 q12,4 26,0", 1.4, ' stroke-opacity=".7"', "#7a4e22"))
    out.append(_path("M-88,-34 L34,-34 Q46,-26 36,-18 Q48,-8 38,0 Q50,10 38,18 Q46,28 36,34 L-88,34 Z", paint, 1.4))
    out.append(_line("M-88,-11.5 L88,-11.5 M-88,11.5 L88,11.5", 1.6, ' stroke-opacity=".55"'))
    out.append(_highlight("M-76,-26 L8,-26 M-76,-3 L-20,-3 M-76,20 L8,20", 7, shine))
    return out


def _bricks(paint: str) -> list[str]:
    """An outside wall, painted from the left."""
    rows = " ".join(
        f"M-88,{y} L88,{y} " + " ".join(f"M{x},{y} L{x},{y + 17}" for x in range(-76 + (22 if k % 2 else 0), 88, 44))
        for k, y in enumerate((-34, -17, 0, 17))
    )
    return [
        _path(box(-88, -34, 176, 68), "#b5623c", 1.4),
        _path("M-88,-34 L30,-34 L22,-17 L40,-17 L36,0 L18,0 L22,17 L42,17 L34,34 L-88,34 Z", paint, 1.4),
        _line(rows, 1.6, ' stroke-opacity=".5"'),
    ]


#: look -> (the surface on its label, the name, the words under it, the tin's half width, height).
PAINTS: dict[str, tuple[Callable[[str], list[str]], str, str, int, int]] = {
    "paint, wall emulsion": (_wall, "Matt Emulsion", "Soft White", 134, 236),
    "paint, matt emulsion": (_wall, "Matt Emulsion", "White", 128, 222),
    "paint, ceiling": (_ceiling, "Ceiling Paint", "Cool White", 140, 250),
    "paint, gloss": (functools.partial(_planks, shine=0.95), "Gloss Paint", "Warm White", 122, 226),
    "paint, top coat": (functools.partial(_planks, shine=0.95), "Top Coat", "White Gloss", 124, 212),
    "paint, satin wood": (functools.partial(_planks, shine=0.4), "Satin Wood", "Cream", 126, 218),
    "paint, masonry": (_bricks, "Masonry", "for outside walls", 134, 236),
}


def paint_tin(own: str, paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A lever-lid paint tin: the lid pressed into its ring, two ears, and the wire handle hanging
    down its front edge. The label's band is the record's accent."""
    surface, name, shade, half, tall = PAINTS[own]
    cx, ry, foot = 200, round(half * 0.17, 1), 334
    top = foot - tall
    trim = fill.accent
    pale = _tint(trim, 0.86)
    mid = (top + foot) / 2 + ry
    ear = top + tall * 0.24
    crest = top - ry - min(46, top - ry - 38)  # the grip keeps clear of the sheet's edge
    wire = f"M{cx - half - 3},{ear} C{cx - half - 22},{crest + 20:g} {cx - half * 0.55:g},{crest:g} {cx},{crest:g} C{cx + half * 0.55:g},{crest:g} {cx + half + 22},{crest + 20:g} {cx + half + 3},{ear}"
    handle = [_line(wire, 6.4), _line(wire, 3.4, "", _tint(STEEL, 0.2)), *lit(box(cx - 30, crest - 8, 60, 15, 7), trim, "tin-flat", 2)]
    ears = [e for x in (cx - half - 1, cx + half + 1) for e in (*lit(oval(x, ear, 8, 11), STEEL, "tin-lid", 2), _path(oval(x, ear, 2.6, 3.6), _shade(STEEL, 0.5), 1))]
    small = size == "750ml"
    return [
        LIGHTS,
        _shadow(cx, foot + ry - 3, half),
        *([] if small else handle),
        *lit(side(cx, half, ry, top, foot), STEEL, "tin-steel"),
        _path(band(cx, half, ry, top + 15, foot - 13), pale, LW_DETAIL),
        _path(band(cx, half, ry, top + 15, top + 38), trim, 1.4),
        _path(band(cx, half, ry, foot - 36, foot - 13), trim, 1.4),
        f'<g transform="translate({cx} {mid - 38:g})">{"".join(surface(paint))}</g>',
        *say([(name, 27, INK), (shade, 17, GREY)], cx, mid + 6, half * 1.5),
        *([_word(size, cx, foot - 25 + ry, 80, 17, PAPER)] if size else []),
        f'<path d="{band(cx, half, ry, top + 15, foot - 13)}" fill="url(#tin-round)"/>',
        *ribs(cx, half, ry, (top + 8, foot - 6)),
        # the ring, the groove and the lid pressed into it, with the shade dabbed on the lid
        *lit(oval(cx, top, half, ry), STEEL, "tin-lid"),
        *lit(oval(cx, top + 1, half * 0.87, ry * 0.86), _shade(STEEL, 0.35), "tin-lid", 1.6),
        *lit(oval(cx, top - 1, half * 0.79, ry * 0.76), _tint(STEEL, 0.15), "tin-lid", 1.8),
        _line(oval(cx, top, half * 0.66, ry * 0.6), 1.2, ' stroke-opacity=".45"'),
        *lit(oval(cx, top, half * 0.32, ry * 0.36), paint, "tin-flat", 1.4),
        *([] if small else ears),
        *gloss(cx, half, top + 62, foot - 40),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Tea and coffee
# --------------------------------------------------------------------------


def _sprig(x: float, y: float, s: float, color: str) -> str:
    """Two leaves and a bud, as tea is picked."""
    parts = [
        _line("M0,34 Q-3,10 0,-6", 3, "", _shade(color, 0.3)),
        *leaf(0, 20, -44, -26, color),
        *leaf(0, 14, 44, -30, _shade(color, 0.12)),
        *leaf(0, 2, 3, -42, _tint(color, 0.2)),
    ]
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(parts)}</g>'


def tea_caddy(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A square caddy seen from its corner, with a tight lift-off lid and a label framed in gold."""
    gold, x0, x1, x2, rise = fill.accent, 76, 262, 334, 20
    top, seam, foot = 60, 118, 352
    front, flank = box(x0, seam, x1 - x0, foot - seam), f"M{x1},{seam} L{x2},{seam - rise} L{x2},{foot - rise} L{x1},{foot} Z"
    lid = f"M{x0 - 4},{top + 8} Q{x0 - 4},{top} {x0 + 6},{top} L{x1 + 3},{top} L{x1 + 3},{seam} L{x0 - 4},{seam} Z"
    lid_side = f"M{x1 + 3},{top} L{x2 + 4},{top - rise} L{x2 + 4},{seam - rise} L{x1 + 3},{seam} Z"
    roof = f"M{x0 + 2},{top} L{x0 + 74},{top - rise} L{x2 + 4},{top - rise} L{x1 + 3},{top} Z"
    mid = (x0 + x1) / 2
    return [
        LIGHTS,
        _shadow(206, 352, 132),
        _path(flank, paint),
        _dim(flank, 0.3),
        *lit(front, paint, "tin-flat"),
        *lit(roof, _tint(fill.base, 0.24), "tin-lid"),
        _path(lid_side, paint),
        _dim(lid_side, 0.24),
        *lit(lid, paint, "tin-flat"),
        _line(f"M{x0 - 4},{seam - 9} L{x1 + 3},{seam - 9} L{x2 + 4},{seam - rise - 9}", 3, "", gold),
        _dim(f"M{x0},{seam} L{x1},{seam} L{x2},{seam - rise} L{x2},{seam - rise + 7} L{x1},{seam + 7} L{x0},{seam + 7} Z", 0.35),
        _line(f"M{x1 + 12},{seam + 26} L{x2 - 10},{seam + 6} L{x2 - 10},{foot - 36} L{x1 + 12},{foot - 16} Z", 2, "", gold),
        f'<g transform="translate(298 224) matrix(1 -.278 0 1 0 0)">{_sprig(0, 0, 0.6, gold)}</g>',
        _path(box(x0 + 20, seam + 22, x1 - x0 - 40, foot - seam - 42, 8), PAPER, 2.4, "", gold),
        _line(box(x0 + 26, seam + 28, x1 - x0 - 52, foot - seam - 54, 5), 1.2, "", gold),
        _sprig(mid, 192, 0.92, "#4f8a45"),
        *say([(label or "Tea", 34, INK), ("Assam", 20, _shade(gold, 0.35)), ("loose leaf", 13, GREY), *([(size, 13, INK)] if size else [])], mid, 232, 130),
        _highlight(f"M{x0 + 6},{seam + 18} L{x0 + 6},{foot - 14}", 4, 0.55),
        _highlight(f"M{x0 + 6},{top + 10} L{x0 + 6},{seam - 16} M{x0 + 14},{top + 6} L{x1 - 40},{top + 6}", 3, 0.6),
    ]  # fmt: skip


def _jasmine(x: float, y: float, s: float) -> str:
    petals = "".join(
        f'<g transform="rotate({a})">' + _path("M0,-3 Q11,-14 0,-27 Q-11,-14 0,-3 Z", "#ffffff", 1.4) + "</g>"
        for a in range(0, 360, 72)
    )
    return f'<g transform="translate({x} {y}) scale({s})">{petals}{_path(oval(0, 0, 5, 5), "#f0c93a", 1.4)}</g>'


def _bow(x: float, y: float, satin: str) -> list[str]:
    """A tied ribbon with its two loops and tails."""
    left = f"M{x},{y} C{x - 24},{y - 34} {x - 62},{y - 30} {x - 56},{y} C{x - 60},{y + 22} {x - 24},{y + 22} {x},{y} Z"
    right = f"M{x},{y} C{x + 24},{y - 34} {x + 62},{y - 30} {x + 56},{y} C{x + 60},{y + 22} {x + 24},{y + 22} {x},{y} Z"
    tails = f"M{x - 4},{y + 4} L{x - 34},{y + 56} L{x - 20},{y + 52} L{x - 12},{y + 62} L{x + 4},{y + 8} L{x + 14},{y + 62} L{x + 22},{y + 52} L{x + 36},{y + 56} L{x + 6},{y + 4} Z"
    return [
        _path(tails, _shade(satin, 0.14), LW_DETAIL),
        *lit(left, satin, "tin-flat", LW_DETAIL),
        *lit(right, satin, "tin-flat", LW_DETAIL),
        _line(f"M{x - 12},{y - 2} Q{x - 28},{y - 12} {x - 42},{y - 8} M{x + 12},{y - 2} Q{x + 28},{y - 12} {x + 42},{y - 8}", 1.4, ' stroke-opacity=".5"'),
        *lit(box(x - 9, y - 10, 18, 20, 5), satin, "tin-flat", LW_DETAIL),
    ]


def tea_gift_tin(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A round tin printed with jasmine, tied round and over its lid with a ribbon."""
    cx, half, ry, top, seam, foot = 200, 124, 26, 62, 112, 330
    satin = fill.accent
    return [
        LIGHTS,
        _shadow(cx, 352, 126),
        *lit(side(cx, half, ry, seam, foot), paint),
        *[_jasmine(x, y, s) for x, y, s in ((102, 236, 0.62), (302, 232, 0.6), (112, 322, 0.6), (296, 318, 0.62), (150, 338, 0.5), (252, 338, 0.5))],
        *leaf(120, 334, 18, 8, "#7fbf8a"), *leaf(286, 336, -16, 8, "#7fbf8a"), *leaf(98, 256, 6, 26, "#7fbf8a"), *leaf(306, 252, -4, 26, "#7fbf8a"),
        _path(oval(cx, 262, 74, 56), PAPER, 2.2, "", satin),
        *say([(label or "Tea", 32, INK), ("Jasmine Green", 16, _shade(fill.base, 0.1)), ("20 silk pyramid", 11, GREY), ("bags", 11, GREY)], cx, 221, 124),
        f'<path d="{band(cx, half, ry, seam, foot)}" fill="url(#tin-round)" fill-opacity=".45"/>',
        # the lid, its rolled lip, and the ribbon round the seam
        *lit(side(cx, half + 4, ry + 1, top, seam), paint),
        _line(hoops(cx, half + 4, ry + 1, (seam - 7,)), 2, ' stroke-opacity=".5"', "#ffffff"),
        *lit(oval(cx, top, half + 4, ry + 1), _tint(fill.base, 0.16), "tin-lid"),
        _line(oval(cx, top + 1, half - 8, ry - 3), 1.4, ' stroke-opacity=".45"'),
        *lit(f"M{cx - 13},{top - ry - 1} L{cx + 13},{top - ry - 1} L{cx + 17},{top + ry + 1} L{cx - 17},{top + ry + 1} Z", satin, "tin-lid", LW_DETAIL),
        *lit(band(cx, half + 4, ry + 1, 76, 96), satin, "tin-round", LW_DETAIL),
        *_bow(cx, 113, satin),
        *gloss(cx, half, 140, foot - 20),
    ]  # fmt: skip


def tea_pouch(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A resealable stand-up pouch: a crimped top with tear notches, its press seal, a gusset, and
    the red cut leaf in a window."""
    body = "M88,44 L312,44 L312,62 L306,68 L312,74 L318,300 Q322,338 306,350 Q200,366 94,350 Q78,338 82,300 L88,74 L94,68 L88,62 Z"
    crimp = " ".join(f"M{x},46 L{x},64" for x in range(98, 306, 7))
    leafage = "".join(
        _line(f"M{x},{y} l{dx},{dy}", 3.4, "", c)
        for x, y, dx, dy, c in (
            (152, 284, 10, 5, "#5a2413"), (168, 296, 11, -4, "#8a3a1c"), (186, 282, 9, 6, "#a8502e"), (202, 297, 12, -3, "#5a2413"),
            (218, 283, 10, 5, "#8a3a1c"), (236, 294, 10, -5, "#a8502e"), (150, 302, 12, 3, "#a8502e"), (176, 309, 12, 2, "#5a2413"),
            (206, 310, 11, -2, "#8a3a1c"), (230, 306, 12, 3, "#5a2413"), (174, 280, 6, -3, "#8a3a1c"), (230, 281, 9, -3, "#5a2413"),
            (192, 303, 7, -5, "#a8502e"), (160, 291, 5, 6, "#8a3a1c"), (246, 301, 6, -4, "#8a3a1c"), (212, 291, 7, 4, "#a8502e"),
        )
    )  # fmt: skip
    return [
        LIGHTS,
        _shadow(200, 354, 118),
        *lit(body, paint, "tin-round"),
        _line(crimp, 1.4, ' stroke-opacity=".35"'),
        _line("M88,66 L312,66", 1.4, ' stroke-opacity=".5"'),
        # the press seal
        _line("M90,84 L310,84 M90,92 L311,92", 2.2, ' stroke-opacity=".4"', "#000000"),
        _highlight("M90,87.5 L310,87.5", 2.2, 0.6),
        # the creases of the filled pouch and its foot gusset
        _dim("M92,112 Q108,200 96,322 Q86,320 84,300 L90,112 Z", 0.16),
        _dim("M308,112 Q292,200 304,322 Q316,318 316,300 L311,112 Z", 0.2),
        _line("M84,318 Q200,296 316,318", 1.8, ' stroke-opacity=".4"'),
        _path(box(124, 112, 152, 214, 12), fill.accent, LW_DETAIL),
        _path(box(140, 272, 120, 44, 10), "#c96a3e", LW_DETAIL),
        leafage,
        _lit("M146,276 L186,276 L160,312 L146,312 Z", 0.28),
        *_cup(200, 154),
        *say([(label or "Tea", 34, INK), ("Rooibos", 21, _shade(fill.base, 0.05)), ("loose tea", 13, GREY)], 200, 184, 130),
        *([_word(size, 200, 340, 60, 15, PAPER)] if size else []),
        _highlight("M104,106 Q112,200 104,300", 5, 0.4),
    ]  # fmt: skip


def _cup(x: float, y: float) -> list[str]:
    """A cup of red tea on its saucer."""
    return [
        _path(oval(x, y + 17, 34, 6), "#ffffff", 1.6),
        _line(f"M{x + 20},{y - 4} q18,-2 14,9 q-4,9 -18,8", 4),
        _line(f"M{x + 20},{y - 4} q18,-2 14,9 q-4,9 -18,8", 1.8, "", "#ffffff"),
        _path(f"M{x - 24},{y - 8} L{x + 24},{y - 8} Q{x + 22},{y + 16} {x + 8},{y + 17} L{x - 8},{y + 17} Q{x - 22},{y + 16} {x - 24},{y - 8} Z", "#ffffff", 1.8),
        _path(oval(x, y - 8, 24, 6), "#b8461e", 1.8),
        _line(f"M{x - 6},{y - 19} q-5,-5 0,-10 M{x + 5},{y - 19} q-5,-5 0,-10", 1.8, ' stroke-opacity=".5"'),
    ]


def _beans(x: float, y: float, s: float) -> str:
    """A heap of roasted coffee beans."""
    out = []
    for bx, by, a in ((-44, 14, 20), (-18, 18, -24), (10, 17, 14), (38, 15, -18), (-32, -4, -30), (-4, -4, 24), (24, -4, -12), (-16, -22, 10), (10, -21, -28)):
        out.append(
            f'<g transform="translate({bx} {by}) rotate({a})">'
            + _path(oval(0, 0, 16, 10.5), "#6b4226", 1.5)
            + _line("M-14,1 Q-5,-6 0,0 Q6,6 14,-1", 1.8, "", "#2e1a0e")
            + _highlight("M-9,-5 Q-3,-8 4,-7", 2, 0.55)
            + "</g>"
        )
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(out)}</g>'


def coffee(
    kind: str, roast: str, paint: str, fill: Fill, label: str | None, size: str = ""
) -> list[str]:
    """A round tin of ground coffee under a press-on lid: beans over its name."""
    cx, half, ry, top, foot = 200, 116, 23, 58, 332
    trim, cap = fill.accent, _shade(fill.base, 0.35)
    return [
        LIGHTS,
        _shadow(cx, 352, 116),
        *lit(side(cx, half, ry, top + 20, foot), STEEL, "tin-steel"),
        _path(band(cx, half, ry, top + 36, foot - 10), paint, LW_DETAIL),
        _line(hoops(cx, half, ry, (104, 314)), 4, "", trim),
        _path(oval(cx, 171, 78, 40), _tint(trim, 0.6), 2.4, "", trim),
        _beans(cx, 172, 0.98),
        _path(band(cx, half, ry, 192, 280), PAPER, LW_DETAIL),
        *say([(label or "Coffee", 32, INK), (kind, 18, _shade(fill.base, 0.1)), (roast, 13, GREY)], cx, 219, 200),
        *([_word(size, cx, foot - 14, 80, 14, PAPER)] if size else []),
        f'<path d="{band(cx, half, ry, top + 36, foot - 10)}" fill="url(#tin-round)"/>',
        *ribs(cx, half, ry, (foot - 5,)),
        *lit(side(cx, half + 5, ry + 1, top, top + 27), cap),
        _line(hoops(cx, half + 5, ry + 1, (top + 20,)), 1.8, ' stroke-opacity=".5"', "#ffffff"),
        *lit(oval(cx, top, half + 5, ry + 1), _tint(cap, 0.2), "tin-lid"),
        _line(oval(cx, top + 1, half - 10, ry - 4), 1.8, ' stroke-opacity=".5"'),
        *gloss(cx, half, 116, foot - 30),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Candles
# --------------------------------------------------------------------------


def _wick(x: float, y: float, s: float = 1) -> list[str]:
    """A cotton wick, its tip dark, standing in its small ring of softer wax."""
    return [
        f'<path d="{oval(x, y + 1, 13 * s, 5 * s)}" fill="#000000" fill-opacity=".12"/>',
        _line(f"M{x},{y} Q{x - 2 * s:g},{y - 12 * s:g} {x + 2 * s:g},{y - 24 * s:g}", 5.4 * s),
        _line(f"M{x},{y} Q{x - 2 * s:g},{y - 12 * s:g} {x + 2 * s:g},{y - 24 * s:g}", 3 * s, "", "#efe6d0"),
        _line(f"M{x + 1 * s:g},{y - 18 * s:g} L{x + 2 * s:g},{y - 25 * s:g}", 4 * s, "", "#3a3230"),
    ]


def _open_tin(cx: float, half: float, ry: float, top: float, foot: float, paint: str, base: str, wicks: tuple[float, ...]) -> list[str]:
    """A seamless tin of wax: its painted side, its rolled bright lip, the wax below it."""
    return [
        *lit(side(cx, half, ry, top, foot), paint),
        *lit(oval(cx, top, half, ry), STEEL, "tin-lid"),
        _path(oval(cx, top + 2, half - 7, ry - 4), _shade(STEEL, 0.4), 1.6),
        *lit(f"M{cx - half + 8},{top + 5} A{half - 8},{ry - 4} 0 0 0 {cx + half - 8},{top + 5} A{half - 8},{ry - 6} 0 0 0 {cx - half + 8},{top + 5} Z", WAX, "tin-lid", 1.4),
        *(e for dx in wicks for e in _wick(cx + dx, top + 4)),
        _line(hoops(cx, half, ry, (top + 9,)), 1.6, ' stroke-opacity=".35"'),
        _highlight(f"M{cx - half * 0.94:.1f},{top + ry * 0.25:.1f} Q{cx - half * 0.7:.1f},{top + ry * 0.75:.1f} {cx - half * 0.3:.1f},{top + ry * 0.95:.1f}", 2.6, 0.9),
        _line(hoops(cx, half, ry, (foot - 7,)), 1.6, ' stroke-opacity=".35"'),
    ]  # fmt: skip


def _shell(x: float, y: float) -> str:
    """A scallop shell."""
    fan = "M0,20 L-30,-2 Q-34,-16 -20,-18 Q-14,-28 0,-26 Q14,-28 20,-18 Q34,-16 30,-2 Z"
    return (
        f'<g transform="translate({x} {y})">'
        + _path("M-9,14 L9,14 L13,24 L-13,24 Z", "#f7efe0", 1.6)
        + _path(fan, "#fdf8ee", 1.8)
        + _line("M0,18 L0,-24 M-2,18 L-14,-20 M2,18 L14,-20 M-4,16 L-25,-10 M4,16 L25,-10", 1.4, ' stroke-opacity=".6"')
        + "</g>"
    )


def _sage(x: float, y: float) -> str:
    parts = [_line("M-30,14 Q0,4 32,-14", 2, "", "#5c7350")]
    for px, py, dx, dy in ((-22, 11, 6, -24), (-16, 9, 18, 14), (-4, 4, 8, -26), (2, 2, 22, 12), (14, -4, 6, -22), (20, -7, 20, 8), (32, -14, 16, -10)):
        parts += leaf(px, py, dx, dy, "#8aa57c")
    return f'<g transform="translate({x} {y})">{"".join(parts)}</g>'


def travel_candle(motif: str, paint: str, fill: Fill, label: str | None, size: str = "", scent: str = "") -> list[str]:
    """A shallow tin of wax and its wick, with the lid it travels under leaning behind it."""
    cx, half, ry, top, foot = 184, 142, 42, 190, 306
    picture = _shell(0, 0) if motif == "shell" else _sage(0, 0)
    lid = f'<g transform="translate(262 128) rotate(24)">{"".join([*lit(oval(5, 6, 96, 96), _shade(fill.base, 0.3), "tin-flat"), *lit(oval(0, 0, 96, 96), paint, "tin-lid"), _line(oval(0, 0, 82, 82), 1.8, "", _shade(fill.base, 0.4)), _highlight("M-86,-20 Q-76,-66 -30,-84", 4, 0.7)])}{"".join(_word(t, 0, yy, 140, s) for t, yy, s in ((scent or "Scented", -46, 22),))}</g>'
    return [
        LIGHTS,
        _shadow(196, 346, 150),
        lid,
        *_open_tin(cx, half, ry, top, foot, paint, fill.base, (0,)),
        _path(band(cx, half * 0.72, ry * 0.7, 229, 299), PAPER, LW_DETAIL),
        f'<g transform="translate({cx - 62} 293) scale(.82)">{picture}</g>',
        *say([(label or "Candle", 27, INK), (scent, 18, _shade(fill.base, 0.55))], cx + 28, 266, 108),
        *gloss(cx, half, top + 40, foot - 6),
    ]  # fmt: skip


def _oak(x: float, y: float) -> str:
    leafage = "M-34,0 Q-26,-12 -20,-7 Q-16,-20 -6,-12 Q0,-24 10,-12 Q20,-18 22,-6 Q34,-6 34,0 Q34,6 22,6 Q20,18 10,12 Q0,24 -6,12 Q-16,20 -20,7 Q-26,12 -34,0 Z"
    return (
        f'<g transform="translate({x} {y})"><g transform="translate(-14 -4) rotate(-24)">'
        + _path(leafage, "#9a7a34", 1.6)
        + _line("M-42,0 L24,0", 1.8, ' stroke-opacity=".6"')
        + "</g>"
        + _path("M20,2 Q38,2 37,14 Q34,28 27,30 Q18,26 17,12 Z", "#c98f3a", 1.6)
        + _path("M14,8 Q16,-6 28,-6 Q42,-4 41,8 Q28,14 14,8 Z", "#6b4a26", 1.6)
        + _highlight("M23,14 L25,22", 2.4, 0.7)
        + "</g>"
    )


def _cranberries(x: float, y: float) -> str:
    out = [*leaf(-4, -6, -34, -10, "#4b7a45"), *leaf(4, -8, 32, -14, "#5a8a50")]
    for bx, by in ((-16, 6), (14, 4), (0, 18)):
        out += [_path(oval(bx, by, 12, 12), "#b3202e", 1.6), _highlight(f"M{bx - 6},{by - 1} Q{bx - 5},{by - 7} {bx + 1},{by - 7}", 2.4, 0.8)]
    # two cloves
    for bx in (-36, 36):
        out += [_line(f"M{bx},{12} L{bx},{26}", 4, "", "#5a3420"), _path(oval(bx, 8, 5, 5), "#7a4a2a", 1.4)]
    return f'<g transform="translate({x} {y})">{"".join(out)}</g>'


def _mint(x: float, y: float) -> str:
    parts = [
        *leaf(0, 6, -36, -16, "#4fa077"), *leaf(0, 6, 36, -16, "#5db087"), *leaf(0, 4, 0, -34, "#6cc096"),
        _line("M-40,20 q10,-9 20,0 t20,0 t20,0 t20,0", 3.4, "", "#5fa8c0"),
    ]  # fmt: skip
    return f'<g transform="translate({x} {y})">{"".join(parts)}</g>'


#: look -> (what its label pictures, the scent's two rows, its wicks).
SCENTS = {
    "tin candle, amber": (_oak, ("Amber", "and Oak"), (0,)),
    "tin candle, cranberry": (_cranberries, ("Cranberry", "and Clove"), (0,)),
    "tin candle, mint": (_mint, ("Sea Salt", "and Mint"), (0,)),
}


def tin_candle(own: str, paint: str, fill: Fill, label: str | None, size: str = "", scent: str = "") -> list[str]:
    """A deep tin of soy wax seen over its lip, the scent on its label."""
    picture, (first, then), wicks = SCENTS[own]
    cx, half, ry, top, foot = 200, 146, 40, 92, 306
    return [
        LIGHTS,
        _shadow(cx, 344, 146),
        *_open_tin(cx, half, ry, top, foot, paint, fill.base, wicks),
        _path(band(cx, half * 0.74, ry * 0.7, 156, 290), PAPER, LW_DETAIL),
        _line(band(cx, half * 0.69, ry * 0.64, 163, 285), 1.4, "", _shade(fill.base, 0.25)),
        picture(cx, 210),
        *say([(first, 27, INK), (then, 19, INK), ("soy wax candle", 12, GREY)], cx, 237, 178),
        *gloss(cx, half, top + 46, foot - 10),
    ]  # fmt: skip


def candle_refill(paint: str, fill: Fill, label: str | None, size: str = "", scent: str = "") -> list[str]:
    """A refill: a bare block of colored wax that narrows to its foot, to drop into a jar, with
    its wick, in a paper sleeve."""
    cx, half, foot_half, ry, top, foot = 200, 124, 112, 30, 86, 326
    block = f"M{cx - half},{top} A{half},{ry} 0 0 1 {cx + half},{top} L{cx + foot_half},{foot} A{foot_half},27 0 0 1 {cx - foot_half},{foot} Z"
    sleeve = f"M{cx - half + 5},172 A{half - 5},{ry - 1} 0 0 0 {cx + half - 5},172 L{cx + half - 9},280 A{half - 9},{ry - 2} 0 0 1 {cx - half + 9},280 Z"
    return [
        LIGHTS,
        _shadow(cx, 350, 116),
        *lit(block, paint),
        *lit(oval(cx, top, half, ry), _tint(fill.base, 0.28), "tin-lid"),
        _line(oval(cx, top + 2, half - 12, ry - 5), 1.4, ' stroke-opacity=".3"'),
        *_wick(cx, top + 2, 1.3),
        # the bloom of cooled wax
        _highlight(f"M{cx - 96},140 q8,6 20,8 M{cx + 40},318 q20,-2 34,-6 M{cx - 70},330 q12,4 26,5", 3, 0.3),
        *lit(sleeve, PAPER, "tin-round", LW_DETAIL),
        _shell(cx - 68, 247),
        *say([(label or "Candle", 32, INK), ("Refill", 22, _shade(fill.base, 0.3)), (scent, 17, GREY)], cx + 32, 206, 136),
        *gloss(cx, half, top + 40, 166),
        _highlight(f"M{cx - 92},312 L{cx - 91},330", 5, 0.4),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Softening cream
# --------------------------------------------------------------------------


def softening_cream(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A low screw-lid tin of cream for knitwear, seen over its lid, which shows a jumper."""
    cx, half, ry, top, foot = 200, 160, 74, 116, 246
    wool = "#7f9fb8"
    jumper = "M-26,-30 Q0,-20 26,-30 L58,-14 L74,28 L54,34 L42,10 L42,42 L-42,42 L-42,10 L-54,34 L-74,28 L-58,-14 Z"
    knit = " ".join(f"M{x},{y} l4,5 l4,-5" for y in range(-12, 36, 9) for x in range(-38, 34, 9))
    return [
        LIGHTS,
        _shadow(cx, 316, 158),
        *lit(side(cx, half, ry, top, foot), paint, "tin-round"),
        _path(band(cx, half, ry, top + 62, foot - 12), _tint(wool, 0.72), LW_DETAIL),
        _line(" ".join(f"M{cx + dx - 7},{y} l7,8 l7,-8" for dx, y in ((-140, 226), (-124, 240), (-108, 250), (108, 250), (124, 240), (140, 226))), 3, "", wool),
        *say([("Softening Cream", 22, INK), ("for knitwear", 14, GREY)], cx, 256, 200),
        f'<path d="{band(cx, half, ry, top + 62, foot - 12)}" fill="url(#tin-round)"/>',
        # the screw lid, knurled for the hand
        *lit(side(cx, half + 5, ry + 2, top - 6, top + 40), STEEL, "tin-steel"),
        _line(" ".join(f"M{cx + (half + 5) * u:.1f},{top + 6 + (ry + 2) * (1 - u * u) ** 0.5:.1f} l0,28" for u in (k / 24 for k in range(-23, 24))), 1.2, ' stroke-opacity=".35"'),
        *lit(oval(cx, top - 6, half + 5, ry + 2), STEEL, "tin-lid"),
        *lit(oval(cx, top - 5, half - 8, ry - 5), paint, "tin-lid", 1.8),
        f'<g transform="translate({cx} {top - 8}) scale(1.24 .98)">{_path(jumper, wool, 2)}{_line(knit, 1.3, "", _tint(wool, 0.55))}{_line("M-42,35 L42,35 M-26,-30 Q0,-12 26,-30 M-71,20 L-52,26 M71,20 L52,26", 2, "", _shade(wool, 0.35))}</g>',
        _highlight(f"M{cx - half + 2},{top - 18} Q{cx - 116},{top - 62} {cx - 50},{top - 74}", 4, 0.9),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "oil tin": oil_tin,
    **{look: functools.partial(paint_tin, look) for look in PAINTS},
    "tea caddy": tea_caddy,
    "tea gift tin": tea_gift_tin,
    "tea pouch": tea_pouch,
    "coffee tin": functools.partial(coffee, "Colombian", "ground, medium roast"),
    "decaf coffee tin": functools.partial(coffee, "Without the Buzz", "ground, medium roast"),
    "travel candle, sea salt": functools.partial(travel_candle, "shell"),
    "travel candle, herbs": functools.partial(travel_candle, "sage"),
    **{look: functools.partial(tin_candle, look) for look in SCENTS},
    "candle refill": candle_refill,
    "softening cream": softening_cream,
}
