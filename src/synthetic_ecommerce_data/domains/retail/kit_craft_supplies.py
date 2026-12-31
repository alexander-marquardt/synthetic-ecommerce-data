"""Paints, clays, beads, foam, sewing kits and patches for the retail drawing kit (gen#1450).

=============  ================================================  ==============================
shape          draws                                             params
=============  ================================================  ==============================
acrylic_paint  the paint in its ``container``: a tube, a          container (:data:`PAINTS`)
               squeeze bottle or a jar
modeling_clay  the clay by ``clay_type``: a cut block, two        clay_type (:data:`CLAYS`)
               scored bars or a row of sticks
craft_beads    a tray of beads, by ``bead_type`` their shape      bead_type (:data:`BEADS`)
craft_foam     the foam by ``form``: a block, three balls, a      form (:data:`FOAMS`)
               fan of sheets or a cone
sewing_kit     an open kit by ``style``: a zip case, a basket     style (:data:`KITS`)
               or a box of compartments
iron_on_patch  an embroidered patch, by ``design`` its outline    design (:data:`PATCHES`)
=============  ================================================  ==============================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color; the labels, the caps, the thread on the spools and the scissors keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label

LABEL = "#f7f5ef"
CAP = "#33363d"
STEEL = "#c3c7cd"
WOOD = "#d9b77e"
#: The thread on the spools of a sewing kit, which keeps its own colors.
THREADS = ("#c8312e", "#3f6fb5", "#4f8a3a", "#f2c230", "#2d2d33", "#e07b39", "#8e5bb5", "#f4f1ea", "#3aa6a0")


# --------------------------------------------------------------------------
# Acrylic paint
# --------------------------------------------------------------------------


def _swatch(x: float, y: float, w: float, h: float, paint: str) -> list[str]:
    """A white label with a stroke of the paint on it."""
    return [
        _path(_rr(x, y, w, h, 8), LABEL, LW_DETAIL),
        _path(f"M{x + 18},{y + h * 0.62} C{x + w * 0.3},{y + h * 0.2} {x + w * 0.6},{y + h * 0.95} {x + w - 18},{y + h * 0.4} L{x + w - 22},{y + h * 0.66} C{x + w * 0.6},{y + h * 1.1} {x + w * 0.3},{y + h * 0.45} {x + 20},{y + h * 0.84} Z", paint, LW_DETAIL),
    ]  # fmt: skip


def _tube(paint: str, base: str) -> list[str]:
    """A tube standing on its cap, crimped at the top."""
    return [
        *_face("M44,14 L356,14 L320,300 L80,300 Z", paint, LW),
        _path("M44,14 L356,14 L351,54 L49,54 Z", STEEL, LW_DETAIL),
        _line("M60,24 v22 M90,24 v22 M120,24 v22 M150,24 v22 M180,24 v22 M210,24 v22 M240,24 v22 M270,24 v22 M300,24 v22 M330,24 v22", 2.0),
        *_swatch(98, 96, 204, 150, paint),
        *_face(_rr(124, 296, 152, 92, 10), CAP, LW),
        _line("M140,312 v60 M160,312 v60 M180,312 v60 M200,312 v60 M220,312 v60 M240,312 v60 M260,312 v60", 2.0, stroke=_tint(CAP, 0.3)),
        kit._gloss_arc((96, 80), (110, 180), (112, 280), 8, 0.6),
    ]  # fmt: skip


def _bottle(paint: str, base: str) -> list[str]:
    """A squeeze bottle with a flip cap, the paint showing through its sides."""
    return [
        *_face(_rr(148, 12, 104, 70, 14), LABEL, LW),
        _path("M186,12 L200,0 L214,12 Z", LABEL, LW_DETAIL),
        *_face("M70,140 Q70,82 130,82 L270,82 Q330,82 330,140 L330,360 Q330,390 300,390 L100,390 Q70,390 70,360 Z", paint, LW),
        *_swatch(92, 176, 216, 150, paint),
        _line("M70,140 Q200,160 330,140", 3.0, stroke=_shade(base, 0.3)),
        kit._gloss_arc((92, 360), (86, 250), (98, 150), 8, 0.6),
    ]  # fmt: skip


def _jar(paint: str, base: str) -> list[str]:
    """A wide jar with a screw lid in the paint's color."""
    return [
        *_face(_rr(36, 120, 328, 268, 26), paint, LW),
        *_face(_rr(28, 40, 344, 92, 16), _shade(base, 0.12), LW),
        _line("M52,56 v60 M80,56 v60 M108,56 v60 M136,56 v60 M164,56 v60 M192,56 v60 M220,56 v60 M248,56 v60 M276,56 v60 M304,56 v60 M332,56 v60 M356,56 v60", 2.0, stroke=_shade(base, 0.35)),
        *_swatch(70, 176, 260, 160, paint),
        kit._gloss_arc((58, 360), (52, 260), (60, 160), 9, 0.6),
    ]  # fmt: skip


PAINTS = {"tube": _tube, "bottle": _bottle, "jar": _jar}


def acrylic_paint(paint: str, fill: kit.Fill, label: str | None, container: str = "tube") -> list[str]:
    """Acrylic paint in its ``container``."""
    return _label(PAINTS[container](paint, fill.base), label)


# --------------------------------------------------------------------------
# Modeling clay
# --------------------------------------------------------------------------


def _air_dry_clay(paint: str, base: str) -> list[str]:
    """A block with a slice cut off its corner and a wire tool beside it."""
    return [
        *_face(_poly((24, 150), (290, 150), (290, 390), (24, 390)), paint, LW),
        *_face(_poly((24, 150), (110, 64), (376, 64), (290, 150)), _tint(base, 0.25), LW),
        *_face(_poly((290, 150), (376, 64), (376, 304), (290, 390)), _shade(base, 0.2), LW),
        _path("M60,230 C110,200 160,260 210,226 C240,206 262,236 270,250 L262,280 C230,250 200,290 150,282 C110,276 80,262 60,268 Z", _shade(base, 0.12), LW_DETAIL),
        _line("M60,330 Q150,316 250,336", 2.5, stroke=_shade(base, 0.3)),
    ]  # fmt: skip


def _polymer_clay(paint: str, base: str) -> list[str]:
    """Two oven-bake bars, each scored into squares, under a paper band."""
    out: list[str] = []
    for y in (40, 210):
        out += [
            *_face(_rr(20, y, 360, 150, 10), paint, LW),
            _line(f"M110,{y} v150 M200,{y} v150 M290,{y} v150 M20,{y + 75} h360", 3.0, stroke=_shade(base, 0.3)),
        ]
    return [*out, _path(_rr(150, 28, 100, 344, 6), LABEL, LW_DETAIL), *_swatch(158, 160, 84, 80, paint)]


def _oil_based_clay(paint: str, base: str) -> list[str]:
    """A row of five sticks that never dry, the middle one pressed with a thumb print."""
    out: list[str] = []
    for i, x in enumerate((20, 94, 168, 242, 316)):
        out += _face(_rr(x, 30, 64, 350, 18), _shade(base, 0.08 * (i % 2)), LW)
    return [*out, _line("M182,180 q18,-14 36,0 M184,196 q16,-12 32,0 M188,212 q12,-9 24,0", 2.5, stroke=_shade(base, 0.35))]


CLAYS = {"air dry": _air_dry_clay, "polymer": _polymer_clay, "oil-based": _oil_based_clay}


def modeling_clay(paint: str, fill: kit.Fill, label: str | None, clay_type: str = "air dry") -> list[str]:
    """Modeling clay, by ``clay_type``."""
    return _label(CLAYS[clay_type](paint, fill.base), label)


# --------------------------------------------------------------------------
# Craft beads
# --------------------------------------------------------------------------


def _grid(step: float, x0: float = 52, y0: float = 52, x1: float = 350, y1: float = 350) -> list[tuple[float, float]]:
    """The places of the beads in the tray, each row offset by half a step."""
    out, row, y = [], 0, y0
    while y <= y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x <= x1:
            out.append((x, y))
            x += step
        y, row = y + step * 0.87, row + 1
    return out


def _pony(base: str) -> list[str]:
    """Barrel beads, seen side on, each with its hole."""
    return [part for x, y in _grid(48) for part in (_ell(x, y, 22, 18, base, LW_DETAIL), _ell(x, y, 7, 6, _shade(base, 0.5), 1.0))]


def _seed(base: str) -> list[str]:
    """Tiny glass beads, packed close."""
    return [_ell(x, y, 8, 8, base, 1.0) for x, y in _grid(19, 34, 34, 368, 368)]


def _wooden(base: str) -> list[str]:
    """Round beads, each with its hole and a line of grain."""
    return [
        part
        for x, y in _grid(66, 62, 62, 340, 340)
        for part in (_ell(x, y, 31, 31, base, LW_DETAIL), _ell(x, y, 8, 8, _shade(base, 0.5), 1.0),
                     _line(f"M{x - 22},{y + 14} Q{x},{y + 22} {x + 22},{y + 14}", 1.5, stroke=_shade(base, 0.3)))
    ]  # fmt: skip


def _letter(base: str) -> list[str]:
    """Cube beads, each showing a letter."""
    marks = ("M-10,-12 v24 h18", "M-10,-12 h20 M0,-12 v24", "M-10,-12 v24 M10,-12 v24 M-10,0 h20", "M0,-12 v24 M-8,-12 h16 M-8,12 h16")
    out: list[str] = []
    for i, (x, y) in enumerate(_grid(56, 48, 48, 352, 352)):
        out += [_path(_rr(x - 24, y - 24, 48, 48, 6), base, LW_DETAIL),
                _line(_at(marks[i % 4], x, y), 7.0), _line(_at(marks[i % 4], x, y), 3.5, stroke=LABEL)]  # fmt: skip
    return out


def _at(d: str, x: float, y: float) -> str:
    """Path data of short moves and lines, drawn about ``(x, y)``: each ``M`` point is shifted."""
    parts = d.split("M")[1:]
    out = []
    for part in parts:
        head, *rest = part.split(" ", 1)
        dx, dy = (float(v) for v in head.split(","))
        out.append(f"M{x + dx:g},{y + dy:g} {rest[0] if rest else ''}".strip())
    return " ".join(out)


BEADS = {"pony": _pony, "seed": _seed, "wooden": _wooden, "letter": _letter}


def craft_beads(paint: str, fill: kit.Fill, label: str | None, bead_type: str = "pony") -> list[str]:
    """A clear tray of beads, by ``bead_type``."""
    return _label([*_face(_rr(14, 14, 372, 372, 22), _tint(fill.base, 0.82), LW), *BEADS[bead_type](fill.base)], label)


# --------------------------------------------------------------------------
# Craft foam
# --------------------------------------------------------------------------


def _speckle(x0: int, y0: int, x1: int, y1: int, base: str) -> str:
    """The pores of cut foam."""
    d = " ".join(f"M{x},{y} h.1" for y in range(y0, y1, 18) for x in range(x0 + (y % 36), x1, 36))
    return _line(d, 4.0, stroke=_shade(base, 0.18))


def _foam_block(paint: str, base: str) -> list[str]:
    return [
        *_face(_poly((20, 120), (300, 120), (300, 390), (20, 390)), paint, LW),
        *_face(_poly((20, 120), (100, 40), (380, 40), (300, 120)), _tint(base, 0.2), LW),
        *_face(_poly((300, 120), (380, 40), (380, 310), (300, 390)), _shade(base, 0.15), LW),
        _speckle(36, 140, 290, 380, base),
    ]


def _foam_balls(paint: str, base: str) -> list[str]:
    out: list[str] = []
    for cx, cy, r in ((140, 240, 128), (300, 290, 90), (300, 110, 76)):
        out += [*_face(_ellipse_d(cx, cy, r, r), paint, LW), kit._gloss_arc((cx - r * 0.6, cy + r * 0.2), (cx - r * 0.55, cy - r * 0.45), (cx - r * 0.1, cy - r * 0.7), 6, 0.6)]
    return out


def _foam_sheets(paint: str, base: str) -> list[str]:
    """A fan of four sheets, the top one flat."""
    out: list[str] = []
    for i, turn in enumerate((-18, -10, -4, 0)):
        out.append(f'<g transform="rotate({turn} 200 200)">')
        out += _face(_rr(30, 50, 340, 300, 6), _shade(base, 0.06 * (3 - i)), LW)
        out.append("</g>")
    return out


def _cone(cx: float, top: float, foot: float, rx: float, paint: str, base: str) -> list[str]:
    ry = rx * 0.28
    return [
        *_face(f"M{cx},{top} L{cx + rx},{foot} A{rx},{ry} 0 0 1 {cx - rx},{foot} Z", paint, LW),
        _path(_ellipse_d(cx, foot, rx, ry), _shade(base, 0.1), LW_DETAIL),
        _speckle(int(cx - rx * 0.4), int(top + (foot - top) * 0.4), int(cx + rx * 0.4), int(foot - 10), base),
    ]


def _foam_cones(paint: str, base: str) -> list[str]:
    """A tall cone and a short one before it."""
    return [*_cone(150, 10, 340, 134, paint, base), *_cone(296, 130, 356, 90, paint, base)]


FOAMS = {"block": _foam_block, "ball": _foam_balls, "sheet": _foam_sheets, "cone": _foam_cones}


def craft_foam(paint: str, fill: kit.Fill, label: str | None, form: str = "block") -> list[str]:
    """Craft foam, by ``form``."""
    return _label(FOAMS[form](paint, fill.base), label)


# --------------------------------------------------------------------------
# Sewing kits
# --------------------------------------------------------------------------


def _spool(x: float, y: float, w: float, h: float, thread: str) -> list[str]:
    """A spool from the side: wooden ends and the thread wound between them."""
    return [
        _path(_rr(x, y, w, h * 0.16, 3), WOOD, LW_DETAIL),
        _path(_rr(x + w * 0.1, y + h * 0.14, w * 0.8, h * 0.72, 2), thread, LW_DETAIL),
        _path(_rr(x, y + h * 0.84, w, h * 0.16, 3), WOOD, LW_DETAIL),
    ]


def _scissors(x: float, y: float) -> list[str]:
    return [
        _line(f"M{x},{y} l90,-70 M{x + 8},{y - 30} l88,40", 6.0, stroke=STEEL),
        _ell(x - 14, y + 10, 16, 12, "none", 5.0), _ell(x - 6, y - 40, 16, 12, "none", 5.0),
    ]  # fmt: skip


def _travel_kit(paint: str, base: str) -> list[str]:
    """An open zip case: spools on the left, needles and scissors on the right."""
    spools = [p for i, x in enumerate((46, 92, 138)) for y in (60, 214) for p in _spool(x, y, 40, 130, THREADS[i * 2 + (y > 100)])]
    return [
        *_face(_rr(14, 30, 372, 340, 28), paint, LW),
        _path(_rr(32, 48, 160, 304, 14), _tint(base, 0.55), LW_DETAIL),
        _path(_rr(208, 48, 160, 304, 14), _tint(base, 0.55), LW_DETAIL),
        _line("M200,30 v340", 8.0, stroke=_shade(base, 0.35)),
        *spools,
        _line("M232,80 v110 M254,80 v110 M276,80 v110", 2.5, stroke="#7a7f88"),
        *_scissors(240, 300),
    ]


def _basket_kit(paint: str, base: str) -> list[str]:
    """A woven basket with its lid tipped back and spools standing in it."""
    weave = " ".join(f"M{70 + i * 34},{176} L{86 + i * 30},{384}" for i in range(8))
    return [
        *_face(_ellipse_d(200, 92, 172, 64), _shade(base, 0.1), LW),
        *(p for i, x in enumerate((92, 150, 208, 266)) for p in _spool(x, 104, 44, 96, THREADS[i + 4])),
        *_face("M24,170 L376,170 L344,384 L56,384 Z", paint, LW),
        _line(weave + " M40,240 L360,240 M48,312 L352,312", 3.0, stroke=_shade(base, 0.3)),
        _path(_rr(16, 160, 368, 26, 10), _shade(base, 0.2), LW_DETAIL),
    ]


def _box_kit(paint: str, base: str) -> list[str]:
    """A box from above, its frame in the kit's color and a spool end in each compartment."""
    out = [*_face(_rr(14, 14, 372, 372, 20), paint, LW)]
    for row in range(3):
        for col in range(3):
            x, y = 34 + col * 114, 34 + row * 114
            out += [_path(_rr(x, y, 104, 104, 10), _tint(base, 0.7), LW_DETAIL),
                    _ell(x + 52, y + 52, 40, 40, THREADS[row * 3 + col], LW_DETAIL),
                    _ell(x + 52, y + 52, 12, 12, WOOD, 1.2)]  # fmt: skip
    return out


KITS = {"travel": _travel_kit, "basket": _basket_kit, "box": _box_kit}


def sewing_kit(paint: str, fill: kit.Fill, label: str | None, style: str = "travel") -> list[str]:
    """An open sewing kit, by ``style``."""
    return _label(KITS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Iron-on patches
# --------------------------------------------------------------------------

_STAR = "M" + " L".join(
    f"{200 + r * math.cos(math.radians(-90 + 36 * i)):.0f},{214 + r * math.sin(math.radians(-90 + 36 * i)):.0f}"
    for i, r in enumerate((200, 118) * 5)
) + " Z"
_HEART = "M200,388 C110,316 10,250 10,138 C10,62 64,14 124,14 C162,14 188,36 200,66 C212,36 238,14 276,14 C336,14 390,62 390,138 C390,250 290,316 200,388 Z"
_FLOWER = "M" + " A86,86 0 1 1 ".join(
    f"{200 + 118 * math.cos(math.radians(-90 + 72 * i)):.0f},{204 + 118 * math.sin(math.radians(-90 + 72 * i)):.0f}"
    for i in (*range(5), 0)
) + " Z"


def _embroidered(d: str, paint: str, base: str) -> list[str]:
    """A patch: its satin stitched border and a running stitch inside it."""
    return [
        _path(d, _shade(base, 0.35), LW + 12),
        *_face(d, paint, LW_DETAIL),
        '<g transform="translate(200 200) scale(0.82) translate(-200 -200)">',
        _path(d, "none", 3.0, ' stroke-dasharray="12 7"', _tint(base, 0.65)),
        "</g>",
    ]


def _star_patch(paint: str, base: str) -> list[str]:
    return [*_embroidered(_STAR, paint, base), _path("M200,124 L222,182 L284,184 L236,222 L252,282 L200,248 L148,282 L164,222 L116,184 L178,182 Z", LABEL, LW_DETAIL)]


def _heart_patch(paint: str, base: str) -> list[str]:
    return [*_embroidered(_HEART, paint, base), _line("M90,110 Q110,70 150,70", 8.0, stroke=_tint(base, 0.6))]


def _flower_patch(paint: str, base: str) -> list[str]:
    return [*_embroidered(_FLOWER, paint, base), _ell(200, 200, 58, 58, "#f2c230", LW)]


def _twill(lo: float = 30, hi: float = 370, run: float = 110) -> str:
    """Parallel diagonal lines that each rise ``run`` across the square from ``lo`` to ``hi``,
    cut at its sides."""
    out = []
    for t in range(int(lo - run), int(hi), 14):
        s0, s1 = max(0.0, (lo - t) / run), min(1.0, (hi - t) / run)
        out.append(f"M{t + run * s0:.0f},{lo + (hi - lo) * s0:.0f} L{t + run * s1:.0f},{lo + (hi - lo) * s1:.0f}")
    return " ".join(out)


def _repair_patch(paint: str, base: str) -> list[str]:
    """A square of cloth to mend a knee, its twill and its stitched edge."""
    return [
        *_face(_rr(16, 16, 368, 368, 18), paint, LW),
        _line(_twill(), 1.5, stroke=_shade(base, 0.2)),
        _path(_rr(36, 36, 328, 328, 10), "none", 3.0, ' stroke-dasharray="14 8"', _tint(base, 0.7)),
    ]


PATCHES = {"star": _star_patch, "heart": _heart_patch, "flower": _flower_patch, "repair": _repair_patch}


def iron_on_patch(paint: str, fill: kit.Fill, label: str | None, design: str = "star") -> list[str]:
    """An iron-on patch, by ``design``."""
    return _label(PATCHES[design](paint, fill.base), label)


SHAPES = {
    "acrylic_paint": acrylic_paint,
    "modeling_clay": modeling_clay,
    "craft_beads": craft_beads,
    "craft_foam": craft_foam,
    "sewing_kit": sewing_kit,
    "iron_on_patch": iron_on_patch,
}
kit.register(SHAPES)
