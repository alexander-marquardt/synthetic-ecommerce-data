"""Household appliance shapes for the retail drawing kit (#1116): steam irons, vacuum cleaners,
microwaves.

==============  =================================================  ===========================
shape           draws                                              params
==============  =================================================  ===========================
steam_iron      an iron seen side on, its steel soleplate under    kind (standard, cordless,
                its body: a corded iron, a cordless one on its     steam generator, travel)
                charging base, one on a steam generator's water
                tank with a hose, or a small travel iron
vacuum_cleaner  an upright with its floor head and dust bin, a     kind (upright, cylinder,
                cylinder on wheels with its hose and wand, a       cordless stick, handheld,
                cordless stick with its battery, a handheld, or    robot)
                a round robot seen from above
microwave       a worktop microwave front on: its door window      kind (solo, grill,
                with a turntable plate and its control panel; a    combination)
                grill model shows its glowing element, a
                combination one its fan ring as well
==============  =================================================  ===========================

Each param's values are the lower-cased attribute values of the spec rows, so a style draws the
kind it states (gen#512). The body carries the record's fill; steel, glass and the controls do
not. The drawings are original and drawn by code (ruling 2026-11-02, gen#102).
"""

# ruff: noqa: E501 -- SVG paths read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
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
    WATER,
    _circle,
    _ellipse,
    _knob,
    _rect,
    _rr,
    _shadow,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

#: A vacuum's clear dust bin, with the dust in it.
DUST = "#b9b2a6"


def _iron(out: list[str], paint: str, dark: str, x0: float, x1: float, sole: float, grip: float = 0.72) -> None:
    """An iron seen side on and a little from above, its heel at ``x0``, its point at ``x1`` and
    its steel soleplate on ``sole``: a deep body under a closed handle whose top stands ``grip``
    of its length above the plate, its tank window at the front (gen#1372)."""
    L = x1 - x0

    def at(fx: float, fy: float) -> str:
        return f"{x0 + fx * L:.1f},{sole - fy * L:.1f}"

    # the handle: a rear post, the grip and a front post, round the hand's hole
    out.append(_path(f"M{at(0.03, 0.40)} L{at(0.03, 0.64)} Q{at(0.03, grip)} {at(0.12, grip)} L{at(0.56, grip)} Q{at(0.68, grip)} {at(0.76, 0.34)} L{at(0.56, 0.36)} Q{at(0.56, grip - 0.12)} {at(0.48, grip - 0.12)} L{at(0.20, grip - 0.12)} Q{at(0.15, grip - 0.12)} {at(0.15, 0.40)} Z", paint))
    out.append(_lit(f"M{at(0.06, 0.62)} Q{at(0.06, grip - 0.03)} {at(0.13, grip - 0.03)} L{at(0.52, grip - 0.03)} L{at(0.50, grip - 0.07)} L{at(0.13, grip - 0.07)} Z", 0.35))
    out.append(_rect(x0 + 0.30 * L, sole - (grip - 0.015) * L, 0.10 * L, 0.035 * L, BLACK, 4, 1))
    # the body: a high heel, its top sweeping down to the point
    body = f"M{at(0.0, 0.05)} L{at(0.0, 0.40)} Q{at(0.0, 0.46)} {at(0.06, 0.46)} L{at(0.42, 0.46)} C{at(0.68, 0.46)} {at(0.94, 0.22)} {at(1.0, 0.05)} Z"
    out.append(_path(body, paint))
    out.append(_lit(f"M{at(0.03, 0.40)} Q{at(0.03, 0.43)} {at(0.07, 0.43)} L{at(0.42, 0.43)} C{at(0.60, 0.43)} {at(0.78, 0.33)} {at(0.86, 0.24)} L{at(0.80, 0.24)} C{at(0.70, 0.32)} {at(0.56, 0.37)} {at(0.42, 0.37)} L{at(0.07, 0.37)} Z", 0.3))
    out.append(_dim(f"M{at(0.0, 0.05)} L{at(1.0, 0.05)} L{at(0.93, 0.16)} L{at(0.0, 0.20)} Z", 0.16))
    # the clear water tank at the front, its fill line, and the steam dial on top
    out.append(_path(f"M{at(0.58, 0.12)} L{at(0.90, 0.12)} C{at(0.84, 0.24)} {at(0.72, 0.33)} {at(0.60, 0.36)} Z", WATER, LW_DETAIL, ' fill-opacity=".8"'))
    out.append(_line(f"M{at(0.60, 0.22)} L{at(0.80, 0.22)}", 2, "", dark))
    out.append(_ellipse(x0 + 0.24 * L, sole - 0.47 * L, 0.07 * L, 0.02 * L, STEEL, LW_DETAIL))
    # the steel soleplate, its edge lit
    out.append(_path(f"M{at(0.0, 0.0)} L{at(1.0, 0.0)} L{at(1.0, 0.05)} L{at(0.0, 0.05)} Z", STEEL, LW_DETAIL))
    out.append(_highlight(f"M{at(0.02, 0.035)} L{at(0.9, 0.035)}", 2, 0.7))


def steam_iron(paint: str, fill: Fill, label: str | None, kind: str = "standard") -> list[str]:
    """A steam iron by ``kind``, its body in the fill and its soleplate steel, drawn across the
    product area: a corded iron, a cordless one on its charging base, one on a steam generator's
    water tank with a hose, or a travel iron with its voltage switch (gen#1372)."""
    dark = _shade(fill.base, 0.25)
    out = [_shadow(200, 352, 170)]
    if kind == "steam generator":
        # the tank base fills the foot of the area; the iron rests on its plate
        out.append(_rect(32, 248, 336, 100, paint, 24))
        out.append(_lit(_rr(40, 254, 320, 18, 12), 0.3))
        out.append(_dim(_rr(36, 318, 328, 26, 14), 0.16))
        out.append(_rect(52, 272, 120, 56, WATER, 10, LW_DETAIL, ' fill-opacity=".8"'))
        out += [_rect(250, 288, 40, 16, BLACK, 4, 1), _rect(300, 288, 40, 16, BLACK, 4, 1), _circle(226, 296, 6, GLOW, 1)]
        out.append(_path("M46,250 Q20,190 66,150", "none", 8, "", BLACK))
        _iron(out, paint, dark, 58, 368, 244, 0.70)
        return out
    if kind == "cordless":
        # the charging base under the heel and the iron set back on it
        out.append(_path("M30,350 L42,300 L262,300 L276,350 Z", dark))
        out.append(_dim("M30,350 L36,326 L270,326 L276,350 Z", 0.2))
        out.append(_rect(48, 330, 16, 8, GLOW, 2, 1))
        _iron(out, paint, dark, 40, 370, 300)
        return out
    _iron(out, paint, dark, 30, 370, 346)
    if kind == "travel":
        # a dual-voltage switch on the heel, and no cord to the wall
        out += [_rect(36, 250, 26, 34, BLACK, 4, 1), _rect(42, 256, 14, 10, STEEL, 2, 1)]
        return out
    # standard: corded from its heel
    out.append(_path("M30,290 Q6,300 10,346", "none", 7, "", BLACK))
    return out


def vacuum_cleaner(paint: str, fill: Fill, label: str | None, kind: str = "upright") -> list[str]:
    """A vacuum cleaner by ``kind``, drawn as large as the product area lets it stand: the body
    carries the fill; the bin, hose and steel do not (gen#1372)."""
    dark = _shade(fill.base, 0.25)
    out = [_shadow(200, 352, 170)]
    if kind == "robot":
        # a round robot seen from the front and above: its rim, its top, the laser turret
        out.append(_ellipse(200, 236, 168, 112, dark))
        out.append(_ellipse(200, 196, 168, 112, paint))
        out.append(_lit("M60,170 Q120,100 230,92 Q130,112 84,190 Z", 0.35))
        out.append(_dim("M240,300 Q330,280 360,210 Q350,270 250,306 Z", 0.18))
        out.append(_ellipse(200, 196, 124, 80, "#000000", LW_DETAIL, ' fill-opacity=".1"'))
        out.append(_ellipse(200, 150, 40, 22, BLACK, LW_DETAIL))
        out.append(_rect(170, 196, 60, 14, BLACK, 7, 1))
        out.append(_circle(200, 250, 9, GLOW, 1))
        return out
    if kind == "handheld":
        # side on: the clear bin and nozzle in front, the motor and its handle behind
        out.append(_path("M30,236 L146,176 L146,336 L58,336 Q30,336 30,306 Z", DUST, LW_DETAIL, ' fill-opacity=".75"'))
        out.append(_path("M136,150 L310,150 Q362,150 362,204 L362,300 Q362,342 320,342 L136,342 Z", paint))
        out.append(_path("M240,150 Q240,40 316,40 Q370,40 370,110 L370,170 L332,170 L332,110 Q332,80 312,80 Q278,80 278,150 Z", dark))
        out.append(_lit("M146,160 L306,160 Q346,160 352,192 L146,192 Z", 0.3))
        out.append(_dim("M146,304 L356,304 Q352,334 318,334 L146,334 Z", 0.16))
        out.append(_rect(180, 230, 90, 16, BLACK, 8, 1))
        return out
    if kind == "cylinder":
        # the canister on its wheels, its bin on top, the hose to a wand standing beside it
        out.append(_line("M70,40 L70,300", 14, "", STEEL_DARK))
        out.append(_rect(36, 300, 110, 34, dark, 10, LW_DETAIL))
        out.append(_path("M128,126 L296,126 Q372,126 372,226 Q372,330 296,330 L128,330 Q60,330 60,226 Q60,126 128,126 Z", paint))
        out.append(_lit("M128,136 L294,136 Q348,136 360,190 L74,190 Q86,136 128,136 Z", 0.3))
        out.append(_dim("M62,258 L370,258 Q356,322 296,322 L128,322 Q76,322 62,258 Z", 0.18))
        out.append(_ellipse(250, 168, 84, 30, DUST, LW_DETAIL, ' fill-opacity=".75"'))
        out += [_circle(120, 330, 22, BLACK, LW_DETAIL), _circle(312, 330, 22, BLACK, LW_DETAIL)]
        out.append(_path("M60,226 Q30,200 44,140 Q56,90 70,60", "none", 14, "", BLACK))
        return out
    if kind == "cordless stick":
        # upright on its floor head: the wand, then the motor, bin and battery under the handle
        out.append(_rect(136, 300, 190, 44, dark, 14))
        out.append(_dim(_rr(140, 326, 182, 14, 7), 0.2))
        out.append(_rect(220, 190, 22, 120, STEEL_DARK, 6, LW_DETAIL))
        out.append(_rect(150, 60, 64, 130, DUST, 22, LW_DETAIL, ' fill-opacity=".75"'))
        out.append(_path("M214,50 L300,40 L312,190 L214,200 Z", paint))
        out.append(_lit("M220,58 L296,48 L300,82 L222,92 Z", 0.3))
        out.append(_path("M300,40 Q372,20 360,120 L322,180 L312,150 L332,110 Q338,70 302,76 Z", dark))
        out.append(_rect(222, 150, 80, 64, BLACK, 8, LW_DETAIL))
        out.append(_highlight("M230,160 L290,158", 3, 0.5))
        return out
    # upright: a wide floor head, the cyclone bin and motor up the middle, the handle on top
    out.append(_rect(40, 282, 320, 66, dark, 24))
    out.append(_dim(_rr(46, 320, 308, 22, 11), 0.2))
    out.append(_circle(312, 316, 28, BLACK, LW_DETAIL))
    out.append(_rect(100, 92, 200, 208, paint, 44))
    out.append(_lit(_rr(110, 100, 46, 190, 22), 0.3))
    out.append(_dim(_rr(254, 108, 38, 184, 18), 0.16))
    out.append(_rect(146, 120, 108, 140, DUST, 20, LW_DETAIL, ' fill-opacity=".75"'))
    out.append(_path("M168,92 L168,42 Q168,28 184,28 L268,28 Q284,28 284,42 L284,76 L256,76 L256,52 L196,52 L196,92 Z", dark))
    out.append(_highlight("M124,120 L124,280", 4, 0.45))
    return out


def microwave(paint: str, fill: Fill, label: str | None, kind: str = "solo") -> list[str]:
    """A microwave by ``kind``: its case in the fill, lit along its top and shaded at its foot;
    its door glass and plate not."""
    cx = 200.0
    out = [_shadow(cx, 352, 170)]
    out.append(_rect(cx - 170, 120, 340, 220, paint, 16))
    out.append(_lit(_rr(cx - 164, 124, 328, 14, 10), 0.35))
    out.append(_dim(_rr(cx - 164, 322, 328, 14, 8), 0.18))
    out.append(_rect(cx - 150, 140, 230, 180, BLACK, 10, LW_DETAIL))
    out.append(_rect(cx - 136, 154, 202, 152, GLASS, 6, LW_DETAIL, ' fill-opacity=".35"'))
    out.append(_ellipse(cx - 35, 290, 80, 12, STEEL, LW_DETAIL))
    out.append(_rect(cx + 96, 144, 58, 40, BLACK, 4, LW_DETAIL))
    out.append(_rect(cx + 102, 152, 46, 22, GLOW, 2, 1, ' fill-opacity=".7"'))
    out += _knob(cx + 125, 220, 14)
    out += _knob(cx + 125, 268, 14)
    out.append(_rect(cx + 104, 296, 42, 14, STEEL_DARK, 4, 1))
    if kind in ("grill", "combination"):
        out.append(_path(f"M{cx - 126},166 L{cx - 96},176 L{cx - 66},166 L{cx - 36},176 L{cx - 6},166 L{cx + 24},176 L{cx + 54},166", "none", 4, "", GLOW))
    if kind == "combination":
        out.append(_circle(cx - 35, 230, 34, "none", 2))
        for dx, dy in ((0, -22), (22, 0), (0, 22), (-22, 0)):
            out.append(_line(f"M{cx - 35},230 L{cx - 35 + dx},{230 + dy}", 3, "", STEEL_DARK))
    return out


SHAPES = {"steam_iron": steam_iron, "vacuum_cleaner": vacuum_cleaner, "microwave": microwave}
register(SHAPES)
