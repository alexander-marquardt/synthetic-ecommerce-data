"""The Health department's eye-care, incontinence and mobility-aid shapes (gen#968, slice 3).

===============  ===============================================  ==============================
shape            draws                                            params
===============  ===============================================  ==============================
eye_drop_bottle  a carton in the box's color and, in front of     pack (dropper bottle,
                 it, a dropper bottle, a strip of single-dose     single-dose vials, eye wash)
                 vials, or a wash bottle with its eye bath
pad_pack         a soft pack with a pad on its front and one      absorbency (light, medium,
                 drop per absorbency step, a moon for overnight   heavy, overnight)
walking_stick    a walking stick on its rubber tip, its handle    handle (crook, derby, offset,
                 drawn by ``handle``                              t-handle)
===============  ===============================================  ==============================

Each param's values are the lower-cased attribute values of the spec rows (``type_specs/
eye_drops.py``, ``incontinence_pads.py`` and ``walking_sticks.py``), so a derived style that
swaps the pack, the absorbency or the handle draws what it states (gen#512). The shapes join
:data:`kit.SHAPES` when :func:`kit.register_all` imports this module, as every ``kit_*`` module.

The eye drops fill at least half of the product area, lit and shaded on a ground shadow (#1207).
A walking stick is a rod, so it is laid on the slant at the full length the area holds.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_beauty import _box, _lit_path
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect, _tilted

#: The white of a dropper bottle and a pad, the blue of a drop, the grey of a stick's rubber tip.
BOTTLE = "#f6f6f3"
DROP = "#5aa3d8"
RUBBER = "#3a3d42"
#: The slant a walking stick lies at: the one that fits the longest stick with its handle in the
#: product area, steeper for a handle that reaches to one side than for the T's two.
STICK_SLANT = {"t-handle": 45}
SIDE_SLANT = 36
#: How many drops a pack shows for each absorbency step.
DROPS = {"light": 1, "medium": 2, "heavy": 3, "overnight": 4}


def _carton(paint: str, fill: Fill) -> list[str]:
    """A tall lit carton on its ground shadow, with its top and side faces and a paper panel."""
    return [
        _LIT_DEFS,
        _shadow(200, 354, 152),
        _path("M44,82 L250,82 L284,56 L78,56 Z", _tint(fill.base, 0.35)),
        *_lit_path("M250,82 L284,56 L284,324 L250,350 Z", _shade(fill.base, 0.2)),
        *_lit_path(_box(44, 82, 250, 350, 5), paint),
        _rect(64, 106, 166, 50, PAPER, 5, LW_DETAIL),
        _highlight("M55,98 L55,336", 6, 0.4),
    ]


def _drop(cx: float, cy: float, r: float, color: str = DROP) -> str:
    """A falling drop, ``r`` its round foot's radius."""
    return _path(
        f"M{cx:g},{cy - 2.2 * r:g} Q{cx + r * 1.1:g},{cy - 0.4 * r:g} {cx + r:g},{cy + 0.2 * r:g} "
        f"A{r:g},{r:g} 0 0 1 {cx - r:g},{cy + 0.2 * r:g} Q{cx - r * 1.1:g},{cy - 0.4 * r:g} {cx:g},{cy - 2.2 * r:g} Z",
        color,
        LW_DETAIL,
    )


def eye_drop_bottle(
    paint: str, fill: Fill, label: str | None, pack: str = "dropper bottle"
) -> list[str]:
    """A carton of eye care and, in front of it, what the ``pack`` holds."""
    out = _carton(paint, fill)
    cap = _tint(fill.base, 0.5)
    if pack == "single-dose vials":  # a strip of five twist-top vials
        for i in range(5):
            x = 124 + i * 47
            out += [
                _path(f"M{x + 10},232 L{x + 8},196 L{x + 32},196 L{x + 30},232", cap, LW_DETAIL),
                *_lit_path(_box(x, 230, x + 40, 354, 10), BOTTLE),
            ]
        out.append(_line("M124,314 L352,314", LW_DETAIL))
    elif pack == "eye wash":  # a tall wash bottle and its eye bath cup
        out += [
            *_lit_path(
                "M198,172 L198,140 L254,140 L254,172 Q286,184 286,218 L286,354 L166,354 L166,218 "
                "Q166,184 198,172 Z",
                BOTTLE,
            ),
            *_lit_path(_box(190, 112, 262, 148, 5), paint),
            _rect(178, 236, 96, 74, _tint(fill.base, 0.6), 5, LW_DETAIL),
            *_lit_path("M290,294 L362,294 L348,354 L304,354 Z", _tint(DROP, 0.5)),
            _ell(326, 294, 36, 9, _tint(DROP, 0.7), LW_DETAIL),
        ]
    else:  # a squat dropper bottle with a tapered nozzle and a drop falling from it
        out += [
            *_lit_path(
                "M206,220 Q206,194 234,190 L314,190 Q342,194 342,220 L342,340 Q342,354 328,354 "
                "L220,354 Q206,354 206,340 Z",
                BOTTLE,
            ),
            _path("M258,152 L266,104 L282,104 L290,152 Z", BOTTLE, LW_DETAIL),
            *_lit_path(_box(238, 146, 310, 194, 6), paint),
            _rect(218, 246, 112, 66, _tint(fill.base, 0.6), 5, LW_DETAIL),
            _drop(316, 92, 11),
        ]
    return _label(out, label)


def pad_pack(paint: str, fill: Fill, label: str | None, absorbency: str = "light") -> list[str]:
    """A soft pack of pads: a pad on its front and a drop for each absorbency step."""
    out = [
        _path(
            "M70,96 Q70,72 96,72 L304,72 Q330,72 330,96 L336,320 Q336,348 308,348 L92,348 Q64,348 64,320 Z",
            paint,
        ),
        _line("M78,92 L322,92", LW_DETAIL),
        _path(
            "M150,120 Q200,104 250,120 Q262,180 246,226 Q262,272 250,318 Q200,334 150,318 Q138,272 154,226 Q138,180 150,120 Z",
            BOTTLE,
        ),
        _path(
            "M178,150 Q200,142 222,150 Q230,190 220,226 Q230,262 222,302 Q200,310 178,302 Q170,262 180,226 Q170,190 178,150 Z",
            _tint(DROP, 0.8),
            LW_DETAIL,
        ),
    ]
    steps = DROPS.get(absorbency, 1)
    out += [_drop(96, 136 + i * 44, 9) for i in range(steps)]
    if absorbency == "overnight":  # a crescent moon above the drops
        out.append(
            _path("M300,112 A22,22 0 1 0 300,156 A26,26 0 0 1 300,112 Z", "#f2d36b", LW_DETAIL)
        )
    out.append(_highlight("M80,110 L80,320", 5, 0.4))
    return _label(out, label)


def walking_stick(paint: str, fill: Fill, label: str | None, handle: str = "crook") -> list[str]:
    """A walking stick laid on the slant, from its rubber tip to its crook, derby, offset or T
    handle."""
    grip = _shade(fill.base, 0.3)
    mid, top = 169, 54  # the shaft's middle and where it meets the handle
    if handle == "derby":  # a shaped handle with a short tail under the hand
        head = _lit_path(
            "M152,60 L152,46 Q152,4 200,4 L248,4 Q280,4 280,30 Q280,52 258,52 "
            "L222,52 Q204,52 194,66 L186,78 L152,78 Z",
            grip,
        )
    elif handle == "offset":  # the shaft bends out so the grip sits over it
        top = 128
        head = [
            *_lit_path(
                "M152,130 L152,94 Q152,52 190,40 L212,32 L212,60 L202,66 Q186,74 186,100 "
                "L186,130 Z",
                paint,
            ),
            *_lit_path(_box(180, 10, 284, 48, 19), grip, light="hh-tube"),
        ]
    elif handle == "t-handle":  # a straight grip across the top
        head = [
            *_lit_path(_box(128, 28, 272, 68, 19), grip, light="hh-tube"),
            _rect(181, 66, 38, 30, grip, 5, LW_DETAIL),
        ]
        mid, top = 200, 94
    else:  # a crook: the round hook of a classic cane
        top = 78
        head = _lit_path(
            "M152,80 L152,50 A64,64 0 0 1 280,50 L280,92 L246,92 L246,50 "
            "A30,30 0 0 0 186,50 L186,80 Z",
            paint,
        )
    parts = [
        *head,
        *_lit_path(_box(mid - 17, top, mid + 17, 372, 1), paint),
        *_lit_path(_box(mid - 23, 368, mid + 23, 400, 8), RUBBER),
        _highlight(f"M{mid - 9},{top + 12} L{mid - 9},358", 5, 0.45),
    ]
    slant = STICK_SLANT.get(handle, SIDE_SLANT)
    out = [_LIT_DEFS, _shadow(200, 354, 150), *_tilted(parts, slant, 200, 195)]
    return _label(out, label)


SHAPES = {
    "eye_drop_bottle": eye_drop_bottle,
    "pad_pack": pad_pack,
    "walking_stick": walking_stick,
}
register(SHAPES)
