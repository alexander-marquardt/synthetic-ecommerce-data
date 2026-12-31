"""Perfume, eau de parfum and body oil spray, each in the glass it is sold in (gen#1196).

All are the ``fragrance`` shape; :mod:`care_looks` gives each product one of the looks below.

- **perfume**, **eau de toilette**: a clear flacon of the record's color before its carton. The
  flacon's form, its cap, its emblem and its trim are its line's (:mod:`pack_looks`), and the carton
  carries the same emblem. Each prints its own strength.
- **black parfum**: a wide flacon in black glass, a satin bow round its neck and a dress in gold on
  its front. It is stout enough to stand alone.
- **body oil**: a flat-shouldered glass bottle of oil with a gold spray head under a clear cap,
  before its carton.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools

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
    box_path,
    carton,
    dip_tube,
    drop,
    liquid,
    shone,
    shone_over,
    silhouette,
)

GOLD = "#c9a24a"
CLEAR = "#e6edf0"
#: Half the width of each form of ``kit_packs.FLACONS``, which stands on x = 200.
_HALF = {"block": 86, "disc": 118, "arch": 86, "hexagon": 92, "slim": 58, "wedge": 104, "shield": 92}
#: Half the length of the light in each one's glass foot: a round or a pointed foot is narrow.
_FOOT = {"block": 62, "disc": 36, "arch": 70, "hexagon": 14, "slim": 46, "wedge": 82, "shield": 20}


def _strength(words: str, x: float, y: float, w: float, ink: str) -> list[str]:
    """``EAU DE`` over the word that names the strength."""
    return [_word("EAU DE", x, y - 11, w * 0.62, 12, ink), _word(words.rpartition(" ")[2], x, y + 8, w, 19, ink)]


def flacon(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "block",
    top: str = "block",
    top_color: str = "#2b3440",
    emblem: str = "none",
    trim: str = "#cfd5da",
    strength: str = "EAU DE PARFUM",
) -> list[str]:
    """A clear flacon on its thick glass foot, the scent and the atomizer's tube seen in it, before
    its carton."""
    # deferred: kit_packs registers its shapes with the kit, which may not be loaded yet
    from synthetic_ecommerce_data.domains.retail import kit_packs as packs

    family = packs.FAMILIES["fragrance"]
    drawn = family.forms[form]
    k, wide, lap = 0.86, 184, 46
    half = _HALF[form] * k
    left = 200 - (wide + 2 * half - lap) / 2
    dx, dy = left + wide - lap + half - 200 * k, 356 - 354 * k
    face = left + (wide - 22) / 2  # the middle of the carton's front
    seen = left + (wide - lap) / 2  # the middle of what the flacon leaves in sight
    card = _mix(_tint(fill.base, 0.35), top_color, 0.1)
    ink = _shade(top_color, 0.35)
    x, y, w, h = drawn.panel
    mid = y + h / 2
    bottle = [
        _path(drawn.body, _mix(CLEAR, fill.base, 0.15)),
        # the scent stands inside the wall and above the foot
        f'<g transform="translate(24 34) scale(.88 .84)">{liquid(drawn.body, paint, fill.base)}</g>',
        *dip_tube(200, drawn.mouth, 312, 6),
        f'<path d="{drawn.body}" fill="url(#care-flat)"/>',
        _highlight(drawn.gloss, 7, 0.8),
        _highlight(f"M{200 - _FOOT[form]:g},345 L{200 + _FOOT[form]:g},345", 5, 0.85),
        *shone_over(packs._top(family, drawn, top, top_color, trim)),
        # a small plate, not a white panel, so the scent shows round it
        _path(box_path(x + 8, mid - 27, w - 16, 54, 3), "#ffffff", LW_DETAIL, stroke=trim),
        *([_word(label, 200, mid - 12, w - 28, 18, ink), _word(strength, 200, mid + 11, w - 28, 10, ink)] if label else _strength(strength, 200, mid, w - 30, ink)),
        *packs._lipstick_emblem(emblem, *drawn.mark, trim),
    ]  # fmt: skip
    return [
        LIGHTS,
        _shadow(200, 354, (wide + 2 * half - lap) / 2),
        *carton(left, 42, wide, 314, card, trim),
        f'<circle cx="{face:g}" cy="116" r="32" fill="{fill.base}" stroke="{trim}" stroke-width="4"/>',
        f'<circle cx="{face:g}" cy="116" r="32" fill="url(#care-flat)"/>',
        *packs._lipstick_emblem(emblem, round(face, 1), 116, trim),
        *([_word(label, seen, 180, wide - 80, 20, ink)] if label else ()),
        *_strength(strength, seen, 214, wide - 84, ink),
        f'<g transform="translate({dx:.2f} {dy:.2f}) scale({k:g})">{"".join(bottle)}</g>',
    ]


def black_parfum(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wide flacon in black glass with a satin bow at its neck and a dress in gold on its front."""
    cx = 200
    side = (
        ((34, 116), (70, 120)),
        ((128, 126), (128, 176)),
        ((128, 262), (120, 334)),
        ((117, 357), (98, 357)),
    )
    body = silhouette(cx, (30, 104), side)
    satin = _mix(fill.base, "#6a6872", 0.45)
    dress = (
        f"M{cx - 20},150 Q{cx - 19},164 {cx - 25},172 Q{cx - 18},190 {cx - 15},206 Q{cx - 32},236 {cx - 42},272 "
        f"Q{cx},286 {cx + 42},272 Q{cx + 32},236 {cx + 15},206 Q{cx + 18},190 {cx + 25},172 Q{cx + 19},164 {cx + 20},150 "
        f"Q{cx + 12},170 {cx},170 Q{cx - 12},170 {cx - 20},150 Z"
    )

    def bow(sign: int) -> list[str]:
        def at(*points: tuple[float, float]) -> str:
            return " ".join(f"{cx + sign * x:g},{y:g}" for x, y in points)

        return [
            *shone(f"M{at((4, 112))} C{at((18, 118), (30, 146), (40, 160))} L{at((52, 150))} C{at((42, 136), (26, 118), (6, 108))} Z", satin, "care-flat", 2),
            *shone(f"M{at((0, 108))} C{at((22, 82), (54, 78), (62, 90))} C{at((68, 104), (60, 128), (48, 130))} C{at((32, 130), (14, 118), (0, 108))} Z", satin, "care-flat", 2),
            _line(f"M{at((10, 107))} Q{at((30, 98), (50, 100))} M{at((12, 111))} Q{at((30, 112), (44, 118))}", 1.4, stroke=_shade(satin, 0.6)),
            _highlight(f"M{at((22, 95))} Q{at((40, 86), (52, 90))}", 3, 0.45),
        ]

    return [
        LIGHTS,
        _shadow(cx, 354, 114),
        *shone(body, paint),
        # the light on black glass: a window down its left, a rim down its right, a lit foot
        f'<path d="M{cx - 112},170 Q{cx - 108},140 {cx - 78},133 L{cx - 62},133 Q{cx - 88},150 {cx - 90},184 L{cx - 88},312 L{cx - 106},318 Q{cx - 114},250 {cx - 112},170 Z" fill="#ffffff" fill-opacity=".26"/>',
        _highlight(f"M{cx + 116},176 Q{cx + 117},262 {cx + 110},328", 3.5, 0.45),
        _highlight(f"M{cx - 92},347 L{cx + 92},347", 4, 0.5),
        *shone(dress, GOLD, "care-flat", LW_DETAIL),
        _line(f"M{cx - 15},207 Q{cx},212 {cx + 15},207 M{cx - 8},214 Q{cx - 14},244 {cx - 20},274 M{cx + 8},214 Q{cx + 14},244 {cx + 20},274", 1.3, stroke=_shade(GOLD, 0.5)),
        *([_word(label, cx, 300, 170, 20, _tint(GOLD, 0.4))] if label else ()),
        _word("EAU DE PARFUM", cx, 320, 176, 19, _tint(GOLD, 0.4)),
        # the cap: a facetted black block in a gold collar
        *shone(box_path(cx - 32, 88, 64, 18, 2), GOLD, width=LW_DETAIL),
        *shone(f"M{cx - 40},88 L{cx - 46},76 L{cx - 46},40 L{cx - 36},28 L{cx + 36},28 L{cx + 46},40 L{cx + 46},76 L{cx + 40},88 Z", _tint(fill.base, 0.06)),
        _line(f"M{cx - 46},40 L{cx + 46},40 M{cx - 22},40 L{cx - 26},88 M{cx + 22},40 L{cx + 26},88 M{cx - 22},40 L{cx - 16},28 M{cx + 22},40 L{cx + 16},28", 1.2, ' stroke-opacity=".45"', "#ffffff"),
        _highlight(f"M{cx - 37},46 L{cx - 37},74", 5, 0.5),
        *bow(-1),
        *bow(1),
        *shone(box_path(cx - 11, 98, 22, 22, 5), satin, "care-flat", 2),
    ]  # fmt: skip


def body_oil(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A flat-shouldered glass bottle of dry oil, its gold spray head under a clear cap, before its
    carton."""
    cx, half = 266, 74
    side = (
        ((28, 144), (half - 14, 146)),
        ((half, 148), (half, 164)),
        ((half, 346),),
        ((half, 357), (half - 12, 357)),
    )
    held = (((half - 9, 336),), ((half - 9, 342), (half - 16, 342)))
    body = silhouette(cx, (24, 130), side)
    oil, ink, card = _shade(fill.base, 0.12), "#6b5420", _mix(fill.base, "#c98f5a", 0.42)
    # folds of poured cream across the foot of the carton
    folds = tuple(
        f"M67,{y} C100,{y - 26} 128,{y + 20} 162,{y - 2} C184,{y - 16} 200,{y - 8} 211,{y - 14} L211,347 L67,347 Z"
        for y in (292, 310, 328)
    )
    return [
        LIGHTS,
        _shadow(200, 354, 148),
        *carton(58, 40, 184, 316, card, GOLD),
        *(_path(d, _tint(card, 0.25 + 0.2 * n), 1.2, stroke=_shade(card, 0.2)) for n, d in enumerate(folds)),
        *shone(drop(140, 104, 20), fill.base, "care-flat", LW_DETAIL),
        _word(label or "BODY OIL", 128, 208, 108, 22, _shade(ink, 0.3)),
        _word("SPRAY", 128, 231, 80, 14, _shade(ink, 0.3)),
        # the spray head, its nozzle to the left, and the clear cap over it
        *shone(box_path(cx - 25, 108, 50, 26, 2), GOLD, width=LW_DETAIL),
        *shone(box_path(cx - 17, 74, 34, 36, 5), _tint(GOLD, 0.2), width=LW_DETAIL),
        f'<circle cx="{cx - 9}" cy="88" r="4" fill="{INK}"/>',
        f'<path d="{box_path(cx - 34, 50, 68, 84, 7)}" fill="#eaf2f5" fill-opacity=".4" stroke="{INK}" stroke-width="2.4"/>',
        _highlight(f"M{cx - 26},122 L{cx - 26},64", 5, 0.85),
        _path(body, _mix(CLEAR, fill.base, 0.12)),
        liquid(silhouette(cx, (half - 9, 172), held), paint, oil),
        f'<ellipse cx="{cx}" cy="172" rx="{half - 9}" ry="3.6" fill="{_tint(fill.base, 0.5)}"/>',
        *dip_tube(cx, 138, 334, 6),
        f'<path d="{body}" fill="url(#care-flat)"/>',
        _path(box_path(cx - 52, 212, 104, 82, 3), "#ffffff", LW_DETAIL, stroke=GOLD),
        _word(label or "BODY OIL", cx, 244, 90, 19, ink),
        _word("SPRAY", cx, 268, 60, 12, ink),
        _highlight(f"M{cx - 66},326 L{cx - 66},170 Q{cx - 64},156 {cx - 50},153", 5, 0.85),
        _highlight(f"M{cx - 56},350 L{cx + 56},350", 4, 0.85),
    ]  # fmt: skip


DRAWINGS = {
    "perfume": flacon,
    "eau de toilette": functools.partial(flacon, strength="EAU DE TOILETTE"),
    "black parfum": black_parfum,
    "body oil": body_oil,
}
