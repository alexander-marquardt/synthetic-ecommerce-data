"""Three lunch boxes (gen#1195): a film's wipe-clean box with a clip lid, an open box with three
compartments, and an insulated cooler with its ice pack. See :mod:`boxed_looks`.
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

FOIL = "#d3d9de"
ICE = "#5aa9dc"


def clip_box(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A closed lunch box, its lid up, held by a clip at each side of the front. The film's emblem
    is printed on the middle of the lid (:data:`film_emblems.PLACES`)."""
    base = pouch.box(34, 84, 366, 350, 44)
    lid = pouch.box(28, 52, 372, 312, 46)
    face = pouch.box(56, 76, 344, 288, 30)
    out = [
        *parts.stage(352, 160),
        *pouch.cloth(base, _shade(paint, 0.2), 3.0),
        _line("M44,322 Q46,338 78,340 L322,340 Q354,338 356,322", 1.6, ' stroke-opacity=".5"'),
        f'<g transform="translate(0 7)">{_dim(lid, 0.26)}</g>',
        *pouch.cloth(lid, paint, 3.0),
        _highlight("M64,60 L336,60", 4, 0.55),
        _line(face, 7, ' stroke-opacity=".16"', "#000000"),
        _path(face, _tint(paint, 0.1), 1.6),
        pouch.over(face, "fall"),
        _highlight("M66,250 L66,112 Q66,86 92,86 L210,86", 3, 0.6),
        _lit("M62,214 L62,110 Q62,82 90,82 L176,82 Z", 0.16),
    ]
    for x in (74, 262):
        clip = pouch.box(x, 292, x + 64, 336, 9)
        out += [
            f'<g class="clip">{_dim(pouch.box(x + 2, 297, x + 66, 341, 9), 0.3)}',
            *pouch.cloth(clip, _tint(paint, 0.55), 2.4),
            _line(f"M{x + 6},304 L{x + 58},304", 2.2, ' stroke-opacity=".6"'),
            _dim(pouch.box(x + 14, 322, x + 50, 330, 4), 0.28),
            _highlight(f"M{x + 9},298 L{x + 54},298", 2, 0.8),
            "</g>",
        ]
    return out


def _well(x0: float, y0: float, x1: float, y1: float, paint: str) -> str:
    """One molded compartment: its walls going down to a paler floor."""
    mouth = pouch.box(x0, y0, x1, y1, 20)
    floor = pouch.box(x0 + 12, y0 + 18, x1 - 12, y1 - 9, 13)
    return "".join(
        [
            f'<g class="compartment">{_path(mouth, _shade(paint, 0.3), 2.0)}',
            _dim(pouch.box(x0 + 1, y0 + 1, x1 - 1, y0 + 16, 12), 0.2),
            _path(floor, _shade(paint, 0.1), 1.2),
            pouch.over(floor, "side"),
            _highlight(f"M{x0 + 18},{y1 - 14} L{x1 - 18},{y1 - 14}", 2.4, 0.4),
            _highlight(f"M{x0 + 5},{y0 + 22} L{x0 + 5},{y1 - 18}", 2.2, 0.4),
            "</g>",
        ]
    )


def compartments(paint: str, fill: Fill, label: str | None) -> list[str]:
    """The box open on its hinge: three empty compartments, a seal round the lid, and the lock
    that shuts it."""
    lid = pouch.box(46, 32, 354, 166, 26)
    inside = pouch.box(68, 50, 332, 148, 14)
    seal = pouch.box(58, 42, 342, 156, 19)
    tray = pouch.box(30, 170, 370, 346, 30)
    skirt = pouch.box(38, 196, 362, 360, 30)
    return [
        *parts.stage(360, 160),
        # the lid, thrown back, its underside up
        *pouch.cloth(lid, paint, 3.0),
        _line(seal, 9, ""),
        _line(seal, 5.6, "", fill.accent),
        _path(inside, _shade(paint, 0.14), 1.8),
        pouch.over(inside, "fall"),
        _highlight("M80,60 L240,60", 3, 0.5),
        _lit("M92,54 L150,54 L96,144 L72,144 L72,92 Z", 0.2),
        # the hinge
        *[
            part
            for x in (92, 256)
            for part in pouch.cloth(pouch.box(x, 156, x + 52, 180, 5), _shade(paint, 0.12), 2.0)
        ],
        *pouch.cloth(skirt, _shade(paint, 0.2), 2.8),
        *pouch.cloth(tray, paint, 3.0),
        _highlight("M58,177 L342,177", 3, 0.6),
        _well(48, 188, 206, 332, paint),
        _well(218, 188, 352, 254, paint),
        _well(218, 266, 352, 332, paint),
        # the lock's two halves: the flap on the lid, the catch on the tray
        *pouch.cloth(pouch.box(168, 26, 232, 48, 6), _tint(fill.accent, 0.1), 2.2),
        _line("M176,40 L224,40", 2, ' stroke-opacity=".6"'),
        *pouch.cloth(pouch.box(166, 340, 234, 362, 6), fill.accent, 2.2),
        _line("M178,351 L222,351", 3, ' stroke-opacity=".6"'),
    ]


def ice_cooler(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An insulated lunch box unzipped: a quilted foil lining, and its ice pack standing in it."""
    lid = "M66,150 L58,58 Q58,36 82,36 L318,36 Q342,36 342,58 L334,150 Z"
    lining = "M80,146 L74,66 Q74,50 90,50 L310,50 Q326,50 326,66 L320,146 Z"
    well = parts.poly((62, 146), (338, 146), (362, 202), (38, 202))
    front = "M36,200 L364,200 L356,334 Q354,354 334,354 L66,354 Q46,354 44,334 Z"
    pack = pouch.box(108, 98, 292, 260, 18)
    flake = " ".join(
        f"M200,170 l{x},{y} M{200 + x * 0.62:.1f},{170 + y * 0.62:.1f} l{a},{b} M{200 + x * 0.62:.1f},{170 + y * 0.62:.1f} l{c},{d}"
        for x, y, a, b, c, d in (
            (0, -40, -10, -10, 10, -10), (0, 40, -10, 10, 10, 10),
            (35, -20, 3, -14, 14, 3), (-35, 20, -3, 14, -14, -3),
            (35, 20, 14, -3, 3, 14), (-35, -20, -14, 3, -3, -14),
        )
    )  # fmt: skip
    return [
        *parts.stage(356, 158),
        *pouch.cloth(lid, paint, 3.0),
        _path(lining, FOIL, 1.8),
        pouch.over(lining, "side"),
        _line(pouch.hatch(lining, 45, 20), 1.3, ' stroke-opacity=".45"', "#6d7880"),
        _line(pouch.hatch(lining, -45, 20), 1.3, ' stroke-opacity=".45"', "#6d7880"),
        _path(well, _shade(FOIL, 0.12), 2.2),
        _dim(parts.poly((62, 146), (338, 146), (345, 164), (55, 164)), 0.22),
        f'<g class="ice">{_dim(pouch.box(116, 106, 304, 262, 18), 0.25)}',
        *pouch.cloth(pack, ICE, 2.6),
        _line(pouch.box(118, 108, 282, 256, 12), 1.6, ' stroke-opacity=".5"', "#ffffff"),
        _line(flake, 5, "", "#ffffff"),
        _lit("M116,206 L116,120 Q116,106 130,106 L186,106 Z", 0.3),
        "</g>",
        _dim(parts.poly((44, 190), (356, 190), (364, 202), (36, 202)), 0.2),
        *pouch.cloth(front, paint, 3.0),
        *pouch.zipped("M40,206 L360,206", 330, 206),
        *pouch.patch(pouch.box(84, 242, 316, 336, 14), paint, 5),
        _line(pouch.box(91, 249, 309, 329, 9), 1.4, ' stroke-dasharray="5 3" stroke-opacity=".6"'),
        _line("M88,262 L312,262", 2.2, ' stroke-opacity=".7"'),
        _highlight("M56,222 L62,324", 3.4, 0.4),
    ]


DRAWINGS = {
    "clip lunch box": clip_box,
    "compartment lunch box": compartments,
    "ice lunch cooler": ice_cooler,
}
