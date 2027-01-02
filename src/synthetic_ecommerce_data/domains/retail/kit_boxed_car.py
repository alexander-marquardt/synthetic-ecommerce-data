"""A folding car boot organizer and a felt glove box organizer (gen#1195). See
:mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_boxed_parts as parts
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

LINING = "#4a4e55"
STITCH = ' stroke-dasharray="6 4" stroke-opacity=".7"'


def boot_organizer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """The organizer unfolded: an open fabric box with two dividers, so three compartments, a
    carrying strap, and the creases it folds flat by."""
    # the open top: back edge, front edge, and how far the back stands to the right
    fx0, fx1, fy = 30.0, 322.0, 200.0
    bx0, bx1, by = 78.0, 370.0, 104.0
    foot, side_foot = 346.0, 264.0
    front = parts.poly((fx0, fy), (fx1, fy), (fx1 - 2, foot), (fx0 + 6, foot))
    side = parts.poly((fx1, fy), (bx1, by), (bx1 - 2, side_foot), (fx1 - 2, foot))
    mouth = parts.poly((fx0, fy), (bx0, by), (bx1, by), (fx1, fy))
    trim = _shade(paint, 0.42)
    thread = _tint(paint, 0.6) if parts.is_dark(paint) else _shade(paint, 0.45)
    out = [*parts.stage(350, 160), _path(mouth, _shade(LINING, 0.25), 2.4)]
    for i in range(3):
        # each compartment: its back wall and its left wall, lit and shaded
        a, b = i / 3, (i + 1) / 3
        fa = fx0 + (fx1 - fx0) * a
        ba, bb = bx0 + (bx1 - bx0) * a, bx0 + (bx1 - bx0) * b
        back = parts.poly((ba, by), (bb, by), (bb, fy), (ba, fy))
        wall = parts.poly((fa, fy), (ba, by), (ba, fy))
        out += [
            f'<g class="compartment">{_path(back, _tint(LINING, 0.12), 1.8)}',
            pouch.over(back, "fall"),
            _path(wall, _shade(LINING, 0.3), 1.8),
            _line(f"M{ba + 6:.1f},{by + 9:g} L{bb - 6:.1f},{by + 9:g}", 1.6, STITCH, "#c9ced4"),
            _dim(parts.poly((ba, fy - 30), (bb, fy - 30), (bb, fy), (fa, fy)), 0.3),
            "</g>",
        ]
        if i:
            top = f"M{fa:.1f},{fy:g} L{ba:.1f},{by:g}"
            out += [_line(top, 11), _line(top, 7, "", paint), _highlight(top, 1.8, 0.5)]
    rim = f"M{fx0},{fy} L{bx0},{by} L{bx1},{by} L{fx1},{fy}"
    grip = "M104,214 C104,268 248,268 248,214"
    out += [
        _line(rim, 13),
        _line(rim, 9, "", trim),
        _highlight(f"M{bx0 + 4},{by - 2} L{bx1 - 6},{by - 2}", 2, 0.5),
        _path(side, _shade(paint, 0.24), 2.8),
        pouch.over(side, "fall"),
        _line(f"M{(fx1 + bx1) / 2},{(fy + by) / 2} L{(fx1 + bx1) / 2 - 2},{(foot + side_foot) / 2}", 2.4, ' stroke-opacity=".6"'),
        _line(f"M{(fx1 + bx1) / 2 + 4},{(fy + by) / 2 + 6} L{(fx1 + bx1) / 2 + 2},{(foot + side_foot) / 2 - 6}", 1.4, ' stroke-opacity=".3"', "#ffffff"),
        *pouch.cloth(front, paint, 3.0),
        _line(f"M{fx0 + 9},{fy + 12} L{fx1 - 9},{fy + 12} M{fx0 + 13},{foot - 9} L{fx1 - 9},{foot - 9}", 1.8, STITCH, thread),
        *[_line(f"M{fx0 + (fx1 - fx0) * k / 3:.1f},{fy + 4} L{fx0 + (fx1 - fx0) * k / 3 + 1:.1f},{foot - 3}", 1.8, STITCH, thread) for k in (1, 2)],
        _line(f"M{fx0},{fy} L{fx1},{fy} L{bx1},{by}", 13),
        _line(f"M{fx0},{fy} L{fx1},{fy} L{bx1},{by}", 9, "", trim),
        _highlight(f"M{fx0 + 4},{fy - 2} L{fx1 - 4},{fy - 2}", 2, 0.55),
        *pouch.strap(grip, trim, 13),
        *[p for x in (104, 248) for p in pouch.cloth(pouch.box(x - 11, 208, x + 11, 232, 3), trim, 1.8)],
        _highlight(f"M{fx0 + 9},{fy + 24} L{fx0 + 14},{foot - 20}", 4, 0.4),
    ]  # fmt: skip
    if label:
        ink = parts.DARK
        out += [
            _dim(pouch.box(99, 284, 257, 330, 6), 0.25),
            _path(pouch.box(96, 280, 254, 326, 6), "#fbf8f0", 2.0),
            _line(pouch.box(101, 285, 249, 321, 4), 1.2, ' stroke-dasharray="4 3" stroke-opacity=".6"'),
            *parts.words(label, 175, 284, 136, 38, ink, 1),
        ]  # fmt: skip
    return out


def _handbook() -> list[str]:
    """A car's handbook standing on end, 104 wide, a car on its cover."""
    car = "M-34,10 Q-34,-2 -22,-4 L-12,-18 Q-10,-21 -4,-21 L12,-21 Q18,-21 21,-17 L30,-4 Q38,-2 38,8 L38,12 L-34,12 Z"
    return [
        _path(pouch.box(-50, -136, 56, 40, 3), "#f4f1e8", 1.8),
        _line("M53,-132 L53,36 M50,-132 L50,36", 1, ' stroke-opacity=".5"'),
        *pouch.cloth(pouch.box(-56, -138, 48, 40, 4), "#2f5f9e", 2.2),
        parts.at(-5, -76, [
            *parts.rounded(car, "#f4f7fa", 1.8),
            _path("M-10,-4 L-4,-15 L4,-15 L4,-4 Z M9,-4 L9,-15 L13,-15 L20,-4 Z", "#7fa6cf", 1.2),
            *[p for x in (-17, 21) for p in (_path(parts.oval(x, 12, 8, 8), "#2b3036", 1.4), _path(parts.oval(x, 12, 3.4, 3.4), "#d5dade", 1))],
        ], 1.06),
        _line("M-40,-120 L30,-120 M-28,-110 L18,-110", 3, "", "#ffffff"),
    ]  # fmt: skip


def felt_organizer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A felt caddy of three slots, holding what a glove box holds: the car's handbook, papers,
    a pen and a pair of sunglasses."""
    front = "M34,214 L366,214 L358,336 Q356,354 338,354 L62,354 Q44,354 42,336 Z"
    back = "M46,132 L354,132 L366,222 L34,222 Z"
    pocket = "M56,262 L212,262 L210,340 L62,340 Z"
    small = "M226,262 L346,262 L340,340 L228,340 Z"
    pale, deep = _tint(paint, 0.24), _shade(paint, 0.2)
    glasses = "M-54,-8 Q-52,-22 -30,-22 Q-8,-22 -6,-8 Q-8,18 -30,18 Q-52,18 -54,-8 Z M6,-8 Q8,-22 30,-22 Q52,-22 54,-8 Q52,18 30,18 Q8,18 6,-8 Z"
    return [
        *parts.stage(356, 160),
        *pouch.cloth(back, _shade(paint, 0.12), 2.8),
        parts.specks("felt back", 260, (200, 176, 145, 38), 3.2, 1.1, pale),
        _dim(parts.poly((44, 150), (356, 150), (366, 222), (34, 222)), 0.32),
        # what stands in the slots
        parts.at(112, 176, _handbook()),
        *[p for x, y, turn in ((236, 178, 6), (222, 184, -2)) for p in [parts.at(x, y, [*pouch.cloth(pouch.box(-38, -112, 38, 40, 2), "#fdfcf7", 1.8), _line("M-28,-98 L20,-98 M-28,-86 L28,-86 M-28,-74 L28,-74 M-28,-62 L12,-62", 2, ' stroke-opacity=".45"')], 1.0, turn)]],
        parts.at(300, 176, [*parts.shaded(pouch.box(-6, -112, 6, 40, 5), "#c8312e", 1.8), _path("M6,-104 L12,-104 L11,-62 L7,-62 Z", "#d5dade", 1.4)], 1.0, 4),
        # the front wall and its two pockets
        *pouch.cloth(front, paint, 3.0),
        parts.specks("felt light", 700, (200, 284, 154, 64), 3.2, 1.1, pale),
        parts.specks("felt dark", 600, (200, 284, 154, 64), 3.2, 1.1, deep),
        _line("M40,224 L360,224", 1.8, STITCH, _tint(paint, 0.65)),
        _highlight("M44,218 L352,218", 2.4, 0.5),
        parts.at(284, 250, [_path(glasses, "#2b3036", 2.0), _line("M-7,-12 Q0,-17 7,-12", 4), _lit("M-46,-8 Q-44,-16 -30,-16 L-42,8 Z M14,-8 Q16,-16 30,-16 L18,8 Z", 0.5)], 0.94),
        *pouch.patch(pocket, _tint(paint, 0.08), 4),
        *pouch.patch(small, _tint(paint, 0.08), 4),
        parts.specks("pocket light", 260, (134, 301, 70, 34), 3.2, 1.1, pale),
        parts.specks("pocket dark", 220, (134, 301, 70, 34), 3.2, 1.1, deep),
        parts.specks("small light", 190, (286, 301, 52, 34), 3.2, 1.1, pale),
        parts.specks("small dark", 160, (286, 301, 52, 34), 3.2, 1.1, deep),
        _line("M62,270 L206,270 M232,270 L338,270", 1.8, STITCH, _tint(paint, 0.65)),
        _line("M64,268 L68,334 L204,334 L206,268 M232,268 L234,334 L334,334 L339,268", 1.6, STITCH, _tint(paint, 0.65)),
    ]  # fmt: skip


DRAWINGS = {"boot organizer": boot_organizer, "glove box organizer": felt_organizer}
