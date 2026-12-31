"""Trays of packaged meat, each its own cut (gen#1195): beef mince, pork sausages, smoked bacon,
chicken breast fillets, and chicken thighs in lemon and herbs. The steaks are
:mod:`kit_steak_trays`; :mod:`tray_looks` says which product gets which."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _lit
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    BLACK,
    CREAM,
    at,
    box,
    curve,
    lump,
    over,
    packed,
    specks,
)

PALE_TRAY = "#dfe6e8"


def _strands(rng: random.Random, n: int, color: str) -> list[str]:
    """``n`` short curled strands of minced meat in one tone: their shade, themselves, their gloss."""
    d = []
    for _ in range(n):
        x, y = rng.uniform(76, 324), rng.uniform(86, 280)
        a = rng.gauss(0.5, 0.7)
        c, s = math.cos(a), math.sin(a)
        reach, bend = rng.uniform(8, 17), rng.uniform(-13, 13)
        d.append(
            f"M{x - c * reach:.1f},{y - s * reach:.1f} "
            f"Q{x - s * bend:.1f},{y + c * bend:.1f} {x + c * reach:.1f},{y + s * reach:.1f}"
        )
    worm = " ".join(d)
    return [
        _line(worm, 11, stroke=_shade(color, 0.42)),
        _line(worm, 8.4, stroke=color),
        f'<g transform="translate(-1 -2)">{_highlight(worm, 1.8, 0.3)}</g>',
    ]


def mince(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Beef mince: a bed of curled strands, lean and fat, that fills the tray."""
    rng = random.Random(1195)
    bed = box(56, 70, 344, 294, 26)
    food = [_path(bed, _shade(fill.base, 0.35), 1.6, stroke=_shade(fill.base, 0.6))]
    for tone, n in ((_shade(fill.base, 0.18), 120), (paint, 110), (_mix(fill.base, "#f4c9b8", 0.6), 24), (paint, 80), (_tint(fill.base, 0.16), 60), (_mix(fill.base, "#f4c9b8", 0.5), 14)):
        food += _strands(rng, n, tone)
    return packed(BLACK, "#24262a", [*food, over(bed, "fall")], label, trim)


def sausages(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Pork sausages side by side, plump, with a twist of skin at each end."""
    food = []
    for i in range(6):
        x = 83 + i * 46.6
        top, foot = 88 + (i % 2) * 5, 276 + (i % 2) * 5
        food.append(_line(f"M{x - 5:.1f},{top - 9} L{x:.1f},{top + 6} L{x + 6:.1f},{top - 8} M{x - 5:.1f},{foot + 8} L{x:.1f},{foot - 4} L{x + 5:.1f},{foot + 9}", 3.4, stroke=_shade(fill.base, 0.3)))
        body = (
            f"M{x - 21:.1f},{top + 26} C{x - 22:.1f},{top - 8} {x + 22:.1f},{top - 8} {x + 21:.1f},{top + 26} "
            f"Q{x + 25:.1f},182 {x + 21:.1f},{foot - 26} C{x + 22:.1f},{foot + 8} {x - 22:.1f},{foot + 8} {x - 21:.1f},{foot - 26} Q{x - 17:.1f},182 {x - 21:.1f},{top + 26} Z"
        )
        food += [
            *lump(body, paint, 2),
            over(body, "side"),
            specks(random.Random(i), 26, (x - 15, top + 12, x + 15, foot - 12), _tint(fill.base, 0.42), 3.2),
            specks(random.Random(i + 9), 12, (x - 15, top + 12, x + 15, foot - 12), _shade(fill.base, 0.3), 2.4),
            _highlight(f"M{x - 11:.1f},{top + 22} Q{x - 8:.1f},150 {x - 11:.1f},{foot - 50}", 5, 0.5),
        ]
    return packed(PALE_TRAY, _shade(PALE_TRAY, 0.12), food, label, trim)


def _rasher(y: float, lean: str, shift: float) -> list[str]:
    """One rasher of streaky bacon across the tray: a smoked rind, and bands of lean and fat."""
    def band(top: float, foot: float, wave: float) -> str:
        up = [(60 + i * 35, y + top + math.sin(i * 1.2 + shift) * wave) for i in range(9)]
        down = [(60 + i * 35, y + foot + math.sin(i * 1.5 + shift * 2) * wave) for i in range(9)]
        ends = [(66.0, y + top), *up[1:-1], (336.0, y + top), (342.0, y + (top + foot) / 2), (336.0, y + foot), *down[-2:0:-1], (66.0, y + foot), (60.0, y + (top + foot) / 2)]
        return curve(ends)

    whole = band(0, 52, 2)
    return [
        *lump(whole, CREAM, 1.8, 5),
        _path(band(9, 25, 3), lean, 0.8, stroke=_shade(lean, 0.2)),
        _path(band(31, 39, 2.4), _tint(lean, 0.12), 0.8, stroke=_shade(lean, 0.1)),
        _path(band(44, 50, 1.6), lean, 0.8, stroke=_shade(lean, 0.2)),
        _line(f"M72,{y + 2:.1f} Q200,{y - 3:.1f} 330,{y + 2:.1f}", 3.6, stroke="#8a5326"),
        _highlight(f"M90,{y + 14:.1f} Q180,{y + 9:.1f} 250,{y + 15:.1f}", 2.6, 0.4),
        over(whole, "side"),
    ]


def bacon(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Smoked streaky bacon: rashers shingled down the pack."""
    food = [part for i in range(7) for part in _rasher(76 + i * 26.5, paint, i * 1.7)]
    return packed(BLACK, "#24262a", food, label, trim)


#: A chicken breast fillet about (0, 0), its thick end at the top.
BREAST = [(-22, -84), (22, -88), (48, -58), (50, -14), (34, 32), (14, 74), (-6, 92), (-22, 66), (-42, 18), (-50, -34), (-44, -68)]


def breasts(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Chicken breast fillets: three pale, tapering, glossy pieces."""
    food = []
    for cx, cy, turn in ((108, 178, 10), (204, 172, -6), (296, 180, -14)):
        d = curve(at(BREAST, cx, cy, 1.06, turn))
        food += [
            *lump(d, paint, 2, 6),
            _lit(curve(at(BREAST, cx - 5, cy - 14, 0.62, turn)), 0.22),
            _line(curve(at([(-2, -62), (10, -20), (6, 40), (4, 64), (2, 40), (4, -20)], cx, cy, 1, turn)), 1.8, ' stroke-opacity=".5"', _mix(fill.base, "#c0645a", 0.6)),
            _line(_open(at([(-34, -40), (-26, 0), (-14, 40)], cx, cy, 1, turn)), 2, ' stroke-opacity=".45"', _mix(fill.base, "#c0645a", 0.6)),
            _highlight(_open(at([(-20, -66), (-2, -74), (18, -68)], cx, cy, 1, turn)), 6, 0.7),
        ]
    return packed(PALE_TRAY, _shade(PALE_TRAY, 0.12), food, label, trim)


def _open(pts: list[tuple[float, float]]) -> str:
    (ax, ay), (bx, by), (cx, cy) = pts
    return f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}"


#: A chicken thigh about (0, 0): a broad flap of meat, folded in at one side, narrower at the foot.
THIGH = [(-34, -62), (10, -74), (54, -56), (62, -14), (38, 10), (48, 44), (20, 72), (-16, 64), (-30, 36), (-60, 18), (-62, -28)]


def thighs(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Chicken thighs in lemon and herbs: folded pink meat under a yellow marinade, flecked with
    parsley and thyme."""
    meat = _mix(fill.base, "#e39a80", 0.72)
    food = []
    for i, (cx, cy, turn) in enumerate(((112, 146, -14), (202, 160, 20), (292, 146, -8), (108, 246, 74))):
        d = curve(at(THIGH, cx, cy, 1.04, turn))
        area = (cx - 42, cy - 44, cx + 40, cy + 40)
        glaze = [([(-40, -46), (-6, -60), (4, -34), (-24, -16), (-46, -22)], 0.6), ([(18, -54), (48, -44), (48, -18), (24, -14), (12, -34)], 0.45), ([(-20, 0), (18, 2), (34, 36), (12, 56), (-10, 38)], 0.6)]
        food += [
            *lump(d, meat, 2, 6),
            *(_path(curve(at(patch, cx, cy, 1.1, turn)), paint, 0, f' fill-opacity="{share}"') for patch, share in glaze),
            _line(_open(at([(-50, 4), (-8, 18), (34, 2)], cx, cy, 1, turn)), 3, ' stroke-opacity=".6"', _shade(meat, 0.4)),
            _line(_open(at([(-30, -36), (0, -20), (44, -30)], cx, cy, 1, turn)) + " " + _open(at([(-8, 26), (6, 44), (24, 48)], cx, cy, 1, turn)), 2, ' stroke-opacity=".5"', _shade(meat, 0.34)),
            _highlight(_open(at([(-46, 9), (-8, 24), (30, 8)], cx, cy, 1, turn)), 2.4, 0.5),
            specks(random.Random(i), 34, area, "#4f7a2e", 3.6),
            specks(random.Random(i + 5), 18, area, "#6a5a2c", 2.2),
            _highlight(_open(at([(-38, -40), (-14, -58), (14, -60)], cx, cy, 1, turn)), 5, 0.65),
        ]
    return packed(BLACK, "#24262a", food, label, trim)


DRAWINGS = {
    "mince": mince,
    "sausages": sausages,
    "bacon": bacon,
    "chicken breasts": breasts,
    "chicken thighs": thighs,
}
