"""Small kitchen appliance shapes for the retail drawing kit (gen#963): coffee makers, air fryers,
blenders. Each is drawn lit and shaded to fill half of the product area (#1211, slice 2): its body
faces carry the light of ``kit_appliances._toned``.

=============  ==================================================  ==============================
shape          draws                                               params
=============  ==================================================  ==============================
coffee_maker   a drip machine with its glass carafe on a warming   kind (drip, espresso, pod,
               plate, an espresso machine with its portafilter     bean to cup, cold brew)
               and steam wand, a pod machine with its water tank,
               a bean-to-cup machine with its bean hopper, or a
               cold-brew tower with its glass jar and tap
air_fryer      a single basket fryer front on, two baskets side    kind (single basket, dual
               by side, a basket with a viewing window, an         basket, viewing window,
               oven-style fryer whose door shows a rotisserie      rotisserie, compact)
               spit, or a small square fryer with a knob
blender        a jug blender on its motor base, a personal         kind (jug, personal, hand)
               blender's upturned cup, or a hand blender
               standing in its beaker
=============  ==================================================  ==============================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes its type draws what it states (gen#512). The body carries the record's fill; glass,
steel and the controls do not. No drawing prints a capacity: one image serves every size its
color sells. The drawings are original and drawn by code (ruling 2026-11-02, gen#102).
"""

# ruff: noqa: E501 -- SVG paths read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import (
    BLACK,
    GLASS,
    GLOW,
    STEEL,
    STEEL_DARK,
    _box,
    _circle,
    _ellipse,
    _face,
    _knob,
    _rect,
    _shadow,
)

#: Coffee in a carafe or a jar.
COFFEE = "#5a3a26"
#: The beans in a hopper.
BEAN = "#7a4a2a"


def _carafe(cx: float, top: float, bottom: float, half: float, fill: str = COFFEE) -> list[str]:
    """A glass jug ``half`` wide each side, coffee in its lower half, a black handle and lid."""
    mid = (top + bottom) / 2
    out = [
        _path(
            f"M{cx + half + 4},{top + 10} L{cx + half + 30},{top + 10} L{cx + half + 30},{bottom - 16} L{cx + half + 6},{bottom - 16}",
            "none",
            10,
            "",
            BLACK,
        )
    ]
    out += _face(
        f"M{cx - half},{top} L{cx - half - 10},{bottom} L{cx + half + 10},{bottom} L{cx + half},{top} Z",
        GLASS,
        LW_DETAIL,
    )
    out.append(
        _path(
            f"M{cx - half - 5},{mid} L{cx - half - 10},{bottom} L{cx + half + 10},{bottom} L{cx + half + 5},{mid} Z",
            fill,
            LW_DETAIL,
        )
    )
    out.append(_rect(cx - half - 2, top - 12, 2 * half + 4, 14, BLACK, 3, LW_DETAIL))
    out.append(_highlight(f"M{cx - half + 10},{top + 10} L{cx - half + 4},{bottom - 10}", 4, 0.6))
    return out


def coffee_maker(paint: str, fill: Fill, label: str | None, kind: str = "drip") -> list[str]:
    """A coffee maker by ``kind``, its body in the fill and its glass, steel and controls not:
    an espresso machine with its portafilter and cup, a pod machine with its water tank, a bean
    to cup machine with its hopper, a cold brew tower over its carafe, or a drip machine over
    its glass carafe. Each fills half of the product area, lit and shaded (#1211)."""
    cx = 200.0
    dark = _shade(fill.base, 0.2)
    out = [_shadow(cx, 354, 156)]
    if kind == "espresso":
        out += _box(cx - 138, 62, 276, 278, paint, 16)
        out.append(_rect(cx - 138, 62, 276, 36, dark, 16, LW_DETAIL))
        out.append(_rect(cx - 104, 150, 208, 152, _shade(fill.base, 0.45), 10, LW_DETAIL))
        out.append(_rect(cx - 64, 150, 128, 26, STEEL_DARK, 6, LW_DETAIL))
        out.append(
            _path(
                f"M{cx - 50},176 L{cx + 50},176 L{cx + 40},198 L{cx - 40},198 Z", STEEL, LW_DETAIL
            )
        )
        out.append(_line(f"M{cx + 40},187 L{cx + 118},196", 11, "", BLACK))
        out.append(_line(f"M{cx - 92},166 L{cx - 96},262 L{cx - 84},272", 6, "", STEEL))
        out += _face(
            f"M{cx - 34},236 L{cx + 34},236 L{cx + 28},290 L{cx - 28},290 Z", "#fbfaf6", LW_DETAIL
        )
        out.append(_rect(cx - 112, 296, 224, 18, STEEL, 4, LW_DETAIL))
        out += _knob(cx - 96, 120, 10)
        out += _knob(cx + 96, 120, 10)
        out.append(_circle(cx, 120, 9, GLOW, 1))
        out.append(_highlight(f"M{cx - 126},110 L{cx - 126},326", 6, 0.5))
        return out
    if kind == "pod":
        out += _box(cx + 70, 82, 76, 236, GLASS, 12, LW_DETAIL)
        out.append(_rect(cx + 76, 160, 64, 152, "#9cc7e6", 9, 1, ' fill-opacity=".8"'))
        out += _box(cx - 126, 54, 200, 286, paint, 20)
        out.append(_rect(cx - 126, 54, 200, 56, dark, 20, LW_DETAIL))
        out.append(_rect(cx - 104, 150, 156, 150, _shade(fill.base, 0.45), 10, LW_DETAIL))
        out.append(_rect(cx - 66, 150, 80, 24, STEEL_DARK, 5, LW_DETAIL))
        out.append(_rect(cx - 86, 290, 120, 18, STEEL, 3, LW_DETAIL))
        out += _face(
            f"M{cx - 56},226 L{cx + 4},226 L{cx - 2},286 L{cx - 50},286 Z", "#fbfaf6", LW_DETAIL
        )
        out.append(_circle(cx + 40, 82, 8, GLOW, 1))
        out.append(_highlight(f"M{cx - 112},124 L{cx - 112},326", 6, 0.5))
        return out
    if kind == "bean to cup":
        out += _face(
            f"M{cx + 24},100 L{cx + 38},40 L{cx + 118},40 L{cx + 132},100 Z", GLASS, LW_DETAIL
        )
        for i in range(7):
            out.append(_ellipse(cx + 50 + i * 11, 74 - (i % 2) * 10, 6, 4, BEAN, 1))
        out += _box(cx - 144, 96, 288, 244, paint, 18)
        out.append(_rect(cx - 124, 116, 122, 66, "#26303a", 8, LW_DETAIL))
        out.append(
            _line(
                f"M{cx - 110},138 L{cx - 40},138 M{cx - 110},158 L{cx - 66},158", 2.4, "", "#9cc7e6"
            )
        )
        out.append(_rect(cx - 70, 196, 140, 104, _shade(fill.base, 0.45), 10, LW_DETAIL))
        out.append(_rect(cx - 44, 196, 88, 22, STEEL_DARK, 5, LW_DETAIL))
        out += _face(
            f"M{cx - 30},244 L{cx + 30},244 L{cx + 26},292 L{cx - 26},292 Z", "#fbfaf6", LW_DETAIL
        )
        out.append(_rect(cx - 110, 300, 220, 18, STEEL, 4, LW_DETAIL))
        out += _knob(cx + 80, 146, 14)
        out.append(_highlight(f"M{cx - 132},196 L{cx - 132},326", 6, 0.5))
        return out
    if kind == "cold brew":
        out += _box(cx - 134, 34, 268, 40, paint, 10)
        out += _box(cx - 134, 74, 20, 244, dark, 4, LW_DETAIL)
        out += _box(cx + 114, 74, 20, 244, dark, 4, LW_DETAIL)
        out += _face(
            f"M{cx - 100},74 L{cx - 26},158 L{cx + 26},158 L{cx + 100},74 Z", GLASS, LW_DETAIL
        )
        out.append(
            _path(
                f"M{cx - 76},100 L{cx - 34},148 L{cx + 34},148 L{cx + 76},100 Z",
                "#9cc7e6",
                1,
                ' fill-opacity=".8"',
            )
        )
        out.append(_rect(cx - 6, 158, 12, 22, STEEL_DARK, 2, 1))
        out += _carafe(cx - 8, 196, 314, 78)
        out += _box(cx - 150, 314, 300, 32, paint, 10)
        return out
    # drip
    d = (
        f"M{cx - 148},340 L{cx - 148},80 Q{cx - 148},62 {cx - 130},62 L{cx + 130},62 Q{cx + 148},62 "
        f"{cx + 148},80 L{cx + 148},152 L{cx - 36},152 L{cx - 36},298 L{cx + 148},298 L{cx + 148},340 Z"
    )
    out += _face(d, paint)
    out.append(_rect(cx - 28, 152, 168, 30, dark, 6, LW_DETAIL))
    out += _carafe(cx + 52, 200, 296, 58)
    out.append(_rect(cx - 36, 296, 184, 10, BLACK, 2, 1))
    out.append(_rect(cx - 130, 200, 76, 30, "#26303a", 4, 1))
    out.append(_line(f"M{cx - 120},215 L{cx - 70},215", 2.4, "", "#9cc7e6"))
    out.append(_circle(cx - 92, 262, 9, GLOW, 1))
    out.append(_highlight(f"M{cx - 134},90 L{cx - 134},324", 6, 0.5))
    return out


def _basket(
    x: float, w: float, top: float, bottom: float, fill: Fill, window: bool = False
) -> list[str]:
    """A fryer drawer front between ``x`` and ``x + w``: its handle, and a window when asked."""
    out = _box(x, top, w, bottom - top, _shade(fill.base, 0.12), 12, LW_DETAIL)
    if window:
        out.append(_rect(x + 16, top + 18, w - 32, 66, "#3a3a40", 10, LW_DETAIL))
        out.append(_ellipse(x + w / 2, top + 70, (w - 48) / 2, 10, "#d9a050", 1))
    hy = top + (104 if window else 46)
    out.append(_rect(x + w / 2 - 18, hy, 36, 70, BLACK, 8, LW_DETAIL))
    return out


def air_fryer(paint: str, fill: Fill, label: str | None, kind: str = "single basket") -> list[str]:
    """An air fryer front on by ``kind``, its body in the fill: one drawer, two side by side, a
    drawer with a window, an oven-style box whose glass door shows a rotisserie spit, or a
    square box with a knob over one drawer. Each fills half of the product area, lit and
    shaded (#1211)."""
    cx = 200.0
    out = [_shadow(cx, 354, 156)]
    if kind == "compact":
        out += _box(cx - 128, 70, 256, 270, paint, 40)
        out += _knob(cx, 110, 18)
        out += _basket(cx - 100, 200, 150, 326, fill)
        out.append(_highlight(f"M{cx - 114},104 L{cx - 114},310", 6, 0.5))
        return out
    if kind == "rotisserie":
        out += _box(cx - 154, 78, 308, 262, paint, 18)
        out.append(_rect(cx - 134, 124, 214, 196, "#3a3a40", 10, LW_DETAIL))
        out.append(_line(f"M{cx - 124},222 L{cx + 70},222", 5, "", STEEL))
        out.append(_ellipse(cx - 28, 222, 58, 38, "#c9843a", LW_DETAIL))
        out.append(_rect(cx - 134, 124, 214, 196, GLASS, 10, 1, ' fill-opacity=".25"'))
        out.append(_rect(cx + 94, 124, 44, 72, "#26303a", 4, 1))
        out += _knob(cx + 116, 236, 13)
        out += _knob(cx + 116, 286, 13)
        out.append(_rect(cx - 134, 98, 214, 14, BLACK, 4, 1))
        out.append(_highlight(f"M{cx - 144},110 L{cx - 144},326", 6, 0.5))
        return out
    if kind == "dual basket":
        out += _box(cx - 160, 82, 320, 258, paint, 20)
        out.append(_rect(cx - 70, 96, 140, 32, "#26303a", 6, 1))
        out += _basket(cx - 146, 138, 144, 326, fill)
        out += _basket(cx + 8, 138, 144, 326, fill)
        out.append(_highlight(f"M{cx - 150},100 L{cx - 150},132", 6, 0.5))
        return out
    d = f"M{cx - 128},340 L{cx - 138},130 Q{cx - 136},58 {cx},54 Q{cx + 136},58 {cx + 138},130 L{cx + 128},340 Z"
    out += _face(d, paint)
    out.append(_rect(cx - 50, 82, 100, 36, "#26303a", 6, 1))
    out.append(_circle(cx, 100, 7, GLOW, 1))
    out += _basket(cx - 110, 220, 140, 326, fill, window=kind == "viewing window")
    out.append(_highlight(f"M{cx - 120},136 L{cx - 116},320", 6, 0.5))
    return out


def blender(paint: str, fill: Fill, label: str | None, kind: str = "jug") -> list[str]:
    """A blender by ``kind``: a jug on its motor base, a personal blender's upturned cup on its
    base, or a hand blender's stick standing in its beaker. The motor body carries the fill.
    Each fills half of the product area, lit and shaded (#1211)."""
    cx = 200.0
    out = [_shadow(cx, 354, 150)]
    if kind == "hand":
        beaker = f"M{cx - 72},344 L{cx - 84},140 L{cx + 146},140 L{cx + 134},344 Z"
        out += _face(beaker, GLASS, LW_DETAIL)
        out.append(
            _path(
                f"M{cx - 77},250 L{cx + 140},250 L{cx + 134},344 L{cx - 72},344 Z",
                "#e8a0b0",
                LW_DETAIL,
            )
        )
        out.append(
            _path(
                f"M{cx + 145},164 Q{cx + 180},170 {cx + 178},230 Q{cx + 176},280 {cx + 139},284",
                "none",
                12,
                "",
                INK,
            )
        )
        out.append(
            _path(
                f"M{cx + 145},164 Q{cx + 180},170 {cx + 178},230 Q{cx + 176},280 {cx + 139},284",
                "none",
                7,
                "",
                GLASS,
            )
        )
        out += _box(cx - 6, 176, 34, 140, STEEL, 6, LW_DETAIL)
        out.append(
            _path(
                f"M{cx - 26},312 Q{cx + 11},284 {cx + 48},312 L{cx + 40},332 L{cx - 18},332 Z",
                STEEL,
                LW_DETAIL,
            )
        )
        out.append(_path(beaker, GLASS, 1, ' fill-opacity=".35"'))
        out += _box(cx - 58, 30, 150, 156, paint, 40)
        out.append(_rect(cx - 14, 62, 62, 18, BLACK, 6, 1))
        out.append(_rect(cx - 14, 92, 62, 18, BLACK, 6, 1))
        out.append(_highlight(f"M{cx - 40},60 L{cx - 40},160", 6, 0.5))
        out.append(_highlight(f"M{cx - 56},170 L{cx - 52},330", 5, 0.6))
        return out
    if kind == "personal":
        cup = f"M{cx - 104},232 L{cx - 88},40 L{cx + 88},40 L{cx + 104},232 Z"
        out += _face(cup, GLASS, LW_DETAIL)
        out.append(
            _path(
                f"M{cx - 98},168 L{cx - 92},70 L{cx + 92},70 L{cx + 98},168 Z",
                "#8bc34a",
                LW_DETAIL,
                ' fill-opacity=".85"',
            )
        )
        out.append(_rect(cx - 112, 226, 224, 26, BLACK, 5, LW_DETAIL))
        out += _face(f"M{cx - 116},252 L{cx + 116},252 L{cx + 132},344 L{cx - 132},344 Z", paint)
        out.append(_circle(cx, 298, 16, BLACK, LW_DETAIL))
        out.append(_highlight(f"M{cx - 72},56 L{cx - 84},216", 6, 0.6))
        return out
    # jug
    out.append(
        _path(
            f"M{cx + 100},84 L{cx + 146},88 L{cx + 142},196 L{cx + 88},200", "none", 14, "", BLACK
        )
    )
    jug = f"M{cx - 84},214 L{cx - 106},52 L{cx + 106},52 L{cx + 84},214 Z"
    out += _face(jug, GLASS, LW_DETAIL)
    out.append(
        _path(
            f"M{cx - 92},170 L{cx - 98},110 L{cx + 98},110 L{cx + 92},170 L{cx + 84},214 L{cx - 84},214 Z",
            "#f2c94c",
            LW_DETAIL,
            ' fill-opacity=".8"',
        )
    )
    out.append(_rect(cx - 112, 36, 224, 20, BLACK, 5, LW_DETAIL))
    out += _face(f"M{cx - 116},214 L{cx + 116},214 L{cx + 130},344 L{cx - 130},344 Z", paint)
    out.append(_rect(cx - 96, 208, 192, 12, BLACK, 3, 1))
    out += _knob(cx, 280, 26)
    out.append(_highlight(f"M{cx - 80},70 L{cx - 66},200", 6, 0.6))
    return out


SHAPES = {"coffee_maker": coffee_maker, "air_fryer": air_fryer, "blender": blender}
register(SHAPES)
