"""Shoe polish, shoe cream, a shine sponge and the shoe care kits (gen#1195).

A wax polish is a shallow tin with a twist key at its rim, seen from above; a cream is a deeper tin
under a screw lid; the sponge is an oblong pad in its case. A kit is laid out as the things its
record names, each one ``class="item"``, and the one said to come in a black tin is that tin.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_tin_parts import (
    BRASS,
    LIGHTS,
    PAPER,
    STEEL,
    box,
    gloss,
    hoops,
    item,
    lit,
    oval,
    say,
    side,
)

GREY = "#4c545c"
WOOD = "#b98148"
BLACK, BROWN, NEUTRAL = "#2a2a2e", "#6b4a2e", "#efe8d8"


def _pale(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) > 420


# --------------------------------------------------------------------------
# What a lid pictures, about (0, 0), 120 wide
# --------------------------------------------------------------------------


def _shoe(ink: str, ground: str) -> list[str]:
    """A laced leather shoe."""
    return [
        _path("M-54,-14 Q-40,-20 -20,-24 Q-6,-10 14,-4 Q46,0 54,12 L54,18 L-54,18 Q-58,2 -54,-14 Z", ink, 1.4),
        _path("M-55,18 L55,18 L55,24 L-22,24 L-22,27 L-55,27 Z", ink, 1.4),
        _line("M-54,16 L54,16 M22,-1 Q14,8 20,15 M-24,-16 Q-26,2 -40,14 M-14,-14 l12,-5 M-6,-8 l12,-5 M3,-4 l11,-4", 1.8, "", ground),
    ]  # fmt: skip


def _boot(ink: str, ground: str) -> list[str]:
    """A laced ankle boot."""
    return [
        _path("M-40,-42 L4,-42 Q4,-20 10,-8 Q42,-4 50,14 L50,22 L-42,22 Q-46,-10 -40,-42 Z", ink, 1.4),
        _path("M-43,22 L51,22 L51,29 L-10,29 L-10,33 L-43,33 Z", ink, 1.4),
        _line("M-42,20 L50,20 M22,-3 Q14,8 22,19 M-14,-41 L-12,-8 Q-12,8 -30,19 M-9,-32 l12,0 M-9,-23 l13,0 M-8,-14 l14,0", 1.8, "", ground),
    ]  # fmt: skip


def _hide(ink: str, ground: str) -> list[str]:
    """A cut of leather with its stitched edge."""
    d = "M-48,-22 Q-30,-32 -8,-26 Q22,-34 48,-22 Q40,0 50,20 Q24,30 0,24 Q-28,32 -50,20 Q-42,0 -48,-22 Z"
    return [_path(d, ink, 1.4), f'<g transform="scale(.84)">{_line(d, 2, " stroke-dasharray=" + chr(34) + "6 4" + chr(34), ground)}</g>']


def _polished(ink: str, ground: str) -> list[str]:
    """A star of light on a curve: a wax that suits any leather."""
    return [
        _path("M0,-34 Q4,-6 34,0 Q4,6 0,34 Q-4,6 -34,0 Q-4,-6 0,-34 Z", ink, 1.4),
        _path("M40,-30 Q42,-20 52,-18 Q42,-16 40,-6 Q38,-16 28,-18 Q38,-20 40,-30 Z", ink, 1.2),
        _path("M-42,8 Q-40,16 -32,18 Q-40,20 -42,28 Q-44,20 -52,18 Q-44,16 -42,8 Z", ink, 1.2),
    ]


def _brogue(ink: str, ground: str) -> list[str]:
    """The leather shoe with a brogue's punched wing tip."""
    holes = "M10,0 l.1,0 M16,5 l.1,0 M12,11 l.1,0 M20,14 l.1,0 M34,8 l.1,0 M39,12 l.1,0 M44,8 l.1,0 M-30,-10 l.1,0 M-32,-3 l.1,0 M-35,4 l.1,0 M-39,10 l.1,0"
    return [*_shoe(ink, ground), _line(holes, 3, "", ground)]


Motif = Callable[[str, str], list[str]]

# --------------------------------------------------------------------------
# Tins
# --------------------------------------------------------------------------


def _polish(paint: str, base: str, motif: Motif | None, words: list[tuple[str, float]], tall: float = 62) -> list[str]:
    """A shallow wax tin, 168 half wide, about (200, 150): the lid over its base, the twist key
    that lifts it, and the print on the lid."""
    cx, half, ry, top = 200, 164, 102, 146
    ink, ground = (_shade(base, 0.72), base) if _pale(base) else (PAPER, base)
    foot = top + tall
    return [
        *lit(side(cx, half - 5, ry - 3, top, foot), STEEL, "tin-steel"),
        *lit(side(cx, half, ry, top, top + tall * 0.58), paint),
        _line(hoops(cx, half, ry, (top + tall * 0.58 - 6,)), 1.6, ' stroke-opacity=".45"', "#ffffff"),
        # the twist key, on its rivet at the front
        *lit(oval(cx + 74, foot + ry * 0.66, 9, 9), STEEL, "tin-lid", 1.8),
        *lit(f"M{cx + 74},{foot + ry * 0.66 - 5:.1f} q-17,-13 -23,-1 q-3,13 23,7 q17,12 23,0 q2,-13 -23,-6 Z", _tint(STEEL, 0.3), "tin-lid", 1.8),
        *lit(oval(cx, top, half, ry), paint, "tin-lid"),
        _line(oval(cx, top, half - 11, ry - 7), 2.4, "", BRASS if not _pale(base) else ink),
        _line(oval(cx, top, half - 17, ry - 11), 1.2, "", ink),
        *([f'<g transform="translate({cx} {top - 38}) scale(1.14 .98)">{"".join(motif(ink, ground))}</g>'] if motif else []),
        *say([(text, size, ink) for text, size in words], cx, top + (0 if motif else -words[0][1] * 0.6), 236),
        _highlight(f"M{cx - half + 5},{top - 16} Q{cx - 128},{top - 74} {cx - 60},{top - ry + 10}", 4.5, 0.75),
    ]  # fmt: skip


def polish_tin(motif: Motif, name: str, color: str, paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A shallow tin of wax polish, seen from above."""
    return [
        LIGHTS,
        _shadow(200, 308, 160),
        *[f'<g transform="translate(0 4)">{"".join(_polish(paint, fill.base, motif, [(label or name, 30), (color, 19)]))}</g>'],
    ]


def _cream(paint: str, base: str, motif: Motif, words: list[tuple[str, float]]) -> list[str]:
    """A deeper tin of cream, about (200, 190), under a knurled steel screw lid."""
    cx, half, ry, top, foot = 200, 150, 60, 102, 272
    ink = _shade(base, 0.72) if _pale(base) else PAPER
    return [
        *lit(side(cx, half - 4, ry - 1, top, foot), paint),
        _line(hoops(cx, half - 4, ry - 1, (foot - 10, foot - 15)), 1.6, "", ink),
        *say([(text, size, ink) for text, size in words], cx, 226, 216),
        *lit(side(cx, half + 3, ry + 1, top, top + 46), STEEL, "tin-steel"),
        _line(" ".join(f"M{cx + (half + 3) * u:.1f},{top + 9 + (ry + 1) * (1 - u * u) ** 0.5:.1f} l0,32" for u in (k / 25 for k in range(-24, 25))), 1.2, ' stroke-opacity=".38"'),
        *lit(oval(cx, top, half + 3, ry + 1), STEEL, "tin-lid"),
        *lit(oval(cx, top + 1, half - 9, ry - 5), paint, "tin-lid", 1.8),
        f'<g transform="translate({cx} {top}) scale(1.2 .88)">{"".join(motif(ink, base))}</g>',
        _highlight(f"M{cx - half + 2},{top - 12} Q{cx - 112},{top - 50} {cx - 48},{top - 59}", 4, 0.9),
        *gloss(cx, half, top + 88, foot + 2),
    ]  # fmt: skip


def cream_tin(motif: Motif, name: str, use: str, brush: bool, paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A tin of leather cream; with ``brush``, the small brush it is sold with before it."""
    tin = _cream(paint, fill.base, motif, [(label or name, 30), (use, 17)])
    if not brush:
        return [LIGHTS, _shadow(200, 330, 148), *tin]
    return [
        LIGHTS,
        _shadow(200, 344, 158),
        item(*tin, at="translate(4 -10) scale(.96)"),
        item(*_dauber(), at="translate(198 318) rotate(-6)"),
    ]


def _bristles(x0: float, x1: float, y: float, drop: float, color: str, flare: float = 0) -> list[str]:
    """A block of bristles from ``y`` down: tufts between ``x0`` and ``x1``, spread by ``flare``."""
    n = int((x1 - x0) / 5)
    mid = (x0 + x1) / 2
    d = f"M{x0},{y} L{x1},{y} L{x1 + flare},{y + drop} " + " ".join(
        f"L{x1 + flare - (x1 - x0 + 2 * flare) * k / n:.1f},{y + drop - (4 if k % 2 else 0)}" for k in range(1, n + 1)
    )
    strands = " ".join(
        f"M{x:.1f},{y + 2} L{x + flare * (x - mid) / (mid - x0):.1f},{y + drop - 3}" for x in (x0 + 2.5 + 5 * k for k in range(n))
    )
    return [
        *lit(d + " Z", color, "tin-round", 2),
        _line(strands, 1.2, ' stroke-opacity=".55"', _shade(color, 0.6)),
        _line(strands.replace("M", "M", 1), 0.6, ' stroke-opacity=".3"', "#ffffff"),
    ]


def _dauber() -> list[str]:
    """A small round-headed applicator brush lying on its side, about (0, 0)."""
    return [
        *lit("M-128,-7 Q-134,0 -128,7 Q-70,14 -30,8 L62,11 Q72,11 72,0 Q72,-11 62,-11 L-30,-8 Q-70,-14 -128,-7 Z", WOOD, "tin-flat", 2),
        *lit(box(60, -14, 28, 28, 5), WOOD, "tin-flat", 2),
        *lit("M88,-13 L88,13 Q112,19 126,15 L122,8 L128,3 L122,-3 L128,-9 L124,-16 Q110,-18 88,-13 Z", "#3a2a20", "tin-flat", 2),
        _line("M92,-9 L120,-12 M92,-3 L121,-4 M92,3 L121,4 M92,9 L120,11", 1.2, ' stroke-opacity=".5"', "#c9a98a"),
        _highlight("M-116,-4 Q-70,-9 -30,-4 L54,-6", 3, 0.6),
    ]  # fmt: skip


def shine_sponge(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """An oblong shine sponge in its holder, the pad up, its clear cover standing behind."""
    case = _tint(fill.base, 0.16)
    pores = " ".join(
        f"M{x + (11 if k % 2 else 0)},{y} q3,-3 6,0 q-3,3 -6,0 Z"
        for k, y in enumerate(range(152, 262, 13))
        for x in range(84 + abs(207 - y) // 5, 306 - abs(207 - y) // 5, 25)
    )
    return [
        LIGHTS,
        _shadow(200, 330, 166),
        # the cover: a clear lid leaning behind the pad
        _path("M66,176 L66,92 Q66,44 118,44 L282,44 Q334,44 334,92 L334,176 Z", "#cfdbe0"),
        _lit("M80,170 L80,94 Q80,58 120,58 L186,58 L104,176 Z", 0.55),
        _line("M80,176 L80,94 Q80,58 120,58 L280,58 Q320,58 320,94 L320,176", 1.6, ' stroke-opacity=".5"'),
        # the holder, deep and rounded, with its grip
        *lit("M34,222 Q34,144 112,144 L288,144 Q366,144 366,222 L362,262 Q352,332 284,332 L116,332 Q48,332 38,262 Z", case, "tin-round"),
        *lit(box(34, 140, 332, 142, 68), _tint(fill.base, 0.24), "tin-flat", LW_DETAIL),
        # the pad
        *lit(box(52, 146, 296, 122, 58), paint, "tin-flat"),
        f'<path d="{pores}" fill="#ffffff" fill-opacity=".2"/>',
        _dim("M60,214 Q70,268 118,268 L282,268 Q330,268 340,214 Q322,252 282,252 L118,252 Q78,252 60,214 Z", 0.4),
        _highlight("M70,188 Q80,156 122,155 L206,155", 6, 0.55),
        f'<g transform="translate(122 306) scale(.5)">{"".join(_shoe(PAPER, case))}</g>',
        *say([(label or "Quick Shine", 24, PAPER)], 230, 292, 150),
        _highlight("M52,270 Q62,312 104,322", 4, 0.45),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Kits
# --------------------------------------------------------------------------


def _brush(wood: str, hair: str, drop: float = 46) -> list[str]:
    """A shoe brush seen from its side, 300 wide, about (0, 0): a shaped block over its bristles."""
    return [
        *_bristles(-132, 132, 10, drop, hair, 7),
        *lit("M-150,-6 Q-152,-34 -112,-38 Q-54,-48 0,-44 Q54,-48 112,-38 Q152,-34 150,-6 Q150,14 132,16 L-132,16 Q-150,14 -150,-6 Z", wood, "tin-flat"),
        _dim("M-150,-6 Q-150,14 -132,16 L132,16 Q150,14 150,-6 Q148,4 128,4 L-128,4 Q-148,4 -150,-6 Z", 0.24),
        _line("M-128,-20 Q-40,-32 60,-24 T134,-20 M-110,-8 Q-20,-16 90,-10", 1.3, ' stroke-opacity=".35"', _shade(wood, 0.6)),
        _highlight("M-138,-16 Q-134,-30 -100,-33 Q-50,-40 -4,-38", 5, 0.6),
    ]  # fmt: skip


def _cloth(color: str) -> list[str]:
    """A polishing cloth folded in four, 176 wide, about (0, 0): its hemmed top over its layers."""
    top = "M-62,-38 Q0,-44 64,-38 Q72,-37 74,-30 L88,6 Q89,14 80,14 L-80,14 Q-89,14 -88,6 L-74,-30 Q-72,-37 -62,-38 Z"
    layers = []
    for k in (2, 1, 0):
        y = 6 + 11 * k
        d = f"M-88,{y} L88,{y} Q93,{y + 9} 86,{y + 14} Q0,{y + 19} -86,{y + 14} Q-93,{y + 9} -88,{y} Z"
        layers += lit(d, _shade(color, 0.06 + 0.06 * k), "tin-round", LW_DETAIL)
    weave = " ".join(f"M{x + y // 3},{y} l5,0" for y in range(-30, 12, 7) for x in range(-62, 58, 11))
    return [
        *layers,
        *lit(top, color, "tin-flat"),
        _line(weave, 1.1, ' stroke-opacity=".28"'),
        _line("M-60,-31 Q0,-37 62,-31 L78,7 L-78,7 Z", 1.6, ' stroke-dasharray="5 4" stroke-opacity=".6"'),
        _highlight("M-70,-6 L-60,-28 Q-30,-34 0,-34", 4, 0.55),
    ]  # fmt: skip


def boot_polish_kit(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A horsehair brush over three tins of wax: black, brown and neutral."""
    out = [LIGHTS, _shadow(200, 344, 172), item(*_brush(WOOD, "#3b2a1e"), at="translate(200 84) scale(1.1)")]
    for x, y, tone, base, name in ((8, 124, paint, fill.base, "black"), (184, 124, NEUTRAL, NEUTRAL, "neutral"), (96, 192, BROWN, BROWN, "brown")):
        words = [(label or "Polish", 50.0), (name, 36.0)]
        out.append(item(*_polish(tone, base, None, words), at=f"translate({x} {y}) scale(.52)"))
    return out


def leather_boots_kit(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A brush, a cloth and a tin of polish."""
    return [
        LIGHTS,
        _shadow(200, 348, 168),
        item(*_brush(paint, "#d9b98c"), at="translate(200 90) scale(1.12)"),
        item(*_cloth("#e6c25a"), at="translate(124 262) scale(1.16)"),
        item(*_polish(paint, fill.base, _boot, [(label or "Polish", 34)], 66), at="translate(126 144) scale(.66)"),
    ]


def _squeeze_bottle(paint: str, base: str, gel: str, words: list[tuple[str, float]]) -> list[str]:
    """A squeeze bottle 104 wide and 240 tall, its foot at (0, 0), with a flip cap."""
    body = "M-52,-150 Q-52,-184 -22,-188 L22,-188 Q52,-184 52,-150 L48,-10 Q48,0 36,0 L-36,0 Q-48,0 -48,-10 Z"
    return [
        *lit(box(-22, -236, 44, 50, 8), gel, "tin-round", 2.2),
        _line("M-22,-206 L22,-206", 1.6, ' stroke-opacity=".6"'),
        *lit(body, paint),
        _path("M-50,-140 L50,-140 L48,-34 L-48,-34 Z", _tint(gel, 0.62), LW_DETAIL),
        *say([(text, size, INK) for text, size in words], 0, -126, 88),
        _path("M-28,-46 q7,-9 14,0 t14,0 t14,0 t14,0", "none", 3.4, "", gel),
        f'<path d="{body}" fill="url(#tin-round)" fill-opacity=".6"/>',
        _highlight("M-40,-150 L-38,-20", 5, 0.6),
    ]


def running_shoes_kit(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A brush, a cloth and a bottle of cleaning gel."""
    return [
        LIGHTS,
        _shadow(200, 352, 166),
        item(*_cloth("#8fc6d8"), at="translate(140 292) scale(1.3)"),
        item(*_brush(paint, "#7fb6cf"), at="translate(150 184) rotate(-7) scale(.86)"),
        item(*_squeeze_bottle(paint, fill.base, "#2f8fb0", [("Cleaning", 19), ("Gel", 26)]), at="translate(306 352) scale(1.24)"),
    ]


def _foam_bottle(paint: str, base: str) -> list[str]:
    """A foaming pump bottle 150 wide and 300 tall, its foot at (0, 0)."""
    body = "M-74,-178 Q-74,-206 -44,-208 L44,-208 Q74,-206 74,-178 L74,-12 Q74,0 60,0 L-60,0 Q-74,0 -74,-12 Z"
    return [
        # the pump: its spout to the left, its stem and its collar
        *lit("M-62,-284 L18,-292 Q34,-292 34,-278 L34,-266 L-18,-264 L-60,-268 Z", _tint(base, 0.3), "tin-flat", 2.4),
        *lit(box(-14, -266, 28, 30, 2), "#e4e8ea", "tin-round", 2),
        *lit(box(-38, -240, 76, 36, 6), _tint(base, 0.2), "tin-round", 2.4),
        _line(" ".join(f"M{x},-236 L{x},-208" for x in range(-30, 34, 8)), 1.3, ' stroke-opacity=".5"', "#ffffff"),
        *lit(body, paint),
        _path(box(-74, -160, 148, 116), PAPER, LW_DETAIL),
        *say([("Foam", 34, INK), ("Cleaner", 24, INK), ("canvas and mesh", 14, GREY)], 0, -150, 128),
        *[_path(oval(x, y, r, r), "#ffffff", 1.4) for x, y, r in ((-42, -58, 7), (-28, -54, 10), (-10, -58, 12), (10, -55, 10), (27, -58, 11), (43, -56, 7))],
        f'<path d="{body}" fill="url(#tin-round)" fill-opacity=".6"/>',
        _highlight("M-60,-176 L-60,-16", 6, 0.5),
    ]  # fmt: skip


def trainer_foam_kit(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A foam cleaner in a pump bottle and a soft brush."""
    return [
        LIGHTS,
        _shadow(200, 350, 166),
        item(*_foam_bottle(paint, fill.base), at="translate(112 350) scale(1.06)"),
        item(*_brush(WOOD, "#f1ead8"), at="translate(280 208) rotate(-80) scale(.95)"),
    ]


def sole_whitening_kit(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """A tube of whitening paste standing on its cap, and a scrubbing pad."""
    tube = "M56,40 L216,40 L200,284 L72,284 Z"
    pad = box(-82, -62, 164, 124, 16)
    scrub = " ".join(f"M{x},{y} q5,-7 9,1 t8,-2" for y in range(-48, 58, 13) for x in range(-70 + (y % 3) * 4, 58, 24))
    return [
        LIGHTS,
        _shadow(200, 350, 162),
        item(
            *lit(tube, paint, "tin-round"),
            _path("M54,34 L218,34 L217,56 L55,56 Z", _tint(fill.accent, 0.3), LW_DETAIL),
            _line(" ".join(f"M{x},36 L{x},54" for x in range(60, 216, 6)), 1.2, ' stroke-opacity=".4"'),
            _path("M66,100 L206,100 L198,226 L74,226 Z", _tint(fill.accent, 0.72), LW_DETAIL),
            *say([("Sole", 32, INK), ("Whitening", 25, INK), ("Paste", 22, GREY)], 136, 116, 118),
            f'<path d="{tube}" fill="url(#tin-round)" fill-opacity=".4"/>',
            *lit("M84,284 L188,284 L184,350 L88,350 Z", fill.accent, "tin-round"),
            _line(" ".join(f"M{x},290 L{x},346" for x in range(94, 184, 9)), 1.4, ' stroke-opacity=".45"'),
            _highlight("M80,66 L92,272", 7, 0.7),
        ),
        item(
            *lit(box(-82, -40, 164, 124, 16), "#f0cf57", "tin-flat"),
            *lit(pad, "#5c8f86", "tin-flat"),
            _line(scrub, 1.8, ' stroke-opacity=".5"', _shade("#5c8f86", 0.5)),
            _line(scrub, 0.9, ' stroke-opacity=".5"', "#ffffff"),
            _highlight("M-68,-34 Q-66,-50 -48,-51 L10,-51", 5, 0.55),
            at="translate(280 248) rotate(8)",
        ),
    ]  # fmt: skip


def trainer_kit_tin(paint: str, fill: Fill, label: str | None, size: str = "") -> list[str]:
    """The black tin a trainer cleaning kit comes in: hinged, oblong, a trainer on its lid."""
    lid = "M62,82 Q64,66 82,66 L318,66 Q336,66 338,82 L368,236 Q370,254 350,254 L50,254 Q30,254 32,236 Z"
    front = "M31,238 L31,306 Q31,326 52,326 L348,326 Q369,326 369,306 L369,238 Q368,254 350,254 L50,254 Q32,254 31,238 Z"
    trainer = "M-92,-22 Q-84,-30 -74,-24 Q-58,-14 -44,-28 Q-34,-38 -22,-34 Q0,-6 38,2 Q82,6 88,24 L88,34 L-92,34 Q-98,4 -92,-22 Z"
    return [
        LIGHTS,
        _shadow(200, 328, 170),
        *lit(front, paint, "tin-round"),
        _line("M31,276 Q33,290 52,290 L348,290 Q367,290 369,276", 2.4, ' stroke-opacity=".7"', "#ffffff"),
        # the two hinges behind, the clasp before
        *[e for x in (104, 268) for e in lit(box(x, 58, 28, 12, 4), STEEL, "tin-steel", 1.8)],
        *lit(lid, paint, "tin-flat"),
        _line("M78,88 Q80,80 90,80 L310,80 Q320,80 322,88 L350,228 Q351,238 340,238 L60,238 Q49,238 50,228 Z", 2, "", "#c9ced2"),
        *lit(box(176, 246, 48, 40, 7), STEEL, "tin-steel", 2.2),
        _line("M186,272 L214,272", 2.4),
        f'<g transform="translate(202 134) scale(1.08 .94)">{_path(trainer, PAPER, 1.8)}{_path("M-93,34 L89,34 Q92,48 78,48 L-82,48 Q-94,48 -93,34 Z", "#c9ced2", 1.8)}'
        + _line("M-25,-17 l13,-8 M-14,-9 l14,-8 M0,-3 l13,-7 M14,3 l12,-6", 4, "", GREY)
        + _line("M-70,-20 Q-66,8 -90,18 M40,4 Q32,20 46,33 M-36,28 Q-14,6 12,2 M-22,30 Q0,14 24,8", 2, ' stroke-opacity=".6"')
        + "</g>",
        *say([(label or "Trainer", 27, PAPER), ("Cleaning Kit", 19, "#c9ced2")], 200, 186, 240),
        _highlight("M44,226 L70,94 Q73,76 92,74 L176,74", 5, 0.5),
        _highlight("M42,268 L42,304", 4, 0.4),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "polish tin, shoe": functools.partial(polish_tin, _shoe, "Shoe Polish", "black"),
    "polish tin, boot": functools.partial(polish_tin, _boot, "Boot Polish", "black"),
    "polish tin, neutral": functools.partial(polish_tin, _polished, "Wax Polish", "neutral"),
    "cream tin, boot": functools.partial(cream_tin, _boot, "Boot Cream", "neutral", False),
    "cream tin, brogue": functools.partial(cream_tin, _brogue, "Shoe Cream", "neutral", True),
    "cream tin, leather": functools.partial(cream_tin, _hide, "Leather Cream", "brown", False),
    "shine sponge": shine_sponge,
    "boot polish kit": boot_polish_kit,
    "leather boots kit": leather_boots_kit,
    "running shoes kit": running_shoes_kit,
    "sole whitening kit": sole_whitening_kit,
    "trainer foam kit": trainer_foam_kit,
    "trainer kit tin": trainer_kit_tin,
}
