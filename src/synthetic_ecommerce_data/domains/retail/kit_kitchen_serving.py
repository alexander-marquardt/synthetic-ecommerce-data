"""Pitchers, trays, racks, drainers and table linen for the retail drawing kit (gen#1450).

================  ================================================  ========================
shape             draws                                             params
================  ================================================  ========================
pitcher           a pitcher with its spout and handle, by           style (:data:`PITCHERS`)
                  ``style`` its body and its lid
food_tray         a tray from above, by ``style`` its outline,      style (:data:`TRAYS`)
                  its handles and its compartments
dish_rack         a rack with plates drying in it, by ``style``     style (:data:`RACKS`)
                  its frame and its tiers
cutlery_drainer   a holder with cutlery standing in it, by          style (:data:`DRAINERS`)
                  ``style`` its body and its slots
tablecloth        a laid table under its cloth, by ``shape``        shape (:data:`CLOTHS`)
                  the table's top and the cloth's fall
placemat          a mat from above, by ``shape`` its outline        shape (:data:`MATS`)
                  and its weave
================  ================================================  ========================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color; the plates, the cutlery and the drink in a glass pitcher keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

STEEL = "#c3c7cd"
CHINA = "#f7f7f3"
CHINA_RIM = "#7fa3c4"
WATER = "#bfe3f2"
LEMON = "#f6d84a"
HOLE = "#4a4c52"

# --------------------------------------------------------------------------
# Pitchers
# --------------------------------------------------------------------------


def _handle(d: str, color: str, width: float = 26) -> list[str]:
    """A bent bar in ``color`` with an ink edge."""
    return [_line(d, width + 2 * LW), _line(d, width, stroke=color)]


def _straight_pitcher(paint: str, base: str) -> list[str]:
    """Clear glass, so the water and the lemon in it show."""
    slices = [
        part
        for x, y in ((128, 190), (214, 236), (142, 304))
        for part in (_ell(x, y, 30, 30, LEMON, LW_DETAIL), _ell(x, y, 21, 21, _tint(LEMON, 0.5), 1.0),
                     _line(f"M{x - 20},{y} h40 M{x - 10},{y - 17} l20,34 M{x + 10},{y - 17} l-20,34", 2.0, stroke=LEMON))
    ]  # fmt: skip
    return [
        *_handle("M286,96 C392,84 392,300 274,292", _shade(base, 0.12)),
        *_face(
            "M26,34 L300,34 L282,366 Q281,382 264,382 L92,382 Q76,382 74,366 L58,72 Z", paint, LW
        ),
        _path(
            "M65,132 L292,132 L279,356 Q278,368 266,368 L92,368 Q82,368 80,356 Z", WATER, LW_DETAIL
        ),
        *slices,
        kit._gloss_arc((86, 160), (90, 260), (98, 340), 7, 0.8),
    ]


def _rounded_pitcher(paint: str, base: str) -> list[str]:
    return [
        *_handle("M248,74 C400,40 400,236 312,262", base, 30),
        *_face(
            "M62,24 L262,24 C254,104 338,140 338,252 C338,340 280,382 194,382 C108,382 50,340 50,252 C50,156 118,120 96,62 Z",
            paint,
            LW,
        ),
        _path("M62,24 L262,24 L258,44 L78,44 Z", _shade(base, 0.35), LW_DETAIL),
        _line("M60,206 Q194,240 328,206 M52,232 Q194,268 337,232", 3.0, stroke=_shade(base, 0.3)),
        kit._gloss_arc((82, 300), (66, 230), (110, 160), 9, 0.6),
    ]


def _slim_pitcher(paint: str, base: str) -> list[str]:
    """A refrigerator pitcher: tall, with a flip lid and a level window."""
    dark = _shade(base, 0.28)
    return [
        *_handle("M262,112 L350,112 L334,320 L254,320", _shade(base, 0.12), 28),
        *_face("M62,74 L276,74 L258,370 Q257,384 243,384 L95,384 Q81,384 80,370 Z", paint, LW),
        *_face("M38,40 Q40,20 60,20 L270,20 Q288,20 288,40 L288,76 L58,76 Z", dark, LW),
        _path(_rr(226, 6, 48, 18, 6), dark, LW_DETAIL),
        _path("M104,118 L142,118 L148,340 L116,340 Z", WATER, LW_DETAIL),
        _line("M106,160 h20 M109,205 h20 M112,250 h20 M115,295 h20", 3.0),
        kit._gloss_arc((232, 110), (230, 220), (220, 340), 7, 0.5),
    ]


def _farmhouse_pitcher(paint: str, base: str) -> list[str]:
    """Enamel: a flared mouth, a waist, a wide foot and a dark rolled rim."""
    return [
        *_handle("M262,92 C396,70 396,262 296,280", _shade(base, 0.1), 24),
        *_face("M30,34 L290,34 C270,84 262,104 272,140 L318,352 Q322,384 292,384 L84,384 Q54,384 58,352 L98,140 C104,108 82,76 30,34 Z", paint, LW),
        _line("M30,34 L290,34", 12, stroke=_shade(base, 0.6)),
        _line("M96,146 Q184,166 274,146", 4.0, stroke=_shade(base, 0.35)),
        _line("M60,360 Q188,380 316,360", 9, stroke=_shade(base, 0.6)),
        kit._gloss_arc((96, 330), (106, 250), (124, 180), 9, 0.6),
    ]  # fmt: skip


PITCHERS = {
    "straight-sided": _straight_pitcher, "rounded": _rounded_pitcher, "slim": _slim_pitcher,
    "farmhouse": _farmhouse_pitcher,
}  # fmt: skip


def pitcher(paint: str, fill: kit.Fill, label: str | None, style: str = "rounded") -> list[str]:
    """A pitcher from the side, by ``style``."""
    return _label(PITCHERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Food trays
# --------------------------------------------------------------------------


def _cafeteria_tray(paint: str, base: str) -> list[str]:
    """A fast food tray: a wide lip, rounded corners and a pebbled floor."""
    dots = "".join(f"M{x},{y} h.1 " for y in range(122, 300, 22) for x in range(72, 340, 22))
    return [
        # Corners as curves: ``motifs.drawn_box`` measures a wide arc past the sheet.
        *_face(
            "M54,60 L346,60 Q390,60 390,104 L390,296 Q390,340 346,340 L54,340 Q10,340 10,296 L10,104 Q10,60 54,60 Z",
            paint,
            LW,
        ),
        _path(_rr(38, 88, 324, 224, 28), _shade(base, 0.1), LW_DETAIL),
        _line(dots, 5.0, stroke=_shade(base, 0.26)),
        kit._gloss_arc((26, 190), (24, 84), (110, 74), 6, 0.6),
    ]


def _round_tray(paint: str, base: str) -> list[str]:
    """A waiter's tray: a raised rim and a ribbed non-slip floor."""
    return [
        *_face(_ellipse_d(200, 200, 186, 186), paint, LW),
        _ell(200, 200, 160, 160, _shade(base, 0.14), LW_DETAIL),
        *(_path(_ellipse_d(200, 200, r, r), "none", 3.0, stroke=_shade(base, 0.3)) for r in (134, 106, 78, 50, 22)),
        kit._gloss_arc((32, 160), (62, 62), (160, 30), 7, 0.6),
    ]  # fmt: skip


def _divided_tray(paint: str, base: str) -> list[str]:
    """A lunch tray: three wells over a large one, a cup's well and a cutlery slot."""
    well = _shade(base, 0.16)
    return [
        *_face(_rr(10, 54, 380, 292, 34), paint, LW),
        *(_path(d, well, LW_DETAIL) for d in (
            _rr(32, 76, 104, 100, 20), _rr(148, 76, 104, 100, 20), _ellipse_d(316, 126, 50, 50),
            _rr(32, 190, 220, 134, 24), _rr(272, 190, 92, 134, 18),
        )),
        *(_path(d, "none", 2.5, stroke=_shade(base, 0.32)) for d in (
            _rr(42, 86, 84, 80, 14), _rr(158, 86, 84, 80, 14), _ellipse_d(316, 126, 38, 38),
            _rr(42, 200, 200, 114, 18), _rr(282, 200, 72, 114, 12),
        )),
        kit._gloss_arc((22, 170), (20, 74), (90, 64), 5, 0.6),
    ]  # fmt: skip


def _handled_tray(paint: str, base: str) -> list[str]:
    """A breakfast tray: deep sides, a cut-out grip at each end and a slatted floor."""
    grain = _shade(base, 0.24)
    return [
        *_face(_rr(8, 66, 384, 268, 18), paint, LW),
        *_face(_rr(64, 92, 272, 216, 6), _tint(base, 0.18), LW_DETAIL),
        _line(
            "M64,128 H336 M64,164 H336 M64,200 H336 M64,236 H336 M64,272 H336", 3.0, stroke=grain
        ),
        *(_path(_rr(x, 142, 22, 116, 11), HOLE, LW_DETAIL) for x in (26, 352)),
        _line("M15,70 L64,92 M385,70 L336,92 M15,330 L64,308 M385,330 L336,308", LW_DETAIL),
    ]


TRAYS = {
    "cafeteria": _cafeteria_tray, "round": _round_tray, "divided": _divided_tray,
    "handled": _handled_tray,
}  # fmt: skip


def food_tray(paint: str, fill: kit.Fill, label: str | None, style: str = "cafeteria") -> list[str]:
    """A food tray from above, by ``style``."""
    return _label(TRAYS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Dish racks
# --------------------------------------------------------------------------


def _plates(xs: range, y: float, r: float) -> list[str]:
    """China plates standing in a row, each a little in front of the one before."""
    out = []
    for x in xs:
        out += [*_face(_ellipse_d(x, y, r * 0.8, r), CHINA, LW_DETAIL),
                _path(_ellipse_d(x, y, r * 0.55, r * 0.7), "none", 3.0, stroke=CHINA_RIM)]  # fmt: skip
    return out


def _bars(x0: int, x1: int, y0: int, y1: int, color: str, step: int = 34) -> list[str]:
    """Upright wires between two rails, each with an ink edge."""
    d = " ".join(f"M{x},{y0} V{y1}" for x in range(x0, x1 + 1, step))
    return [_line(d, 9), _line(d, 5, stroke=color)]


def _rail(d: str, color: str, width: float = 10) -> list[str]:
    return [_line(d, width + 5), _line(d, width, stroke=color)]


def _drip_tray(paint: str, y: float) -> list[str]:
    return _face(
        f"M8,{y} H392 L374,{y + 44} Q370,{y + 52} 358,{y + 52} H42 Q30,{y + 52} 26,{y + 44} Z",
        paint,
        LW,
    )


def _single_rack(paint: str, base: str) -> list[str]:
    return [
        *_plates(range(88, 330, 56), 176, 106),
        *_bars(32, 372, 200, 304, base), *_rail("M22,200 H378", base), *_rail("M22,252 H378", base, 6),
        *_drip_tray(paint, 296),
    ]  # fmt: skip


def _two_tier_rack(paint: str, base: str) -> list[str]:
    cups = [
        part
        for x in (66, 158, 250)
        for part in (_path(_ellipse_d(x + 66, 96, 16, 20), "none", 9.0), _path(_ellipse_d(x + 66, 96, 16, 20), "none", 4.0, stroke=CHINA),
                     *_face(f"M{x},50 H{x + 68} L{x + 60},142 H{x + 8} Z", CHINA, LW_DETAIL),
                     _line(f"M{x + 3},70 H{x + 65}", 4.0, stroke=CHINA_RIM))
    ]  # fmt: skip
    return [
        *_rail("M24,20 V340", base, 12), *_rail("M376,20 V340", base, 12),
        *cups, *_bars(50, 360, 110, 150, base, 31), *_rail("M24,110 H376", base, 6), *_rail("M24,152 H376", base),
        *_plates(range(84, 330, 58), 246, 74),
        *_bars(50, 360, 258, 326, base, 31), *_rail("M24,258 H376", base),
        *_drip_tray(paint, 322),
    ]  # fmt: skip


def _sink_rack(paint: str, base: str) -> list[str]:
    """Over the sink: long legs on the worktop either side of a basin, a deep basket above."""
    return [
        _rect(4, 326, 392, 58, "#dfe2e6", 6), _path("M92,326 H308 L292,374 H108 Z", _shade(STEEL, 0.25), LW_DETAIL),
        *_plates(range(92, 326, 54), 128, 98),
        *_face(_rr(28, 150, 344, 34, 8), paint, LW),
        *_bars(44, 366, 184, 246, base, 40),
        *_face(_rr(28, 240, 344, 26, 8), paint, LW),
        *_rail("M40,262 V326", base, 16), *_rail("M360,262 V326", base, 16),
        *_rail("M20,332 H64", base, 9), *_rail("M336,332 H380", base, 9),
    ]  # fmt: skip


def _folding_rack(paint: str, base: str) -> list[str]:
    """Crossed slats that fold flat: the plates stand in the upper V."""
    return [
        *_plates(range(94, 320, 53), 130, 104),
        *(part for x in (30, 116, 202, 288) for part in (
            *_face(_poly((x, 168), (x + 24, 158), (x + 84, 374), (x + 60, 384)), _shade(base, 0.18)),
            *_face(_poly((x + 60, 158), (x + 84, 168), (x + 24, 384), (x, 374)), paint),
        )),
        *_face(_rr(12, 186, 376, 24, 8), paint, LW), *_face(_rr(12, 334, 376, 24, 8), paint, LW),
    ]  # fmt: skip


RACKS = {
    "single-tier": _single_rack, "two-tier": _two_tier_rack, "over-the-sink": _sink_rack,
    "folding": _folding_rack,
}  # fmt: skip


def dish_rack(
    paint: str, fill: kit.Fill, label: str | None, style: str = "single-tier"
) -> list[str]:
    """A dish rack from the front, by ``style``, with plates drying in it."""
    return _label(RACKS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Cutlery drainers
# --------------------------------------------------------------------------


def _fork(x: float, y: float) -> list[str]:
    return [
        *_face(
            f"M{x - 7},340 V{y + 96} Q{x - 24},{y + 88} {x - 24},{y + 62} V{y + 4} h10 V{y + 48} h9 V{y + 4} h10 V{y + 48} h9 V{y + 4} h10 V{y + 62} Q{x + 24},{y + 88} {x + 7},{y + 96} V340 Z",
            STEEL,
        ),
    ]


def _spoon(x: float, y: float) -> list[str]:
    return [
        *_face(_rr(x - 7, y + 70, 14, 270 - y, 5), STEEL),
        *_face(_ellipse_d(x, y + 46, 25, 42), STEEL), _path(_ellipse_d(x, y + 48, 16, 31), _shade(STEEL, 0.18), 1.0),
    ]  # fmt: skip


def _knife(x: float, y: float) -> list[str]:
    return _face(
        f"M{x - 12},340 V{y + 30} Q{x - 10},{y} {x + 6},{y} Q{x + 14},{y + 40} {x + 12},{y + 130} V340 Z",
        STEEL,
    )


def _slots(xs: tuple[int, ...], y0: int, y1: int) -> str:
    """Drain slots down the front."""
    return _line(" ".join(f"M{x},{y0} V{y1}" for x in xs), 11, stroke=HOLE)


def _round_drainer(paint: str, base: str) -> list[str]:
    """A tub with rows of holes."""
    holes = " ".join(f"M{x},{y} h.1" for y in (236, 274, 312, 350) for x in range(86, 330, 38))
    return [
        _path(_ellipse_d(200, 172, 156, 28), _shade(base, 0.5), LW),
        *_fork(104, 22), *_knife(168, 8), *_spoon(230, 14), *_fork(296, 28),
        *_face("M44,172 A156,28 0 0,0 356,172 L330,366 Q200,404 70,366 Z", paint, LW),
        _line(holes, 14, stroke=HOLE),
        kit._gloss_arc((66, 214), (74, 290), (88, 350), 7, 0.5),
    ]  # fmt: skip


def _divided_drainer(paint: str, base: str) -> list[str]:
    """Three boxes side by side, one for each kind of cutlery."""
    return [
        _path(_rr(14, 150, 372, 40, 8), _shade(base, 0.5), LW),
        *_fork(54, 26), *_fork(104, 44), *_knife(178, 14), *_knife(226, 30), *_spoon(300, 22), *_spoon(350, 40),
        *(part for x in (12, 138, 264) for part in _face(_rr(x, 176, 124, 208, 12), paint, LW)),
        *(_slots((x + 30, x + 62, x + 94), 216, 344) for x in (12, 138, 264)),
    ]  # fmt: skip


def _hanging_drainer(paint: str, base: str) -> list[str]:
    """A basket hooked over a rack's rail."""
    return [
        *_rail("M4,150 H396", STEEL, 14),
        *_fork(112, 16), *_spoon(172, 6), *_knife(230, 10), *_spoon(290, 20),
        *_face("M40,196 H360 L338,370 Q336,384 322,384 H78 Q64,384 62,370 Z", paint, LW),
        *_face(_rr(28, 182, 344, 30, 10), _shade(base, 0.12), LW),
        *(_line(f"M{x},196 V146 Q{x},128 {x + 17},128 Q{x + 34},128 {x + 34},160", w, stroke=c)
          for x in (54, 312) for w, c in ((17, kit.INK), (11, base))),
        _slots((104, 142, 180, 218, 256, 294), 240, 350),
    ]  # fmt: skip


DRAINERS = {"round": _round_drainer, "divided": _divided_drainer, "hanging": _hanging_drainer}


def cutlery_drainer(
    paint: str, fill: kit.Fill, label: str | None, style: str = "round"
) -> list[str]:
    """A cutlery drainer from the front, by ``style``, with cutlery standing in it."""
    return _label(DRAINERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Tablecloths
# --------------------------------------------------------------------------


def _legs(xs: tuple[int, ...], y: int) -> list[str]:
    return [_rect(x - 9, y, 18, 390 - y, "#8a5f3c", 3, LW_DETAIL) for x in xs]


def _folds(points: tuple[tuple[int, int, int], ...], base: str) -> str:
    """Soft folds down the cloth's fall, each ``(x, top, bottom)``."""
    d = " ".join(f"M{x},{a} Q{x + 7},{(a + b) // 2} {x - 3},{b}" for x, a, b in points)
    return _line(d, 4.0, stroke=_shade(base, 0.24))


def _rectangular_cloth(paint: str, base: str) -> list[str]:
    return [
        *_legs((40, 360), 280),
        *_face(
            "M10,176 L390,176 L394,322 Q362,336 330,322 T266,322 T200,322 T134,322 T70,322 T6,322 Z",
            paint,
            LW,
        ),
        *_face(_poly((78, 62), (322, 62), (390, 176), (10, 176)), paint, LW),
        _folds(
            ((62, 190, 312), (128, 190, 316), (200, 190, 312), (272, 190, 316), (338, 190, 312)),
            base,
        ),
        _line(
            "M10,304 Q38,318 70,304 T134,304 T200,304 T266,304 T330,304 T392,304",
            2.5,
            ' stroke-dasharray="7 5"',
            _shade(base, 0.35),
        ),
    ]


def _square_cloth(paint: str, base: str) -> list[str]:
    """Corner on: the table's near corner, with a point of cloth down each side."""
    return [
        *_legs((200,), 330),
        *_face("M8,136 L200,232 L200,366 L104,262 L30,290 Z", paint, LW),
        *_face("M392,136 L200,232 L200,366 L296,262 L370,290 Z", _shade(base, 0.14), LW),
        *_face(_poly((200, 34), (392, 136), (200, 232), (8, 136)), paint, LW),
        _folds(((62, 176, 268), (128, 206, 276), (272, 206, 276), (338, 176, 268)), base),
        _path(
            _poly((200, 56), (350, 136), (200, 210), (50, 136)),
            "none",
            3.0,
            stroke=_shade(base, 0.3),
        ),
    ]


def _round_cloth(paint: str, base: str) -> list[str]:
    """Down to the floor, all round."""
    return [
        *_face(
            "M26,120 L6,362 Q32,392 66,370 T132,374 T200,374 T268,374 T334,370 T394,362 L374,120 Z",
            paint,
            LW,
        ),
        *_face(_ellipse_d(200, 116, 176, 74), paint, LW),
        _folds(
            (
                (52, 176, 362),
                (108, 196, 366),
                (168, 204, 366),
                (232, 204, 366),
                (292, 196, 366),
                (348, 176, 362),
            ),
            base,
        ),
        _path(_ellipse_d(200, 116, 150, 58), "none", 3.0, stroke=_shade(base, 0.3)),
    ]


def _oval_cloth(paint: str, base: str) -> list[str]:
    """A long table's oval top, a short scalloped fall and the legs below it."""
    return [
        *_legs((92, 308), 280),
        *_face(
            "M6,150 L8,250 Q34,290 64,274 Q92,320 126,296 Q162,330 200,304 Q238,330 274,296 Q308,320 336,274 Q366,290 392,250 L394,150 Z",
            paint,
            LW,
        ),
        *_face(_ellipse_d(200, 146, 194, 100), paint, LW),
        _folds(
            ((64, 226, 268), (126, 246, 290), (200, 252, 298), (274, 246, 290), (336, 226, 268)),
            base,
        ),
        _path(_ellipse_d(200, 146, 164, 78), "none", 3.0, stroke=_shade(base, 0.3)),
    ]


CLOTHS = {
    "rectangular": _rectangular_cloth, "square": _square_cloth, "round": _round_cloth,
    "oval": _oval_cloth,
}  # fmt: skip


def tablecloth(
    paint: str, fill: kit.Fill, label: str | None, shape: str = "rectangular"
) -> list[str]:
    """A table under its cloth, by the cloth's ``shape``."""
    return _label(CLOTHS[shape](paint, fill.base), label)


# --------------------------------------------------------------------------
# Placemats
# --------------------------------------------------------------------------


def _rectangular_mat(paint: str, base: str) -> list[str]:
    """Plain woven cloth with a fringe at each end."""
    fringe = " ".join(f"M{x},{y} h22" for y in range(74, 332, 14) for x in (6, 372))
    return [
        _line(fringe, 5.0, stroke=_shade(base, 0.3)),
        *_face(_rr(28, 62, 344, 276, 4), paint, LW),
        _line(
            " ".join(f"M36,{y} H364" for y in range(84, 332, 22)), 2.5, stroke=_shade(base, 0.18)
        ),
        _line("M58,62 V338 M72,62 V338 M328,62 V338 M342,62 V338", 4.0, stroke=_shade(base, 0.35)),
    ]


def _round_mat(paint: str, base: str) -> list[str]:
    """Braided cord wound from the middle."""
    return [
        *_face(_ellipse_d(200, 200, 186, 186), paint, LW),
        *(_path(_ellipse_d(200, 200, r, r), "none", 4.0, ' stroke-dasharray="16 6"', _shade(base, 0.28)) for r in range(18, 180, 20)),
    ]  # fmt: skip


def _oval_mat(paint: str, base: str) -> list[str]:
    """Quilted cloth with a bound edge."""
    quilt = " ".join(
        f"M{x},{y} l22,16 l22,-16 M{x},{y} l22,-16 l22,16"
        for y in range(120, 290, 32)
        for x in range(68, 320, 44)
    )
    return [
        *_face(_ellipse_d(200, 200, 192, 144), _shade(base, 0.3), LW),
        *_face(_ellipse_d(200, 200, 176, 128), paint, LW_DETAIL),
        _line(quilt, 2.5, stroke=_shade(base, 0.22)),
    ]


def _octagonal_mat(paint: str, base: str) -> list[str]:
    """Wipe-clean, with a double border and a corner-to-corner weave."""
    ring = [_poly((90 + i, 56 + i), (310 - i, 56 + i), (386 - i * 1.4, 132 + i * 0.4), (386 - i * 1.4, 268 - i * 0.4),
                  (310 - i, 344 - i), (90 + i, 344 - i), (14 + i * 1.4, 268 - i * 0.4), (14 + i * 1.4, 132 + i * 0.4))
            for i in (0, 20, 34)]  # fmt: skip
    return [
        *_face(ring[0], paint, LW),
        _path(ring[1], "none", 4.0, stroke=_shade(base, 0.35)),
        _path(ring[2], _shade(base, 0.12), LW_DETAIL),
        _line(
            "M130,120 L270,280 M200,120 L300,234 M100,166 L200,280 M270,120 L130,280 M200,120 L100,234 M300,166 L200,280",
            3.0,
            stroke=_shade(base, 0.3),
        ),
    ]


MATS = {
    "rectangular": _rectangular_mat, "round": _round_mat, "oval": _oval_mat,
    "octagonal": _octagonal_mat,
}  # fmt: skip


def placemat(
    paint: str, fill: kit.Fill, label: str | None, shape: str = "rectangular"
) -> list[str]:
    """A placemat from above, by ``shape``."""
    return _label(MATS[shape](paint, fill.base), label)


SHAPES = {
    "pitcher": pitcher,
    "food_tray": food_tray,
    "dish_rack": dish_rack,
    "cutlery_drainer": cutlery_drainer,
    "tablecloth": tablecloth,
    "placemat": placemat,
}
kit.register(SHAPES)
