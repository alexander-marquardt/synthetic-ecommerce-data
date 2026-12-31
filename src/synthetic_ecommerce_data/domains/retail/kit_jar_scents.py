"""Bath salts, scented candles and reed diffusers, each in the glass it is sold in (gen#1196).

All are the ``jar`` shape of :mod:`kit`, and :mod:`jar_goods_looks` picks the look named here from a
product's type and title. The record's color is the salts', the wax's or the scented oil's, seen
through the glass; a potted candle's is its stoneware.

================  =====================================================================
look              what is drawn
================  =====================================================================
bath salts        colored crystals in a jar of the line's form, lid and emblem
                  (:mod:`pack_looks`); lavender buds in the lavender soak
jar candle        a glass tumbler of wax, its wick lit
three-wick        a wide low glass with three lit wicks
votive set        three frosted votives in their open box, tied with a ribbon
pot candle        wax in a glazed stoneware pot
pillar candle     a hand-poured pillar with its drips, on a glass dish
candle trio       a kit of three jar candles
reed diffuser     a glass bottle with eight rattan reeds, before its carton
================  =====================================================================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import random
import re

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _panel,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_dry_jar_parts import (
    CLEAR,
    LIGHTS,
    Mark,
    box,
    chunk,
    disc,
    glazed,
    grain,
    grained,
    lit,
    paler,
    shell,
    shines,
    wrapped,
)

GOLD = "#c9a24a"

# --- bath salts --------------------------------------------------------------------------

_crystal, _glint = chunk(5.4), chunk(2.6)


def _salt_form(form: str, inset: float) -> tuple[str, float]:
    """The outline of a bath salt jar of one of ``kit_packs.JARS``' forms, drawn ``inset`` inside
    its glass, and half the width its label wraps."""
    cx, top, foot = 200, 118 + 2.4 * inset, 356 - 1.6 * inset
    i = inset
    if form == "bowl":
        half = 146 - i
        n = 104 - i
        d = f"M{cx - n:g},{top:g} L{cx + n:g},{top:g} L{cx + n:g},{130 + i:g} Q{cx + half - 4:g},{130 + i:g} {cx + half:g},{164 + i:g} C{cx + half + 4:g},{270 - i:g} {cx + half - 28:g},{foot:g} {cx + 62:g},{foot:g} L{cx - 62:g},{foot:g} C{cx - half + 28:g},{foot:g} {cx - half - 4:g},{270 - i:g} {cx - half:g},{164 + i:g} Q{cx - half + 4:g},{130 + i:g} {cx - n:g},{130 + i:g} Z"
        return d, 142
    if form == "taper":
        n, half, low = 104 - i, 144 - i, 112 - i
        return f"M{cx - n:g},{top:g} L{cx + n:g},{top:g} L{cx + n:g},{130 + i:g} Q{cx + half:g},{130 + i:g} {cx + half:g},{160 + i:g} L{cx + low:g},{foot:g} L{cx - low:g},{foot:g} L{cx - half:g},{160 + i:g} Q{cx - half:g},{130 + i:g} {cx - n:g},{130 + i:g} Z", 124
    if form == "footed":
        half = 122 - i
        glass = f"M{cx - 104:g},{top:g} L{cx + 104:g},{top:g} Q{cx + half:g},{top:g} {cx + half:g},140 L{cx + half:g},318 Q{cx + half:g},332 {cx + 136:g},338 L{cx + 136:g},{foot:g} L{cx - 136:g},{foot:g} L{cx - 136:g},338 Q{cx - half:g},332 {cx - half:g},318 L{cx - half:g},140 Q{cx - half:g},{top:g} {cx - 104:g},{top:g} Z"
        return (box(cx - half, top, 2 * half, 326 - top, 16) if i else glass), 122
    if form == "apothecary":
        return shell(cx, 100 - i, 148 - i, top, 130 + i, 214, foot, 74), 146
    halves = {"wide": (134, 40), "tall": (118, 24), "squat": (152, 34)}
    half, r = halves[form]
    if form == "squat":
        return shell(cx, 104 - i, half - i, top, 130 + i, 160, foot, r), half
    return box(cx - half + i, top, 2 * (half - i), foot - top, r - 0.6 * i), half


def _lavender(cx: float, foot: float, height: float, spread: int = 1) -> list[str]:
    """Printed stems of lavender, tied at the foot."""
    out = []
    for turn in (-20 * spread, 0, 20 * spread):
        buds = "".join(
            f'<ellipse cx="{side * 4.6:g}" cy="{-height + 6 + k * 7.5:g}" rx="4.4" ry="5.6" transform="rotate({side * 24} {side * 4.6:g} {-height + 6 + k * 7.5:g})" fill="{"#8a6bb5" if (k + side) % 3 else "#6d4f99"}" stroke="#4a3570" stroke-width=".8"/>'
            for k in range(6)
            for side in (-1, 1)
        )
        out.append(
            f'<g transform="translate({cx:g} {foot:g}) rotate({turn})">'
            f'<path d="M0,0 L0,{-height:g}" fill="none" stroke="#6f8a52" stroke-width="2.4"/>{buds}</g>'
        )
    return out


def _over(element: str, light: str) -> str:
    """The light ``light`` on one element of a lid."""
    lighted = re.sub(r'fill="[^"]*"', f'fill="url(#{light})"', element, count=1)
    return re.sub(r' stroke="[^"]*"| stroke-width="[^"]*"', "", lighted)


def bath_salts(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "wide",
    top: str = "ribbed",
    top_color: str = "#2b3440",
    emblem: str = "none",
    trim: str = "#cfd5da",
    buds: bool = False,
) -> list[str]:
    """A jar of bath salt crystals. Its form, lid and emblem are its line's (:mod:`pack_looks`)."""
    # deferred: kit_packs registers its shapes with the kit, which may not be loaded yet
    from synthetic_ecommerce_data.domains.retail import kit_packs as packs

    cx = 200
    glass, wide = _salt_form(form, 0)
    held, _ = _salt_form(form, 7)
    marks: tuple[tuple[str, Mark], ...] = (("#ffffff", _glint), (_tint(paint, 0.62), _crystal), (_tint(paint, 0.35), _crystal), (_shade(paint, 0.2), _crystal), (_tint(paint, 0.8), _crystal))
    if buds:
        marks = (*marks, ("#5b3f86", chunk(4)), ("#7d8f5c", _glint))
    lid = packs.LIDS[top](120, 92, top_color, trim)
    lines = [e for e in lid if 'fill="none"' in e]
    return [
        LIGHTS,
        _shadow(cx, 354, wide),
        _path(glass, CLEAR),
        *grained(held, paint, grain(f"salt-{'bud-' if buds else ''}{paint[1:]}", 60, 8, marks, 8)),
        *glazed(glass),
        *(e for e in lid if e not in lines),
        *(_over(e, "jar-round") for e in lid if e not in lines),
        *lines,
        *wrapped(cx, wide, 196, 92, label, 38, inset=10),
        *(_lavender(cx, 284, 72) if label is None else []),
        *packs._lipstick_emblem(emblem, cx, 318, trim),
        _highlight(f"M{cx - wide + 18:g},186 L{cx - wide + 18:g},158 Q{cx - wide + 20:g},142 {cx - wide + 34:g},138", 6, 0.75),
        _highlight(f"M{cx - 56:g},349 L{cx + 56:g},349", 3, 0.7),
    ]  # fmt: skip


# --- candles -----------------------------------------------------------------------------

_GLOW = (
    '<radialGradient id="jar-glow" cx=".5" cy=".5" r=".5">'
    '<stop offset="0" stop-color="#ffd87a" stop-opacity=".8"/>'
    '<stop offset="1" stop-color="#ffd87a" stop-opacity="0"/></radialGradient>'
)


def _flame(cx: float, foot: float, s: float = 1) -> list[str]:
    """A lit wick standing in the wax at ``foot``, with its glow."""

    def tongue(half: float, y0: float, tip: float) -> str:
        return (
            f"M{cx:g},{y0:g} Q{cx - half * 1.3:g},{y0 - 2 * s:g} {cx - half:g},{y0 - 16 * s:g} "
            f"Q{cx - half * 0.5:g},{y0 - 28 * s:g} {cx + 1:g},{tip:g} "
            f"Q{cx + half * 0.7:g},{y0 - 26 * s:g} {cx + half:g},{y0 - 15 * s:g} Q{cx + half * 1.2:g},{y0 - 2 * s:g} {cx:g},{y0:g} Z"
        )

    y = foot - 9 * s
    return [
        f'<ellipse cx="{cx:g}" cy="{y - 16 * s:g}" rx="{30 * s:g}" ry="{34 * s:g}" fill="url(#jar-glow)"/>',
        _line(f"M{cx:g},{foot:g} L{cx:g},{y - 6 * s:g}", 3.2, stroke="#3a3128"),
        _path(tongue(9 * s, y, y - 44 * s), "#f6a02c", 1.2, stroke="#c4691a"),
        _path(tongue(4.6 * s, y - 2 * s, y - 27 * s), "#fff0b0", 0, stroke="none"),
    ]


def _emblem(cx: float, cy: float) -> list[str]:
    """A printed flame in a ring, on the label of a candle that has no label word."""
    return [
        f'<g transform="translate({cx * 0.2:g} {cy * 0.2:g}) scale(.8)">',
        f'<circle cx="{cx:g}" cy="{cy:g}" r="30" fill="none" stroke="{GOLD}" stroke-width="2.4"/>',
        _path(f"M{cx:g},{cy + 18:g} Q{cx - 18:g},{cy + 14:g} {cx - 12:g},{cy - 4:g} Q{cx - 6:g},{cy - 12:g} {cx + 2:g},{cy - 22:g} Q{cx + 5:g},{cy - 10:g} {cx + 12:g},{cy - 2:g} Q{cx + 17:g},{cy + 14:g} {cx:g},{cy + 18:g} Z", "#ee8f2c", 1.2),
        _path(f"M{cx:g},{cy + 17:g} Q{cx - 9:g},{cy + 13:g} {cx - 5:g},{cy + 4:g} L{cx + 1:g},{cy - 6:g} L{cx + 6:g},{cy + 5:g} Q{cx + 9:g},{cy + 14:g} {cx:g},{cy + 17:g} Z", "#fff0b0", 0, stroke="none"),
        "</g>",
    ]  # fmt: skip


def _titled(cx: float, y: float, h: float, w: float, label: str | None, scent: str, size: float) -> list[str]:
    """What a paper label ``h`` tall from ``y`` prints: the product's word, or the flame where it has
    none, over the scent."""
    high = 0.42 if scent else 0.5
    word = [_word(label, cx, y + h * high, w, size)] if label else _emblem(cx, y + h * high)
    return [*word, *([_word(scent, cx, y + h * 0.78, w, h * 0.18, "#5a5f66")] if scent else [])]


def _tumbler(
    cx: float, half: float, top: float, foot: float, wax: str, level: float,
    wicks: tuple[float, ...] = (0,), s: float = 1,
) -> list[str]:  # fmt: skip
    """A glass tumbler of wax, open at its rim, with a lit wick at each of ``wicks``."""
    ry, wall, r = round(half * 0.12, 1), 7 * s, 22 * s
    outer = (
        f"M{cx - half:g},{top:g} L{cx - half:g},{foot - r:g} Q{cx - half:g},{foot:g} {cx - half + r:g},{foot:g} "
        f"L{cx + half - r:g},{foot:g} Q{cx + half:g},{foot:g} {cx + half:g},{foot - r:g} L{cx + half:g},{top:g} "
        f"A{half:g},{ry:g} 0 0 1 {cx - half:g},{top:g} Z"
    )
    inner, sy = half - wall, round(ry * 0.92, 1)
    held = (
        f"M{cx - inner:g},{level:g} L{cx - inner:g},{foot - 16 * s - r:g} Q{cx - inner:g},{foot - 16 * s:g} {cx - inner + r:g},{foot - 16 * s:g} "
        f"L{cx + inner - r:g},{foot - 16 * s:g} Q{cx + inner:g},{foot - 16 * s:g} {cx + inner:g},{foot - 16 * s - r:g} L{cx + inner:g},{level:g} Z"
    )
    return [
        # the far wall of the glass, then the near one with the wax in it
        disc(cx, top, half, ry, _shade(CLEAR, 0.08), 3),
        _path(outer, CLEAR),
        *lit(held, wax, width=1.2),
        disc(cx, level, inner, sy, _tint(wax, 0.3), 1.2),
        disc(cx, level + 0.5, inner * 0.74, sy * 0.68, _tint(wax, 0.55), 0.8),
        *(e for w in wicks for e in _flame(cx + w, level, s)),
        f'<path d="{outer}" fill="url(#jar-round)" fill-opacity=".75"/>',
        _line(f"M{cx - half:g},{top:g} A{half:g},{ry:g} 0 0 0 {cx + half:g},{top:g}", 2.6),
        _highlight(f"M{cx - half + 13 * s:g},{top + 26 * s:g} L{cx - half + 13 * s:g},{foot - 40 * s:g}", 6 * s, 0.7),
        _highlight(f"M{cx + half - 10 * s:g},{top + 22 * s:g} L{cx + half - 10 * s:g},{foot - 60 * s:g}", 2.6 * s, 0.5),
        _highlight(f"M{cx - half + r + 6:g},{foot - 7 * s:g} L{cx + half - r - 6:g},{foot - 7 * s:g}", 3.4 * s, 0.75),
    ]


def _dress(cx: float, half: float, y: float, h: float, label: str | None, scent: str, size: float = 40) -> list[str]:
    """A candle's paper label with its gold rule."""
    rule = f"M{cx - half * 0.62:g},{y + 16:g} Q{cx:g},{y + 16 + half * 0.05:g} {cx + half * 0.62:g},{y + 16:g}"
    return [
        *wrapped(cx, half, y, h, None, inset=half * 0.2),
        _line(rule, 1.8, stroke=GOLD),
        *_titled(cx, y + half * 0.08, h, half * 1.42, label, scent, size),
    ]


def jar_candle(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A scented candle poured into a glass tumbler, lit."""
    cx, half = 200, 126
    return [
        LIGHTS,
        _GLOW,
        _shadow(cx, 354, 126),
        *_tumbler(cx, half, 66, 356, paint, 150),
        *_dress(cx, half, 196, 104, label, scent),
    ]


def three_wick(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A wide low glass of wax with three lit wicks."""
    cx, half = 200, 166
    return [
        LIGHTS,
        _GLOW,
        _shadow(cx, 350, 166),
        *_tumbler(cx, half, 106, 352, paint, 180, (-78, 0, 78)),
        *_dress(cx, half, 220, 90, label, scent, 44),
    ]


def _bow(cx: float, cy: float, satin: str) -> list[str]:
    """A satin bow with its two tails."""
    loops = (
        f"M{cx:g},{cy:g} C{cx - 26:g},{cy - 36:g} {cx - 66:g},{cy - 32:g} {cx - 58:g},{cy:g} C{cx - 62:g},{cy + 26:g} {cx - 26:g},{cy + 26:g} {cx:g},{cy:g} Z",
        f"M{cx:g},{cy:g} C{cx + 26:g},{cy - 36:g} {cx + 66:g},{cy - 32:g} {cx + 58:g},{cy:g} C{cx + 62:g},{cy + 26:g} {cx + 26:g},{cy + 26:g} {cx:g},{cy:g} Z",
    )
    tails = f"M{cx - 4:g},{cy + 4:g} L{cx - 38:g},{cy + 56:g} L{cx - 22:g},{cy + 52:g} L{cx - 14:g},{cy + 62:g} L{cx + 4:g},{cy + 8:g} L{cx + 16:g},{cy + 62:g} L{cx + 24:g},{cy + 52:g} L{cx + 40:g},{cy + 56:g} L{cx + 6:g},{cy + 4:g} Z"
    return [
        _path(tails, _shade(satin, 0.14), LW_DETAIL),
        *(e for d in loops for e in lit(d, satin, width=LW_DETAIL)),
        _line(f"M{cx - 12:g},{cy - 2:g} Q{cx - 30:g},{cy - 14:g} {cx - 44:g},{cy - 10:g} M{cx + 12:g},{cy - 2:g} Q{cx + 30:g},{cy - 14:g} {cx + 44:g},{cy - 10:g}", 1.4, stroke=_shade(satin, 0.4)),
        *lit(box(cx - 10, cy - 11, 20, 22, 6), satin, width=LW_DETAIL),
    ]  # fmt: skip


def votive_set(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """Three votives in frosted glass, standing in their open box, its front tied with a ribbon."""
    card, satin, frost = "#4d6672", "#d9b56a", paler(paint, 0.45)
    votives = []
    for cx in (98, 200, 302):
        votives += [
            f'<g class="item">{"".join(_tumbler(cx, 46, 104, 250, frost, 128, s=0.62))}</g>',
        ]
    return [
        LIGHTS,
        _GLOW,
        _shadow(200, 352, 168),
        # the lid's lining stands open behind, over the box's inside
        *lit(box(36, 44, 328, 190, 4), _tint(card, 0.25), "jar-flat"),
        _path(box(48, 56, 304, 170, 2), _tint(card, 0.72), LW_DETAIL),
        _path(box(36, 190, 328, 40), _shade(card, 0.45), LW_DETAIL),
        *votives,
        *lit(box(32, 218, 336, 134, 4), card, "jar-flat"),
        _highlight("M42,228 L42,338", 4, 0.4),
        *lit(box(32, 318, 336, 20), satin, width=LW_DETAIL),
        *_panel(52, 234, 150, 72, None),
        *_titled(127, 234, 72, 136, label, scent, 34),
        *lit(box(268, 218, 22, 134), satin, width=LW_DETAIL),
        *_bow(279, 274, satin),
    ]  # fmt: skip


def pot_candle(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """Wax poured into a glazed stoneware pot that is a plant pot once it burns down."""
    cx, top, foot, wax = 200, 104, 354, "#f3ead6"
    pot = f"M{cx - 126},146 L{cx + 126},146 L{cx + 104},338 Q{cx + 102},{foot} {cx + 86},{foot} L{cx - 86},{foot} Q{cx - 102},{foot} {cx - 104},338 Z"
    rim = f"M{cx - 140},{top} A140,20 0 0 0 {cx + 140},{top} L{cx + 137},148 A137,20 0 0 1 {cx - 137},148 Z"
    marks = ((_shade(paint, 0.45), chunk(1.2)), (_shade(paint, 0.25), chunk(1)), (_tint(paint, 0.4), chunk(1)))
    return [
        LIGHTS,
        _GLOW,
        _shadow(cx, 352, 116),
        *grained(pot, paint, grain(f"stoneware-{paint[1:]}", 70, 7, marks, 3), 3),
        f'<path d="{pot}" fill="url(#jar-round)" stroke="{INK}" stroke-width="3"/>',
        disc(cx, top, 140, 20, _shade(paint, 0.3), 3),
        disc(cx, top + 5, 124, 14.5, wax, 1.4),
        disc(cx, top + 6, 84, 9, _tint(wax, 0.6), 0.8),
        *_flame(cx, top + 6, 1.15),
        *lit(rim, _tint(paint, 0.12)),
        _line(f"M{cx - 136},158 A137,20 0 0 0 {cx + 136},158", 5, ' stroke-opacity=".25"', "#000000"),
        *wrapped(cx, 116, 206, 84, None, inset=22),
        *_titled(cx, 214, 84, 172, label, scent, 42),
        # the unglazed clay at the foot
        _path(f"M{cx - 105.5:g},326 A106,12 0 0 0 {cx + 105.5:g},326 L{cx + 104},338 Q{cx + 102},{foot} {cx + 86},{foot} L{cx - 86},{foot} Q{cx - 102},{foot} {cx - 104},338 Z", "#b58a63", LW_DETAIL),
        _highlight(f"M{cx - 126},118 Q{cx - 116},126 {cx - 88},130", 4, 0.6),
        _highlight(f"M{cx - 110},188 L{cx - 98},306", 6, 0.55),
    ]  # fmt: skip


def pillar_candle(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A hand-poured beeswax pillar with its drips, on a glass dish."""
    cx, half, top, foot = 200, 104, 84, 326
    body = f"M{cx - half},{top} L{cx - half},{foot} A{half},16 0 0 0 {cx + half},{foot} L{cx + half},{top} Z"
    # the wax that ran over the rim
    run = f"M{cx - half},{top} L{cx - half},150 Q{cx - 98},164 {cx - 91},150 L{cx - 88},118 Q{cx - 82},106 {cx - 74},120 L{cx - 72},186 Q{cx - 64},202 {cx - 56},186 L{cx - 52},122 Q{cx - 38},108 {cx - 26},124 Q{cx},116 {cx + 22},126 L{cx + 25},148 Q{cx + 33},162 {cx + 41},148 L{cx + 44},120 Q{cx + 54},110 {cx + 62},122 L{cx + 65},172 Q{cx + 73},188 {cx + 81},172 L{cx + 84},116 Q{cx + 94},108 {cx + half},118 L{cx + half},{top} A{half},15 0 0 1 {cx - half},{top} Z"
    dish = f"M{cx - 160},316 Q{cx - 156},352 {cx - 104},354 L{cx + 104},354 Q{cx + 156},352 {cx + 160},316 A160,18 0 0 1 {cx - 160},316 Z"
    return [
        LIGHTS,
        _GLOW,
        _shadow(cx, 354, 140),
        disc(cx, 316, 160, 18, CLEAR, 3),
        disc(cx, 320, 132, 13, _shade(CLEAR, 0.14), 1.2),
        *lit(body, paint),
        # the bands left where one pouring set before the next
        _line(" ".join(f"M{cx - half},{y} Q{cx},{y + 26} {cx + half},{y - 2}" for y in (206, 296)), 3, ' stroke-opacity=".22"', _shade(paint, 0.6)),
        *lit(run, _tint(paint, 0.18), width=1.4),
        disc(cx, top, half, 15, _tint(paint, 0.35), 3),
        disc(cx, top + 1, half * 0.7, 9, _tint(paint, 0.6), 1),
        *_flame(cx, top + 2, 1.05),
        *wrapped(cx, half, 210, 82, None, inset=14),
        *_titled(cx, 217, 82, 164, label, scent, 42),
        f'<path d="{dish}" fill="{CLEAR}" fill-opacity=".62" stroke="{INK}" stroke-width="3"/>',
        f'<path d="{dish}" fill="url(#jar-round)" fill-opacity=".7"/>',
        _highlight(f"M{cx - 144},328 Q{cx - 134},344 {cx - 104},346", 4, 0.85),
        _highlight(f"M{cx - 88},214 L{cx - 88},300", 6, 0.5),
    ]  # fmt: skip


def candle_trio(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A kit of three jar candles, one standing before the other two."""
    out = [LIGHTS, _GLOW, _shadow(200, 354, 168)]
    for cx, top, foot in ((118, 52, 306), (282, 52, 306), (200, 124, 356)):
        parts = [
            *_tumbler(cx, 82, top, foot, paint, top + 58, s=0.78),
            *_dress(cx, 82, top + 92, 74, label, scent, 30),
        ]
        out.append(f'<g class="item">{"".join(parts)}</g>')
    return out


# --- a reed diffuser ---------------------------------------------------------------------


def reed_diffuser(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A squat glass bottle of scented oil with its eight rattan reeds, before its carton."""
    cx, half, foot, reed = 256, 88, 356, fill.accent
    x, y, w, side = 40, 62, 184, 22
    card = _mix("#f1ece0", paint, 0.16)
    front = x + side
    stems = []
    rng = random.Random("reeds")
    for k in range(8):
        turn = -31 + k * 8.9
        top = -226 + abs(k - 3.5) * 3 + rng.random() * 6
        tone = (reed, _tint(reed, 0.18), _shade(reed, 0.15))[k % 3]
        stems.append(
            f'<g class="reed" transform="translate({cx + (k - 3.5) * 2.6:g} 250) rotate({turn:.1f})">'
            f'<rect x="-3.4" y="{top:.1f}" width="6.8" height="{70 - top:.1f}" rx="1.5" fill="{tone}" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="M-1,{top + 6:.1f} L-1,64" fill="none" stroke="#ffffff" stroke-width="1.4" stroke-opacity=".45"/>'
            f'<path d="M1.6,{top + 3:.1f} L1.6,64" fill="none" stroke="{_shade(reed, 0.5)}" stroke-width=".8"/></g>'
        )
    glass = shell(cx, 30, half, 190, 214, 240, foot, 22)
    held = f"M{cx - 81},272 L{cx + 81},272 L{cx + 81},328 Q{cx + 81},344 {cx + 65},344 L{cx - 65},344 Q{cx - 81},344 {cx - 81},328 Z"
    return [
        LIGHTS,
        _shadow(196, 354, 158),
        _path(f"M{x},{y} L{x + w - side},{y} L{x + w},{y + 10} L{front},{y + 10} Z", _tint(card, 0.4), LW_DETAIL),
        _path(f"M{x},{y} L{front},{y + 10} L{front},{foot - 2} L{x},{foot - 14} Z", _shade(card, 0.25)),
        *lit(box(front, y + 10, w - side, foot - 12 - y), card, "jar-flat"),
        # the carton's printed panel: reeds in their bottle, and the word again
        _path(box(front + 16, y + 30, w - side - 32, 118, 4), paint, LW_DETAIL),
        _line(" ".join(f"M{front + 81},{y + 116} l{dx},-70" for dx in (-34, -20, -7, 7, 20, 34)), 3, stroke=_tint(reed, 0.55)),
        _path(shell(front + 81, 7, 24, y + 104, y + 112, y + 120, y + 140, 5), "#ffffff", 0, stroke="none"),
        _path(box(front, foot - 40, w - side, 7), GOLD, 0.8),
        *([_word(label, front + 58, y + 178, 78, 22, _shade(paint, 0.45))] if label else []),
        _highlight(f"M{front + 6},{y + 24} L{front + 6},{foot - 52}", 3, 0.6),
        _path(glass, CLEAR),
        *lit(held, paint, width=1.2),
        disc(cx, 272, 81, 8, _tint(paint, 0.35), 1.2),
        # the reeds, seen through the glass below the neck and the oil
        *stems,
        f'<path d="{held}" fill="{paint}" fill-opacity=".6"/>',
        *glazed(glass),
        *lit(box(cx - 36, 178, 72, 28, 5), "#b98a5a"),
        _line(f"M{cx - 34},186 Q{cx},191 {cx + 34},185 M{cx - 34},197 Q{cx},202 {cx + 34},196", 1.1, stroke="#6e4a28"),
        *wrapped(cx, half, 262, 70, None, inset=16),
        *_titled(cx, 269, 70, 134, label, scent, 30),
        *shines(cx, half, 226, foot),
        _highlight(f"M{cx - 60},350 L{cx + 60},350", 3, 0.7),
    ]  # fmt: skip


DRAWINGS = {
    "bath salts": bath_salts,
    "lavender soak": functools.partial(bath_salts, buds=True),
    "jar candle": jar_candle,
    "three-wick candle": three_wick,
    "votive set": votive_set,
    "pot candle": pot_candle,
    "pillar candle": pillar_candle,
    "candle trio": candle_trio,
    "reed diffuser": reed_diffuser,
}
