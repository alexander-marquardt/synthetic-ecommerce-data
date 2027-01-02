"""Body lotion, shower gel, hand wash, skin tint and face oil, each in its own pack (gen#1196).

All are the ``bottle`` shape of :mod:`kit_packs`; :mod:`care_looks` gives each product one of the
looks below. The record's color is what the bottle holds, seen through a clear or a frosted wall,
or an opaque lotion bottle itself. Its accent colors the closure.

==================  ==============================================  =================
look                the container and its closure                    beside it
==================  ==============================================  =================
body milk, lotions  an opaque waisted bottle under a disc-top cap   nothing
shower gel          a clear bottle standing on its flip cap         nothing
wash pump           a broad clear bottle under a pump               nothing
wash foamer         a clear cylinder under a wide foaming pump      nothing
wash in glass       a square thick-walled glass bottle, a pump      nothing
wash refill         a one-liter bottle under a screw cap            nothing
skin tint           a frosted airless pump in its clear overcap     its carton
face oil            a round glass bottle under a dropper            its carton
==================  ==============================================  =================

A slim face bottle covers well under half of the area, so it stands beside the carton it is sold
in, as a Foundation does.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_care_parts import (
    LIGHTS,
    beads,
    box_path,
    carton,
    dip_tube,
    drop,
    dropper_top,
    leaf,
    liquid,
    pump_head,
    ribbed_collar,
    shone,
    silhouette,
    wrapped_label,
)

STEEL = "#c3cad0"
ROSE_GOLD = "#d3a184"
GOLD = "#c9a24a"
LEAF = "#6f9460"


# --------------------------------------------------------------------------
# Body lotion
# --------------------------------------------------------------------------


def _coconut(cx: float, cy: float) -> list[str]:
    """Half a coconut before its leaves, printed on a lotion made with it."""
    return [
        *(leaf(cx + 12, cy + 6, turn, 48, 7, LEAF) for turn in (-8, -34, -60)),
        f'<circle cx="{cx - 6:g}" cy="{cy:g}" r="29" fill="#7a5234" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<circle cx="{cx - 6:g}" cy="{cy:g}" r="23" fill="#fffdf6" stroke="#b08a62" stroke-width="1.4"/>',
        f'<ellipse cx="{cx - 4:g}" cy="{cy + 2:g}" rx="14" ry="13" fill="#e6dcc8"/>',
        _line(f"M{cx - 32:g},{cy - 6:g} l-4,-2 M{cx - 30:g},{cy + 10:g} l-5,2 M{cx - 20:g},{cy + 25:g} l-2,5", 1.6, stroke="#7a5234"),
    ]


def _sun(cx: float, cy: float) -> list[str]:
    """A sun, printed on a lotion with a sun protection factor."""
    rays = " ".join(
        f"M{cx + 25 * math.cos(a):.1f},{cy + 25 * math.sin(a):.1f} L{cx + 35 * math.cos(a):.1f},{cy + 35 * math.sin(a):.1f}"
        for a in (k * math.pi / 6 for k in range(12))
    )
    return [
        _line(rays, 5, stroke="#f0a02c"),
        f'<circle cx="{cx:g}" cy="{cy:g}" r="19" fill="#f7bd3f" stroke="#c97a17" stroke-width="{LW_DETAIL}"/>',
        _highlight(f"M{cx - 11:g},{cy - 4:g} Q{cx - 8:g},{cy - 11:g} {cx:g},{cy - 12:g}", 3, 0.7),
    ]


def _strawberry(cx: float, cy: float) -> list[str]:
    """Two wild strawberries, printed on a lotion scented with them."""
    out = []
    for dx, dy, k in ((17, 6, 0.8), (-14, 0, 1.0)):
        x, y = cx + dx, cy + dy
        seeds = " ".join(
            f"M{x + sx * k:.1f},{y + sy * k:.1f} l0,{3 * k:.1f}"
            for sx, sy in ((-10, -8), (0, -10), (10, -8), (-5, 1), (6, 1), (0, 11))
        )
        out += [
            _path(f"M{x:g},{y + 30 * k:g} Q{x - 26 * k:g},{y + 6 * k:g} {x - 19 * k:g},{y - 13 * k:g} Q{x:g},{y - 25 * k:g} {x + 19 * k:g},{y - 13 * k:g} Q{x + 26 * k:g},{y + 6 * k:g} {x:g},{y + 30 * k:g} Z", "#cf3340", LW_DETAIL),
            _line(seeds, 1.6, stroke="#f8d98a"),
            *(leaf(x, y - 19 * k, turn, 17 * k, 4.5 * k, LEAF) for turn in (15, 60, 120, 165)),
            _line(f"M{x:g},{y - 19 * k:g} q2,-9 8,-13", 2, stroke="#4f7043"),
        ]
    return out


#: A lotion with no label word -> what its label prints: a drawing, and the words under it.
_PRINTS = {
    "coconut lotion": (_coconut, "BODY LOTION"),
    "sun lotion": (_sun, "SPF 15"),
    "strawberry lotion": (_strawberry, "BODY LOTION"),
}


def _lotion(paint: str, fill: Fill, label: str | None, printed: str | None = None) -> list[str]:
    """A soft opaque bottle, waisted for a wet hand, under a disc-top cap. A body milk has a wave of
    milk printed round its foot; another lotion prints what it is made with."""
    cx = 200
    side = (
        ((92, 88), (106, 120)),
        ((117, 150), (110, 200)),
        ((103, 250), (111, 296)),
        ((114, 332),),
        ((114, 357), (92, 357)),
    )
    body = silhouette(cx, (54, 84), side)
    wave = (
        f"M{cx - 110},302 Q{cx - 76},284 {cx - 36},304 Q{cx + 8},326 {cx + 48},306 Q{cx + 84},288 {cx + 111},300 "
        f"L{cx + 114},332 Q{cx + 114},357 {cx + 92},357 L{cx - 92},357 Q{cx - 114},357 {cx - 114},332 Z"
    )
    cap = f"M{cx - 60},86 L{cx - 57},42 Q{cx - 56},30 {cx - 42},30 L{cx + 42},30 Q{cx + 56},30 {cx + 57},42 L{cx + 60},86 Z"
    draw, words = _PRINTS.get(printed or "", (None, None))
    top, high = (168, 108) if draw is None else (152, 134)
    return [
        LIGHTS,
        _shadow(cx, 354, 106),
        _path(body, paint),
        # the wave is the milk's: paler than the bottle, or a touch darker on a white one
        _path(wave, _mix(fill.base, "#d8c7a8", 0.35) if fill.base.lower() == "#ffffff" else _tint(fill.base, 0.55), 0, stroke="none"),
        _line(wave.split(" L")[0], 2, ' stroke-opacity=".5"', _shade(fill.base, 0.35)),
        f'<path d="{body}" fill="url(#care-round)" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>',
        *shone(cap, fill.accent),
        # the disc that tips open, its thumb dent, and the seam where the cap screws on
        _path(f"M{cx - 42},30 Q{cx},20 {cx + 42},30 Q{cx},39 {cx - 42},30 Z", _tint(fill.accent, 0.3), LW_DETAIL),
        _line(f"M{cx - 59},72 Q{cx},80 {cx + 59},72", 1.4, ' stroke-opacity=".6"', _shade(fill.accent, 0.6)),
        _highlight(f"M{cx - 44},44 L{cx - 46},64", 5, 0.5),
        *wrapped_label(cx, 104, top, high, label, 32, inset=8),
        *(draw(cx, top + 56) if draw else ()),
        *([_word(words, cx, top + 116, 156, 21, "#4a4038")] if words else ()),
        _highlight(f"M{cx - 92},158 Q{cx - 98},124 {cx - 72},104", 8, 0.75),
        _highlight(f"M{cx - 99},310 Q{cx - 101},330 {cx - 94},340", 5, 0.6),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Shower gel
# --------------------------------------------------------------------------


def shower_gel(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A clear bottle standing on its wide flip cap, the gel in it holding a few bubbles."""
    cx = 200
    side = (((106, 28), (112, 64)), ((117, 128), (109, 206)), ((103, 262), (92, 300)))
    held = (((110, 128), (102, 206)), ((97, 258), (87, 300)))
    cap = _shade(fill.base, 0.42) if fill.accent.lower() == "#ffffff" else fill.accent
    air = ((132, 92, 5), (150, 78, 3), (262, 88, 6), (276, 112, 3.5), (244, 74, 3), (118, 118, 3), (286, 262, 4), (124, 276, 4), (146, 286, 2.6), (262, 284, 5), (212, 82, 2.6), (184, 92, 4))
    return [
        LIGHTS,
        _shadow(cx, 354, 96),
        _path(silhouette(cx, (66, 28), side), _tint(fill.base, 0.62)),
        liquid(silhouette(cx, (104, 58), held), paint, fill.base),
        f'<ellipse cx="{cx}" cy="58" rx="104" ry="5" fill="{_tint(fill.base, 0.4)}"/>',
        *beads(air),
        f'<path d="{silhouette(cx, (66, 28), side)}" fill="url(#care-round)"/>',
        *shone(f"M{cx - 95},296 L{cx + 95},296 Q{cx + 101},298 {cx + 100},308 L{cx + 96},346 Q{cx + 94},357 {cx + 82},357 L{cx - 82},357 Q{cx - 94},357 {cx - 96},346 L{cx - 100},308 Q{cx - 101},298 {cx - 95},296 Z", cap),
        # the lid's seam, its hinge line and the lip a thumb lifts
        _line(f"M{cx - 98},322 Q{cx},330 {cx + 98},322", 1.8, stroke=_shade(cap, 0.55)),
        _path(f"M{cx - 24},326 Q{cx},340 {cx + 24},326 Z", _shade(cap, 0.3), LW_DETAIL),
        _highlight(f"M{cx - 84},306 L{cx - 81},340", 5, 0.45),
        *wrapped_label(cx, 109, 120, 124, label, 27, inset=11),
        _highlight(f"M{cx - 98},112 Q{cx - 100},62 {cx - 80},42", 8, 0.75),
        _highlight(f"M{cx + 99},84 Q{cx + 98},62 {cx + 90},48", 3.5, 0.5),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Hand wash
# --------------------------------------------------------------------------


def wash_pump(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A broad clear bottle of hand wash under a pump, its tube standing in the wash."""
    cx = 200
    side = (((44, 124), (82, 126)), ((124, 130), (124, 170)), ((124, 330),), ((124, 357), (98, 357)))
    held = (((117, 162), (117, 176)), ((117, 326),), ((117, 349), (96, 349)))
    body = silhouette(cx, (40, 114), side)
    air = ((108, 182, 4), (122, 172, 2.6), (290, 186, 5), (278, 172, 3), (304, 206, 3), (98, 330, 3), (296, 334, 4))
    return [
        LIGHTS,
        _shadow(cx, 354, 118),
        _path(body, _tint(fill.base, 0.62)),
        liquid(silhouette(cx, (110, 150), held), paint, fill.base),
        f'<ellipse cx="{cx}" cy="150" rx="110" ry="5.5" fill="{_tint(fill.base, 0.4)}"/>',
        *dip_tube(cx, 118, 344),
        *beads(air),
        f'<path d="{body}" fill="url(#care-round)"/>',
        *pump_head(cx, 120, fill.accent, 42, 104),
        *wrapped_label(cx, 124, 194, 116, label, 31, inset=12),
        _highlight(f"M{cx - 111},186 Q{cx - 112},148 {cx - 82},138", 7, 0.8),
        _highlight(f"M{cx - 88},352 L{cx + 88},352", 3, 0.7),
    ]  # fmt: skip


def wash_foamer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A foaming hand wash: a thin wash under its froth in a clear cylinder, and the wide pump head
    that mixes it with air."""
    cx = 200
    side = (((112, 128), (116, 142)), ((116, 340),), ((116, 357), (102, 357)))
    held = (((109, 336),), ((109, 349), (98, 349)))
    body = silhouette(cx, (70, 126), side)
    froth = tuple((98 + 12.6 * k, 176 - 5 * (k % 3), 9 + 2 * (k % 2)) for k in range(17))
    dome = f"M{cx - 104},56 Q{cx - 104},46 {cx - 90},45 L{cx - 58},42 Q{cx - 46},28 {cx},28 Q{cx + 58},28 {cx + 60},70 L{cx - 58},70 Q{cx - 62},60 {cx - 74},60 L{cx - 92},61 L{cx - 92},70 L{cx - 104},70 Z"
    return [
        LIGHTS,
        _shadow(cx, 354, 112),
        _path(body, _tint(fill.base, 0.7)),
        liquid(silhouette(cx, (109, 176), held), paint, fill.base),
        *dip_tube(cx, 126, 344),
        *(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="#ffffff" stroke="{_shade(fill.base, 0.2)}" stroke-width="1"/>' for x, y, r in froth),
        f'<path d="{body}" fill="url(#care-round)"/>',
        *shone(box_path(cx - 26, 68, 52, 24), _tint(fill.accent, 0.15), width=LW_DETAIL),
        *shone(dome, fill.accent, "care-flat"),
        _highlight(f"M{cx - 40},42 Q{cx - 20},35 {cx + 14},36", 4, 0.55),
        *ribbed_collar(cx, 88, 74, 40, fill.accent),
        *wrapped_label(cx, 116, 204, 108, label, 30, inset=12),
        _highlight(f"M{cx - 104},194 L{cx - 104},150", 7, 0.8),
        _highlight(f"M{cx - 88},352 L{cx + 88},352", 3, 0.7),
    ]  # fmt: skip


def wash_in_glass(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A square glass bottle kept and refilled, its wall and foot thick, under a metal pump."""
    cx = 200
    side = (((42, 126), (100, 126)), ((120, 128), (120, 146)), ((120, 346),), ((120, 357), (108, 357)))
    held = (((106, 330),), ((106, 338), (98, 338)))
    body = silhouette(cx, (38, 114), side)
    return [
        LIGHTS,
        _shadow(cx, 354, 116),
        _path(body, _mix("#dfe9ea", fill.base, 0.16)),
        liquid(silhouette(cx, (106, 156), held), paint, fill.base),
        f'<ellipse cx="{cx}" cy="156" rx="106" ry="4" fill="{_tint(fill.base, 0.4)}"/>',
        *dip_tube(cx, 118, 334),
        # the far edge of the square, and the light caught in the foot
        f'<path d="M{cx + 92},130 L{cx + 117},140 L{cx + 117},350 L{cx + 92},338 Z" fill="#000000" fill-opacity=".13"/>',
        f'<path d="{body}" fill="url(#care-flat)"/>',
        *pump_head(cx, 120, _mix(fill.accent, "#8d9299", 0.35), 40, 100),
        *wrapped_label(cx, 96, 196, 104, label, 27, tilt=0.02),
        _highlight(f"M{cx - 112},318 L{cx - 112},148 Q{cx - 110},136 {cx - 96},133", 6, 0.85),
        _highlight(f"M{cx - 98},348 L{cx + 98},348", 5, 0.85),
        _highlight(f"M{cx + 111},176 L{cx + 111},310", 2.5, 0.6),
    ]  # fmt: skip


def _loop_arrows(cx: float, cy: float, r: float, color: str) -> list[str]:
    """Three arrows chasing round a ring: the bottle is made of recycled plastic."""
    out = []
    for k in range(3):
        a, b = math.radians(120 * k - 80), math.radians(120 * k + 5)
        x0, y0, x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
        out.append(_line(f"M{x0:.1f},{y0:.1f} A{r:g},{r:g} 0 0 1 {x1:.1f},{y1:.1f}", 4, stroke=color))
        out.append(f'<path transform="translate({x1:.1f} {y1:.1f}) rotate({120 * k + 98})" d="M-1,-7 L10,0 L-1,7 Z" fill="{color}"/>')
    return out


def wash_refill(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A liter of hand wash to pour into a pump bottle: a tall-shouldered bottle pinched at its grip,
    under a screw cap."""
    cx = 200
    side = (
        ((50, 98), (88, 102)),
        ((116, 106), (116, 140)),
        ((116, 162), (106, 178)),
        ((102, 192), (110, 208)),
        ((116, 220), (116, 236)),
        ((116, 334),),
        ((116, 357), (94, 357)),
    )
    held = (((110, 162), (100, 178)), ((95, 192), (103, 208)), ((110, 220), (110, 236)), ((110, 330),), ((110, 349), (92, 349)))
    body = silhouette(cx, (44, 82), side)
    return [
        LIGHTS,
        _shadow(cx, 354, 110),
        _path(body, _mix(_tint(fill.base, 0.4), "#b9c4b4", 0.35)),
        liquid(silhouette(cx, (110, 132), held), paint, fill.base),
        f'<ellipse cx="{cx}" cy="132" rx="110" ry="5" fill="{_tint(fill.base, 0.6)}"/>',
        f'<path d="{body}" fill="url(#care-round)"/>',
        *ribbed_collar(cx, 30, 52, 56, fill.accent),
        _path(f"M{cx - 50},32 Q{cx},22 {cx + 50},32 Q{cx},41 {cx - 50},32 Z", _tint(fill.accent, 0.3), LW_DETAIL),
        # the ribs of the grip on both sides
        *(_line(f"M{cx + s * 101},{y} L{cx + s * 84},{y}", 2.4, ' stroke-opacity=".4"', _shade(fill.base, 0.5)) for s in (-1, 1) for y in (174, 184, 194, 204)),
        *_loop_arrows(cx, 172, 22, _shade(fill.accent, 0.1)),
        *wrapped_label(cx, 116, 218, 104, label, 44, inset=12),
        _highlight(f"M{cx - 102},154 Q{cx - 104},118 {cx - 78},113", 7, 0.8),
        _highlight(f"M{cx - 86},352 L{cx + 86},352", 3, 0.7),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Skin tint and face oil
# --------------------------------------------------------------------------


def skin_tint(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A frosted airless bottle of tinted gel, its small pump inside a clear overcap, before a carton
    that shows a swipe of the tint."""
    cx, half = 274, 58
    card = "#f7efe8"
    side = (((half, 140), (half, 150)), ((half, 344),), ((half, 357), (half - 12, 357)))
    held = (((half - 9, 338),), ((half - 9, 345), (half - 15, 345)))
    body = silhouette(cx, (half - 8, 140), side)
    over = silhouette(cx, (half - 16, 58), (((half - 3, 58), (half - 3, 74)), ((half - 3, 140),)))
    # a finger's swipe of gel: a round start, then streaks that thin out up to the right
    swipe = "M92,206 C74,192 84,164 106,146 C130,124 162,96 204,78 C196,92 186,98 178,106 C192,102 202,100 212,102 C194,112 184,120 174,130 C186,128 194,130 200,134 C172,146 150,168 134,190 C122,208 104,216 92,206 Z"
    return [
        LIGHTS,
        _shadow(200, 354, 148),
        *carton(64, 40, 186, 316, card, ROSE_GOLD),
        *shone(swipe, fill.base, "care-flat", LW_DETAIL),
        _highlight("M97,184 Q118,148 172,110 M108,194 Q130,156 176,128", 4, 0.5),
        _word(label or "SKIN TINT", 142, 246, 116, 21, "#6b4a3a"),
        _line("M112,268 L172,268", 2, stroke=ROSE_GOLD),
        # the pump inside its overcap
        *pump_head(cx, 142, STEEL, 34, 40, 0.72),
        f'<path d="{over}" fill="#eaf2f5" fill-opacity=".42" stroke="{INK}" stroke-width="2.4"/>',
        _highlight(f"M{cx - 42},128 L{cx - 42},80 Q{cx - 41},68 {cx - 32},66", 5, 0.85),
        _path(body, _mix("#eef2f2", fill.base, 0.3)),
        liquid(silhouette(cx, (half - 9, 162), held), paint, fill.base),
        f'<path d="{body}" fill="url(#care-round)"/>',
        *shone(box_path(cx - half - 1, 140, 2 * half + 2, 13, 3), ROSE_GOLD, width=LW_DETAIL),
        _word(label or "SKIN TINT", cx, 246, 86, 15, "#4a3428"),
        _line(f"M{cx - 24},262 L{cx + 24},262", 1.6, stroke="#4a3428"),
        _highlight(f"M{cx - 44},182 L{cx - 44},326", 6, 0.6),
    ]  # fmt: skip


def face_oil(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A round glass bottle of face oil under a dropper, its pipette standing in the oil, before a
    carton printed with a sprig."""
    cx, half = 270, 70
    side = (
        ((26, 168), (44, 174)),
        ((half, 182), (half, 214)),
        ((half, 338),),
        ((half, 357), (half - 16, 357)),
    )
    held = (((half - 7, 206), (half - 7, 218)), ((half - 7, 332),), ((half - 7, 345), (half - 18, 345)))
    body = silhouette(cx, (24, 146), side)
    stem = "M116,214 Q142,168 146,84"
    card = "#f1e8d2"
    return [
        LIGHTS,
        _shadow(200, 354, 148),
        *carton(58, 40, 190, 316, card, GOLD),
        _line(stem, 3, stroke="#5b6b3c"),
        *(leaf(119 + 4.3 * k, 204 - 18 * k, side_ + 3 * k, 38 - 2 * k, 8, LEAF if side_ > -90 else "#87a86c") for k in range(6) for side_ in (-30, -160)),
        leaf(146, 86, -92, 32, 7, LEAF),
        *shone(drop(188, 160, 13), fill.base, "care-flat", LW_DETAIL),
        _word(label or "FACE OIL", 134, 250, 104, 22, "#4d4a2a"),
        _line("M104,271 L164,271", 2, stroke=GOLD),
        _path(body, "#e4ecea"),
        liquid(silhouette(cx, (half - 14, 200), held), paint, fill.base),
        f'<ellipse cx="{cx}" cy="200" rx="{half - 14}" ry="4" fill="{_tint(fill.base, 0.45)}"/>',
        # the glass pipette, with oil drawn up inside it
        _path(f"M{cx - 6},150 L{cx - 6},312 L{cx - 2},326 L{cx + 2},326 L{cx + 6},312 L{cx + 6},150 Z", _tint(fill.base, 0.55), 1.2),
        f'<path d="{body}" fill="url(#care-round)"/>',
        *dropper_top(cx, 156, 31, "#2e2b2a", GOLD),
        *wrapped_label(cx, half, 238, 78, None, inset=8),
        _word(label or "FACE OIL", cx, 280, 104, 18, "#4d4a2a"),
        _line(f"M{cx - 26},296 L{cx + 26},296", 1.6, stroke=GOLD),
        _highlight(f"M{cx - 58},230 Q{cx - 58},202 {cx - 40},191", 6, 0.85),
        _highlight(f"M{cx - 48},350 L{cx + 48},350", 3.5, 0.85),
    ]  # fmt: skip


DRAWINGS = {
    "body milk": _lotion,
    **{name: functools.partial(_lotion, printed=name) for name in _PRINTS},
    "shower gel": shower_gel,
    "wash pump": wash_pump,
    "wash foamer": wash_foamer,
    "wash in glass": wash_in_glass,
    "wash refill": wash_refill,
    "skin tint": skin_tint,
    "face oil": face_oil,
}
