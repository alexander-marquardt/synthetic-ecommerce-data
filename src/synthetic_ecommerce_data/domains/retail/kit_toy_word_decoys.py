"""Drawings of four ordinary products whose names hold a Toys word (gen#424, class 8 of #326).

==================  ==========================================  ======
shape               what it draws                               params
==================  ==========================================  ======
kitchen_scales      a bowl on a platform over a dial body       none
gift_card           a thick card tied with a ribbon and a bow   none
glue_gun            a pistol with a nozzle, stick and stand     none
caulking_gun        a frame with a cartridge, rod and trigger   none
==================  ==========================================  ======

A kitchen roll reuses ``wrapping_paper`` (a roll of paper). No drawing prints a number. The
kitchen scales and the two guns fill the product area, lit and shaded, on a ground shadow
(gen#1209), and so does the gift card (gen#1548); the caulking gun, laid diagonally, is held at its
own floor.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

METAL, GLASS, STICK = "#b9bdc4", "#cfe3ee", "#f4f1ea"


def kitchen_scales(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Kitchen scales across the product area: a steel bowl on the weighing platform, over a
    body that widens to its foot, whose face carries a round dial, its needle and its marks."""
    out = [
        ground_shadow.ellipse(200, 356, 168, 10),
        _path("M44,96 Q60,150 200,152 Q340,150 356,96 Z", METAL),
        _ell(200, 96, 156, 22, _tint(METAL, 0.3)),
        _ell(200, 96, 132, 14, _shade(METAL, 0.12), LW_DETAIL),
        _rect(96, 150, 208, 22, _shade(fill.base, 0.3), 8),
        _path("M80,170 L320,170 L356,342 Q356,352 344,352 L56,352 Q44,352 44,342 Z", paint),
        _ell(200, 258, 74, 74, "#f4f1ea"),
        _line(
            "M200,190 L200,204 M132,258 L146,258 M254,258 L268,258 M152,210 L161,219 "
            "M248,210 L239,219",
            3,
        ),
        _line("M200,258 L240,216", 4, stroke="#d93b30"),
        _ell(200, 258, 7, 7, INK, LW_DETAIL),
        _lit("M84,178 L134,178 L118,344 L54,344 Z", 0.3),
        _dim("M276,178 L316,178 L350,344 L290,344 Z", 0.16),
        _dim("M62,300 L338,300 L346,344 L54,344 Z", 0.1),
        _dim(
            "M60,128 Q120,150 200,150 Q280,150 340,128 L330,140 Q280,152 200,152 Q120,152 70,140 Z",
            0.18,
        ),
    ]
    out.append(_highlight("M84,88 Q140,78 196,78", 5, 0.6))
    return _label(out, label)


def _loop(side: int) -> list[str]:
    """One loop of the bow, ``side`` -1 for the left and 1 for the right, round (0, 0), with the
    dark inside of the fold."""
    x = [side * n for n in (8, 40, 92, 104, 34, 70)]
    loop = f"M{x[0]},-8 Q{x[1]},-58 {x[2]},-50 Q{x[3]},0 {x[2]},46 Q{x[1]},54 {x[0]},10 Z"
    fold = f"M{x[4]},0 Q{x[5]},-26 {x[2]},-30 Q{x[5]},4 {x[2]},28 Q{x[5]},24 {x[4]},0 Z"
    return [loop, fold]


def gift_card(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A gift card: a thick glossy card tied both ways with a satin ribbon, and its bow."""
    satin, dark = _shade(fill.base, 0.3), _shade(fill.base, 0.55)
    bands = ((26, 190, 346, 36, "fade"), (244, 92, 36, 234, "tube"))
    out = [
        light.LIGHT,
        ground_shadow.ellipse(204, 342, 170, 10),
        light.cast(26, 92, 348, 236, 18, 6),
        _rect(28, 97, 346, 234, dark, 18, LW_DETAIL),
        _rect(26, 92, 346, 234, paint, 18),
        light.wash_rect(26, 92, 346, 234, "sheen", 18),
    ]
    for x, y, w, h, sheen in bands:
        band = _rect(x, y, w, h, satin, 0, LW_DETAIL) + light.wash_rect(x, y, w, h, sheen)
        out += [light.cast(x, y, w, h, 0, 3), f'<g class="ribbon">{band}</g>']
    tails = "M-6,8 L-46,84 L-24,78 L-14,98 L10,14 Z M6,8 L50,80 L28,78 L20,98 L-8,14 Z"
    bow = [_path(tails, satin, LW_DETAIL), light.wash(tails, "sheen")]
    for loop, fold in (_loop(-1), _loop(1)):
        bow += [_path(loop, satin, LW_DETAIL), light.wash(loop, "ball"), _path(fold, dark, 1)]
    bow.append(_rect(-17, -18, 34, 36, satin, 9, LW_DETAIL))
    bow.append(light.wash_rect(-17, -18, 34, 36, "ball", 9))
    shade = _path(tails, light.DARK, 0) + "".join(
        _path(_loop(k)[0], light.DARK, 0) for k in (-1, 1)
    )
    out += [
        f'<g transform="translate(268 216)" opacity=".24">{shade}</g>',
        f'<g class="bow" transform="translate(262 208)">{"".join(bow)}</g>',
    ]
    return _label(out, label)


def glue_gun(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A hot glue gun from its side, nozzle right: a barrel with a metal nose and nozzle, a glue
    stick fed in at the back, a pistol grip and its trigger, and a wire stand under the nose."""
    dark = _shade(fill.base, 0.3)
    out = [
        ground_shadow.ellipse(220, 356, 140, 9),
        _rect(24, 104, 84, 46, STICK, 12),
        _path(
            "M88,82 Q88,58 116,58 L296,58 Q326,58 326,86 L326,174 Q326,200 296,200 L116,200 "
            "Q88,200 88,176 Z",
            paint,
        ),
        _path("M320,84 L346,98 L346,160 L320,174 Z", METAL),
        _path("M346,112 L370,124 L370,134 L346,146 Z", _shade(METAL, 0.2)),
        _path("M136,196 L102,326 Q98,352 126,352 L214,352 Q242,352 240,326 L262,196 Z", dark),
        _path("M266,200 L298,200 Q314,252 290,292 L268,288 Q284,250 260,220 Z", dark),
        _path("M300,200 L340,348 L362,348 L322,200 Z", METAL),
        _rect(316, 340, 56, 14, METAL, 6, LW_DETAIL),
        _line("M120,320 L222,320", 3),
        _lit("M96,66 L318,66 L318,94 L96,94 Z", 0.32),
        _dim("M96,164 L318,164 L318,192 L96,192 Z", 0.18),
        _dim("M214,206 L250,206 L226,344 L192,344 Z", 0.18),
        _lit("M30,110 L102,110 L102,120 L30,120 Z", 0.5),
    ]
    out.append(_highlight("M120,76 L290,76", 5, 0.55))
    return _label(out, label)


def caulking_gun(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A caulking gun laid across the product area, nozzle up and right: a cartridge in its
    open cradle, the plunger rod out of the back with its hook, and the trigger handle hanging
    under the frame. Laid diagonally, as a long thin tool is, so it spans the area."""
    dark = _shade(fill.base, 0.3)
    gun = [
        _rect(-150, -36, 300, 72, "#f4f1ea", 18),
        _path("M150,-22 L196,-8 L216,-4 L216,4 L196,8 L150,22 Z", _shade("#f4f1ea", 0.15)),
        _rect(-140, -6, 230, 12, _shade("#f4f1ea", 0.1), 6, LW_DETAIL),
        _path("M-156,16 L150,16 L150,44 L-156,44 Z", paint),
        _rect(-178, -44, 28, 92, paint, 8),
        _rect(-262, -6, 94, 12, METAL, 5),
        _path("M-262,-20 Q-284,0 -262,20", "none", 8),
        _path(
            "M-176,44 L-212,190 Q-218,212 -192,212 L-152,212 Q-132,212 -132,192 L-110,44 Z", dark
        ),
        _path("M-100,44 L-74,44 L-54,176 Q-56,194 -74,192 L-90,190 Z", paint),
        _lit("M-146,-30 L146,-30 L146,-14 L-146,-14 Z", 0.4),
        _dim("M-146,16 L146,16 L146,30 L-146,30 Z", 0.12),
        _dim("M-150,32 L150,32 L150,44 L-150,44 Z", 0.18),
        _dim("M-150,48 L-122,48 L-142,206 L-168,206 Z", 0.18),
    ]
    out = [
        ground_shadow.ellipse(200, 356, 160, 9),
        '<g transform="translate(222 126) scale(0.79) rotate(-34)">',
        *gun,
        "</g>",
    ]
    return _label(out, label)


SHAPES = {
    "kitchen_scales": kitchen_scales,
    "gift_card": gift_card,
    "glue_gun": glue_gun,
    "caulking_gun": caulking_gun,
}
register(SHAPES)
