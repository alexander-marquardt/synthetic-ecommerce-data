"""A screwdriver set in its roll-up pouch and a set of driver bits in its snap-shut case, each with
the pieces its record counts (gen#1197). See :mod:`treat_tool_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail import kit_treat_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

STEEL = "#c9ced4"
CANVAS = "#8b8475"
GRIP = "#2f3237"
FOAM = "#d5d8db"

# --------------------------------------------------------------------------
# The screwdriver roll
# --------------------------------------------------------------------------

#: The drivers of a set whose title states no count: two of each tip.
UNCOUNTED = 4


def _driver(color: str, phillips: bool, tall: float) -> list[str]:
    """A screwdriver standing on its handle's end at the origin, tip up, ``tall`` high."""
    neck = -118
    tip = -tall
    if phillips:
        end = f"M-6,{tip + 20:g} L-2,{tip:g} L2,{tip:g} L6,{tip + 20:g} Z"
        cut = f"M0,{tip + 3:g} L0,{tip + 20:g} M-3.4,{tip + 12:g} L-3.4,{tip + 22:g} M3.4,{tip + 12:g} L3.4,{tip + 22:g}"
    else:
        end = f"M-6,{tip + 24:g} L-9.5,{tip + 11:g} L-8,{tip:g} L8,{tip:g} L9.5,{tip + 11:g} L6,{tip + 24:g} Z"
        cut = f"M-7,{tip + 9:g} L7,{tip + 9:g}"
    shank = pouch.box(-6, tip + 19, 6, neck + 6, 1)
    handle = (
        f"M-9,{neck:g} L9,{neck:g} Q12,{neck + 12:g} 18,{neck + 20:g} Q22,{neck + 30:g} 19,{neck + 44:g} "
        "Q18,-50 21,-30 Q23,-4 12,0 L-12,0 Q-23,-4 -21,-30 Q-18,-50 "
        f"-19,{neck + 44:g} Q-22,{neck + 30:g} -18,{neck + 20:g} Q-12,{neck + 12:g} -9,{neck:g} Z"
    )
    return [
        *parts.shaded(shank, STEEL, 1.6),
        *parts.shaded(end, _shade(STEEL, 0.3), 1.6),
        _line(cut, 1.4),
        *parts.shaded(handle, color, 2.4),
        # the soft grip's dark inlays, ribbed
        *[
            _path(
                f"M{x - 3.6:g},{neck + 38:g} Q{x:g},{neck + 32:g} {x + 3.6:g},{neck + 38:g} L{x + 3.6:g},-20 Q{x:g},-14 {x - 3.6:g},-20 Z",
                GRIP,
                1.2,
            )
            for x in (-11, 0, 11)
        ],
        _highlight(f"M-15,{neck + 30:g} L-15,-24", 2.6, 0.65),
    ]


def driver_roll(paint: str, fill: Fill, label: str | None, count: str = "") -> list[str]:
    """A canvas roll opened flat: slotted drivers on the left, Phillips on the right, longest in
    the middle, each held by the band across their handles."""
    n = int(count or UNCOUNTED)
    cloth = pouch.box(34, 40, 366, 352, 12)
    band = "M34,272 L366,272 L366,322 L34,322 Z"
    pitch = 312 / n
    size = min(1.5, pitch / 44)
    heights = [1 - 0.09 * abs(i - (n - 1) / 2) for i in range(n)]
    foot, tallest = 338, 286 / size
    out = [
        *parts.stage(356, 160),
        *pouch.strap("M366,206 Q388,214 384,250 L380,296", _shade(CANVAS, 0.3), 9),
        *pouch.cloth(cloth, CANVAS, 3.0),
        _line(pouch.hatch(cloth, 90, 7), 0.9, ' stroke-opacity=".16"'),
        _line(pouch.box(42, 48, 358, 344, 8), 1.6, ' stroke-dasharray="6 4"', _tint(CANVAS, 0.55)),
    ]
    for i, share in enumerate(heights):
        x = 44 + pitch * (i + 0.5)
        shadow = f"M{x - 4 * size:.1f},{foot - 270 * share:.1f} L{x + 14 * size:.1f},{foot - 262 * share:.1f} L{x + 27 * size:.1f},{foot - 100 * size:.1f} L{x + 27 * size:.1f},{foot:g} L{x:.1f},{foot:g} Z"
        out.append(_dim(shadow, 0.2))
        out.append(
            parts.at(x, foot, size, 0, _driver(paint, 2 * i >= n, tallest * share), "driver")
        )
    seams = " ".join(f"M{44 + pitch * i:.1f},275 L{44 + pitch * i:.1f},319" for i in range(n + 1))
    return [
        *out,
        *pouch.patch(band, _shade(CANVAS, 0.12), 5),
        _line(
            "M36,278 L364,278 M36,316 L364,316", 1.5, ' stroke-dasharray="6 4"', _tint(CANVAS, 0.55)
        ),
        _line(seams, 2.2, ' stroke-dasharray="5 3"', _tint(CANVAS, 0.55)),
        # the binding round the edge, the tie buttoned to it
        _line(cloth, 6, "", fill.accent),
        _highlight("M44,43 L356,43", 1.6, 0.5),
    ]


# --------------------------------------------------------------------------
# The bit case
# --------------------------------------------------------------------------

#: The pieces the title counts -> the bits of each of the four tips, the magnetic holders and the
#: extenders its record lists. Any other set is the 32 bits and one holder.
SETS = {"32": (8, 1, 0), "100": (24, 2, 1)}
#: Each row of the case: the mark molded beside it, and its bits' tip, 12 wide, drawn upward.
TIPS = (
    ("SL", "M-3,0 L-5.5,-6 L-5,-15 L5,-15 L5.5,-6 L3,0 Z"),
    ("PH", "M-4,0 L-4,-6 L-1,-16 L1,-16 L4,-6 L4,0 Z"),
    ("TX", "M-4,0 L-4,-13 L-2.6,-15.5 L-1.3,-13 L0,-15.5 L1.3,-13 L2.6,-15.5 L4,-13 L4,0 Z"),
    ("HX", "M-3.6,0 L-3.6,-14 L-2,-15.5 L2,-15.5 L3.6,-14 L3.6,0 Z"),
)


def _bit(tip: str) -> list[str]:
    """A hex-shank driver bit standing in the case, its foot at the origin, 40 tall."""
    shank = "M-6,0 L-6,-19 L-4,-25 L4,-25 L6,-19 L6,0 Z"
    return [
        parts.at(0, -23, 1, 0, parts.shaded(tip, _shade(STEEL, 0.3), 1.2)),
        *parts.shaded(shank, STEEL, 1.4),
        _line("M-2,0 L-2,-19 M2.4,0 L2.4,-19", 0.9, ' stroke-opacity=".6"'),
        _highlight("M-4,-3 L-4,-17", 1.4, 0.9),
    ]


def _holder(length: float) -> list[str]:
    """A magnetic bit holder lying from the origin to the right: hex shank, sleeve and ring."""
    return [
        *parts.shaded(pouch.box(0, -6, length * 0.36, 6, 1.5), _shade(STEEL, 0.1), 1.5),
        *parts.shaded(pouch.box(length * 0.32, -12, length, 12, 4), STEEL, 1.8),
        _path(pouch.box(length * 0.44, -12, length * 0.56, 12, 1), GRIP, 1.2),
        _lit(pouch.box(length * 0.34, -9, length * 0.97, -4, 2), 0.75),
        _dim(pouch.box(length * 0.33, 4, length * 0.99, 11, 2), 0.24),
        _path(parts.ellipse(length, 0, 3, 9), GRIP, 1.2),
    ]


def bit_case(paint: str, fill: Fill, label: str | None, count: str = "") -> list[str]:
    """The case open on its hinge: holders clipped in the lid, four rows of bits in the tray."""
    each, holders, extenders = SETS.get(count, SETS["32"])
    lid = pouch.box(32, 30, 368, 146, 16)
    tray = pouch.box(28, 152, 372, 358, 16)
    well = pouch.box(42, 40, 358, 136, 8)
    bed = pouch.box(40, 162, 360, 344, 8)
    out = [
        *parts.stage(358, 165),
        *pouch.cloth(lid, paint, 3.0),
        _path(well, _shade(paint, 0.3), 1.8),
        _dim("M42,40 L358,40 L358,52 L42,52 Z", 0.28),
        *pouch.cloth(tray, paint, 3.0),
        _path(bed, FOAM, 1.8),
        _dim("M40,164 L360,164 L360,172 L40,172 Z", 0.2),
        *[
            pouch.cloth(pouch.box(x, 142, x + 46, 158, 4), _tint(paint, 0.16), 1.8)[i]
            for x in (74, 280)
            for i in range(3)
        ],
        _highlight("M46,35 L340,35", 2.4, 0.5),
        *pouch.cloth(pouch.box(168, 346, 232, 364, 5), fill.accent, 2.0),
        _highlight("M176,350 L222,350", 2, 0.6),
    ]
    clipped = holders + extenders
    for i in range(clipped):
        y = 88 if clipped == 1 else 58 + 30 * i
        long = i >= holders
        piece = (
            _holder(190 if clipped == 1 else 178)
            if not long
            else [
                *parts.shaded(pouch.box(0, -5, 190, 5, 1.5), STEEL, 1.6),
                *parts.shaded(pouch.box(158, -9, 192, 9, 3), _shade(STEEL, 0.14), 1.6),
            ]
        )
        out.append(parts.at(58, y + 2, 1, 0, piece, "extender" if long else "holder"))
    pitch = 288 / each
    wide = min(1.6, pitch / 12.8)
    for row, (mark, tip) in enumerate(TIPS):
        foot = 204 + 45 * row
        strip = pouch.box(44, foot - 7, 356, foot + 5, 3)
        bit = parts.Stamp(_bit(tip))
        out.append(bit.defs)
        out.append(_word(mark, 54, foot - 24, 18, 11))
        out += [
            bit.at(64 + pitch * (i + 0.5), foot, wide, cls="bit", tall=0.95 / wide)
            for i in range(each)
        ]
        out += [_path(strip, GRIP, 1.4), _lit(pouch.box(46, foot - 6, 354, foot - 3, 2), 0.3)]
    return out


DRAWINGS = {"bit case": bit_case, "driver roll": driver_roll}
