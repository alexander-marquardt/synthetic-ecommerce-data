"""Bath toys, each molded as its record says (gen#1197).

:mod:`toy_looks` names the toy (a duck, a squirter, nesting cups) and the skin of its material from the
record, and :func:`bath` draws it: smooth molded parts with a window of light, a mold seam, a hole
the water leaves by. The same motif as a soft toy is sewn, not molded (:mod:`kit_soft_toys`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import INK, Fill, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_plush_parts import (
    LIGHTS,
    Outline,
    blob,
    cast,
    molded,
    oval,
    painted_eye,
    path,
    shine,
    tube,
)

BEAK, CHEEK, WATER = "#ee7f22", "#f08f8f", "#7cc3ea"
#: The black of a printed line; the kit's ink would be dashed by some house styles.
PRINT = "#22252b"


class _Mold:
    """The record's fill and its material's skin, molding one part after another."""

    def __init__(self, paint: str, base: str, skin: str) -> None:
        self.paint, self.base, self.skin = paint, base, skin

    def __call__(self, *outlines: Outline) -> list[str]:
        return [el for o in outlines for el in molded(o, self.paint, self.base, self.skin)]

    def tinted(self, outline: Outline, color: str) -> list[str]:
        return molded(outline, color, color, self.skin)

    def shine(self, cx: float, cy: float, rx: float, ry: float, lean: float = 0) -> str:
        return shine(cx, cy, rx, ry, lean, self.skin)


def _line(d: str, width: float = 3, color: str = PRINT, opacity: float = 1) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-opacity="{opacity:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def _groove(d: str, base: str) -> list[str]:
    """A line molded into the skin: its shade, and the light its lower lip catches."""
    return [
        _line(d, 2.6, _shade(base, 0.45), 0.8),
        f'<g transform="translate(1.5 2.4)">{_line(d, 1.8, "#ffffff", 0.5)}</g>',
    ]


def _drop(cx: float, cy: float, r: float) -> list[str]:
    """A drop of the water a squirter throws."""
    d = f"M{cx:g},{cy - 1.7 * r:g} Q{cx + 1.2 * r:g},{cy - 0.1 * r:g} {cx + 0.8 * r:g},{cy + 0.6 * r:g} Q{cx:g},{cy + 1.4 * r:g} {cx - 0.8 * r:g},{cy + 0.6 * r:g} Q{cx - 1.2 * r:g},{cy - 0.1 * r:g} {cx:g},{cy - 1.7 * r:g} Z"
    return [
        f'<path d="{d}" fill="{WATER}" stroke="{_shade(WATER, 0.35)}" stroke-width="1.6"/>',
        f'<ellipse cx="{cx - 0.3 * r:.1f}" cy="{cy - 0.1 * r:.1f}" rx="{0.2 * r:.1f}" ry="{0.4 * r:.1f}" fill="#ffffff" fill-opacity=".8"/>',
    ]


def duck(mold: _Mold) -> list[str]:
    """The classic bath duck: a round head on a boat of a body, its tail turned up."""
    body = blob((30, 168), (62, 196), (120, 204), (190, 196), (270, 190), (340, 214), (362, 272), (328, 330), (240, 356), (140, 356), (64, 328), (30, 258))
    wing = blob((100, 238), (166, 226), (236, 246), (224, 290), (178, 314), (126, 298), (96, 272), (72, 246))
    head = oval(258, 122, 86, 84)
    beak = blob((318, 122), (336, 112), (366, 126), (374, 140), (352, 150), (322, 150))
    lower = blob((318, 142), (350, 146), (356, 158), (336, 166), (314, 158))
    return [
        *mold(body),
        *_groove("M44,300 Q180,346 350,298", mold.base),
        mold.shine(62, 232, 9, 24, 14),
        cast(wing, 3, 6),
        *mold(wing),
        *_groove("M116,262 Q160,264 208,256 M126,282 Q164,286 204,274", mold.base),
        mold.shine(138, 244, 22, 5, 2),
        cast(head, -2, 10),
        *mold(head),
        *mold.tinted(lower, _shade(BEAK, 0.14)),
        *mold.tinted(beak, BEAK),
        mold.shine(342, 124, 9, 3.5, 14),
        painted_eye(284, 104, 14),
        f'<ellipse cx="256" cy="146" rx="15" ry="10" fill="{CHEEK}" fill-opacity=".7"/>',
        mold.shine(216, 80, 20, 11, -42),
        mold.shine(194, 108, 4.5, 8, 12),
    ]


def _bird_relief(cx: float, cy: float, s: float, color: str) -> list[str]:
    """The small bird molded on a cup."""
    def at(*points: tuple[float, float]) -> str:
        return path(blob(*[(cx + s * x, cy + s * y) for x, y in points]))

    edge = f'stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"'
    return [
        f'<path d="{at((-22, 0), (-42, -12), (-38, 6), (-22, 12))}" fill="{color}" {edge}/>',
        f'<path d="{at((22, -12), (40, -5), (22, 1))}" fill="{BEAK}" {edge}/>',
        f'<path d="{at((-28, 2), (-14, -12), (2, -22), (20, -20), (27, -6), (20, 12), (0, 22), (-20, 16))}" fill="{color}" {edge}/>',
        f'<path d="{at((-16, 2), (0, -4), (8, 4), (-2, 12), (-14, 10))}" fill="{_shade(color, 0.16)}" {edge}/>',
        f'<circle cx="{cx + 13 * s:.1f}" cy="{cy - 9 * s:.1f}" r="{2.8 * s:.1f}" fill="{INK}"/>',
    ]


def cups(mold: _Mold) -> list[str]:
    """Four nesting cups stacked into a tower, the largest at the foot, a bird molded on each."""
    out: list[str] = []
    #: (top of the wall, foot, half width at the top, half width at the foot), largest first
    rows = ((266, 350, 128, 146), (186, 270, 104, 121), (112, 190, 82, 97), (44, 116, 61, 75))
    shades = (mold.base, _tint(mold.base, 0.32), _shade(mold.base, 0.2), _tint(mold.base, 0.55))
    for (top, foot, narrow, wide), color in zip(rows, shades, strict=True):
        bow, rim = narrow * 0.13, wide + 8
        wall: Outline = [
            (200 - narrow, top + 8), (200 - narrow + 8, top), (200 + narrow - 8, top), (200 + narrow, top + 8),
            (200 + wide, foot - 14), *[(200 + wide * k / 6, foot - 14 + bow * (1 - (k / 6) ** 2)) for k in range(5, -6, -1)], (200 - wide, foot - 14),
        ]  # fmt: skip
        lip: Outline = [
            *[(200 + rim * k / 6, foot - 16 + bow * (1 - (k / 6) ** 2)) for k in range(-6, 7)],
            *[(200 + rim * k / 6, foot - 2 + bow * (1 - (k / 6) ** 2)) for k in range(6, -7, -1)],
        ]
        paint = mold.paint if color == mold.base else color
        deep = f"M{200 - narrow + 12},{top + 12} Q200,{top + 12 + bow:.0f} {200 + narrow - 12},{top + 12}"
        cup = [
            *molded(wall, paint, color, mold.skin),
            *_groove(deep, color),
            *molded(lip, paint, color, mold.skin),
            mold.shine(200 - narrow + 12, (top + foot) / 2, 5, (foot - top) * 0.2, 9),
            *_bird_relief(200, (top + foot) / 2 + 3, (foot - top) / 72, _tint(color, 0.72)),
        ]
        out.append(f'<g class="cup">{"".join(cup)}</g>')
    return out


def _whale_body(mold: _Mold) -> list[str]:
    fluke = blob((292, 196), (302, 146), (272, 112), (304, 100), (332, 122), (352, 98), (374, 112), (366, 152), (346, 184), (346, 236), (300, 262))
    body = blob((30, 238), (46, 158), (110, 108), (196, 106), (276, 146), (332, 200), (344, 256), (308, 318), (216, 348), (112, 346), (46, 310))
    return [*mold(fluke), *mold(body)]


def _whale_face(mold: _Mold) -> list[str]:
    return [
        painted_eye(104, 212, 13),
        _line("M44,250 Q80,274 126,254", 3.4),
        f'<ellipse cx="140" cy="236" rx="14" ry="9" fill="{CHEEK}" fill-opacity=".75"/>',
        mold.shine(92, 152, 27, 11, -38),
        mold.shine(60, 194, 5, 10, 20),
    ]


def squirting_whale(mold: _Mold) -> list[str]:
    """A whale that squirts from its blowhole and opens in two at the seam round its middle."""
    fin = blob((188, 262), (232, 252), (262, 290), (250, 330), (222, 334), (196, 308))
    spout = blob((156, 116), (160, 90), (196, 88), (206, 112), (182, 122))
    jet = "M180,90 Q178,62 146,50 M182,90 Q184,58 218,48 M181,88 L181,44"
    tab = blob((330, 262), (356, 262), (362, 276), (350, 288), (322, 286))
    return [
        _line(jet, 9, _shade(WATER, 0.3)),
        _line(jet, 6, WATER),
        *_drop(134, 66, 7),
        *_drop(232, 64, 7),
        *mold(spout),
        f'<ellipse cx="180" cy="94" rx="12" ry="4.5" fill="{_shade(mold.base, 0.6)}" stroke="{INK}" stroke-width="1.6"/>',
        *mold(tab),
        *_whale_body(mold),
        # the two halves: the line they part on, and the lip that seals it
        *_groove("M34,276 Q120,304 208,296 Q290,286 340,262", mold.base),
        *_groove("M36,286 Q120,314 210,306 Q290,296 338,272", mold.base),
        *_groove("M104,324 Q112,334 122,340 M150,330 Q156,338 164,344", mold.base),
        cast(fin, 3, 6),
        *mold(fin),
        mold.shine(216, 272, 10, 4, 20),
        *_whale_face(mold),
    ]


def whale_and_cups(mold: _Mold) -> list[str]:
    """A floating whale over its three stacking cups: one pours, one sieves and one sprinkles."""
    out = [f'<g transform="translate(24 -46) scale(.88)">{"".join([*_whale_body(mold), *_groove("M40,282 Q120,310 208,302 Q290,292 336,268", mold.base), *_whale_face(mold)])}</g>']
    colors = (_tint(mold.base, 0.35), _tint(mold.base, 0.82), _tint(mold.base, 0.58))
    for (cx, half), color, use in zip(((88, 56), (200, 56), (312, 56)), colors, ("pour", "sieve", "sprinkle"), strict=True):
        top, foot = 244, 354
        wall: Outline = [(cx - half, top), (cx + half, top), (cx + half - 10, foot - 6), *[(cx + (half - 10) * k / 5, foot - 6 + 8 * (1 - (k / 5) ** 2)) for k in range(4, -5, -1)], (cx - half + 10, foot - 6)]
        cup = [
            *(mold.tinted(blob((cx - half + 6, top - 4), (cx - half - 8, top - 6), (cx - half - 4, top + 14), (cx - half + 8, top + 26)), color) if use == "pour" else []),
            *mold.tinted(wall, color),
            *mold.tinted(oval(cx, top, half + 3, 13), color),
            f'<ellipse cx="{cx}" cy="{top + 1}" rx="{half - 5}" ry="8" fill="{_shade(color, 0.4)}" stroke="{INK}" stroke-width="1.6"/>',
            mold.shine(cx - half + 15, top + 52, 5, 22, -5),
        ]
        holes = {
            "pour": [],
            "sieve": [(cx + dx, y, 6) for y in (280, 302, 324) for dx in (-20, 0, 20)],
            "sprinkle": [(cx + dx, 328 - abs(dx) * 0.1, 3) for dx in (-28, -14, 0, 14, 28)],
        }[use]
        cup += [f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{_shade(color, 0.6)}" stroke="{INK}" stroke-width="1.2"/>' for x, y, r in holes]
        if use != "sieve":
            cup += [_line(f"M{cx - 26},{296 - 4 * k} q13,-10 26,0 t26,0", 3, _shade(color, 0.3)) for k in ((0, -5) if use == "pour" else (0,))]
        out.append(f'<g class="cup">{"".join(cup)}</g>')
    return out


def floating_cat(mold: _Mold) -> list[str]:
    """One of a set of cats cut from a thick sheet that floats and clings to the wet bath."""
    shape = blob((74, 48), (102, 46), (150, 88), (200, 82), (250, 88), (298, 46), (326, 48), (334, 130), (330, 196), (300, 234), (326, 296), (314, 346), (252, 356), (200, 350), (148, 356), (86, 346), (74, 296), (100, 234), (70, 196), (66, 130))
    thick = [(x + 9, y + 8) for x, y in shape]
    pale = _tint(mold.base, 0.6)
    tail = "M270,322 Q318,300 292,262"
    return [
        *mold.tinted(thick, _shade(mold.base, 0.3)),
        *mold(shape),
        *mold.tinted(blob((90, 74), (128, 100), (92, 128)), CHEEK),
        *mold.tinted(blob((310, 74), (272, 100), (308, 128)), CHEEK),
        *mold.tinted(oval(200, 296, 52, 40), pale),
        *_groove(tail, mold.base),
        *_groove("M168,352 L168,332 M232,352 L232,332 M118,236 Q200,262 282,236", mold.base),
        painted_eye(150, 154, 16),
        painted_eye(250, 154, 16),
        f'<path d="{path(blob((186, 178), (200, 174), (214, 178), (200, 194)))}" fill="{CHEEK}" stroke="{INK}" stroke-width="2"/>',
        _line("M200,194 L200,202 Q186,216 172,204 M200,202 Q214,216 228,204", 3.6),
        _line("M132,186 L88,178 M132,198 L90,204 M268,186 L312,178 M268,198 L310,204", 2.6),
        mold.shine(110, 158, 8, 26, 8),
    ]


def squirting_dinosaur(mold: _Mold) -> list[str]:
    """A fat dinosaur to squeeze, plates down its back, squirting from the hole in its mouth."""
    tail = tube([(120, 286), (66, 296), (38, 250)], 52, 34, 12)
    body = blob((78, 262), (108, 180), (176, 144), (244, 160), (292, 214), (296, 282), (260, 330), (176, 340), (104, 322))
    head = blob((186, 112), (212, 58), (268, 44), (318, 66), (346, 104), (342, 146), (300, 176), (238, 176), (196, 152))
    plates = [
        ((58, 252), (34, 214), (82, 222)), ((90, 214), (66, 158), (124, 172)), ((126, 176), (112, 112), (172, 142)),
        ((166, 142), (150, 78), (208, 102)), ((196, 94), (194, 38), (242, 56)),
    ]  # fmt: skip
    plate = _shade(mold.base, 0.28)
    feet = [oval(126, 326, 40, 30), oval(248, 328, 42, 30)]
    jet = "M344,130 Q360,134 366,150"
    return [
        *[el for tri in plates for el in mold.tinted(blob(*tri), plate)],
        *mold(tail),
        *mold(body),
        *mold.tinted(blob((206, 196), (262, 196), (284, 242), (270, 306), (222, 322), (190, 262)), _tint(mold.base, 0.5)),
        *_groove("M204,226 Q242,238 278,224 M196,262 Q238,274 284,258 M206,294 Q240,304 274,290", _tint(mold.base, 0.5)),
        *mold(*feet),
        *_groove("M104,340 l0,10 M122,344 l0,11 M140,342 l0,10 M228,342 l0,10 M248,346 l0,11 M268,342 l0,10", mold.base),
        *mold(tube([(198, 220), (188, 248), (206, 266)], 18, 17, 15)),
        mold.shine(128, 206, 26, 11, -46),
        *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="{plate}" fill-opacity=".75"/>' for x, y, r in ((112, 262, 9), (138, 246, 6), (130, 282, 6), (82, 288, 6))],
        cast(head, -2, 9),
        *mold(head),
        painted_eye(268, 92, 14),
        _line("M262,138 Q300,152 330,140", 3.4),
        f'<circle cx="336" cy="132" r="7" fill="{_shade(mold.base, 0.7)}" stroke="{INK}" stroke-width="1.8"/>',
        _line("M322,92 l4,5", 4),
        _line(jet, 8, _shade(WATER, 0.3)),
        _line(jet, 5.4, WATER),
        *_drop(356, 178, 7),
        *_drop(368, 204, 5),
        *_drop(350, 214, 5),
        f'<ellipse cx="244" cy="126" rx="13" ry="9" fill="{CHEEK}" fill-opacity=".7"/>',
        mold.shine(232, 70, 18, 8, -30),
    ]


#: The toy's name in :data:`toy_looks.TOYS` -> its drawing.
TOYS: dict[str, Callable[[_Mold], list[str]]] = {
    "duck": duck, "cups": cups, "squirting whale": squirting_whale, "whale and cups": whale_and_cups,
    "floating cat": floating_cat, "squirting dinosaur": squirting_dinosaur,
}  # fmt: skip


def bath(paint: str, fill: Fill, label: str | None, toy: str, skin: str) -> list[str]:
    """The bath toy ``toy``, molded in the record's fill with its material's ``skin``."""
    return [LIGHTS, _shadow(200, 354, 130), *TOYS[toy](_Mold(paint, fill.base, skin))]


DRAWINGS = {"bath toy": bath}
