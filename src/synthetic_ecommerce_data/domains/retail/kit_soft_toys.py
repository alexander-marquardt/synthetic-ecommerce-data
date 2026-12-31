"""Soft toys, each sewn as its record says (gen#1197).

:mod:`toy_looks` names the toy (an owl, a duckling, a lion mascot) and its cloth from the record, and
:func:`soft` draws it: stuffed parts in the cloth, felt wings, beaks and spines, stitched eyes and
seams. The same motif as a bath toy is molded, not sewn (:mod:`kit_bath_toys`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import Fill, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_plush_parts import (
    LIGHTS,
    Outline,
    blob,
    cast,
    felt,
    mirrored,
    oval,
    path,
    seam,
    sewn,
    stitched_eye,
    thread,
    tube,
)

#: Felt for a beak and feet, and the pink of a nose, an ear and a paw pad.
FELT_BEAK, PINK = "#e8963a", "#e6a0a8"
THREAD = "#22252b"


class _Cloth:
    """The record's fill and cloth, sewing one part after another."""

    def __init__(self, paint: str, base: str, cloth: str) -> None:
        self.paint, self.base, self.cloth = paint, base, cloth
        #: The paler cloth of a tummy, a muzzle or a sole.
        self.pale = _tint(base, 0.55)

    def __call__(self, *outlines: Outline) -> list[str]:
        return [el for o in outlines for el in sewn(o, self.paint, self.base, self.cloth)]

    def pair(self, outline: Outline) -> list[str]:
        return self(outline, mirrored(outline))

    def patch(self, outline: Outline, color: str | None = None) -> list[str]:
        """A panel of paler cloth, short in the pile, sewn into a part."""
        own = color or self.pale
        cloth = "plush" if self.cloth == "fur" else self.cloth
        return sewn(outline, own, own, cloth)


def _line(d: str, color: str = THREAD, width: float = 3) -> str:
    """A line of embroidery."""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def _on(base: str) -> str:
    """Thread that shows on ``base``."""
    dark = sum(int(base[i : i + 2], 16) for i in (1, 3, 5)) < 3 * 110
    return "#f1ece2" if dark else THREAD


# --------------------------------------------------------------------------
# Cats, a beast and a lion
# --------------------------------------------------------------------------


def _cat_body(sew: _Cloth, tail: Outline) -> list[str]:
    """A floppy sitting body, its legs spread in front and a paw pad on each foot."""
    foot = oval(76, 322, 44, 36, -14)
    return [
        *sew(tail),
        *sew(blob((200, 168), (262, 196), (296, 272), (282, 338), (200, 356), (118, 338), (104, 272), (138, 196))),
        *sew.patch(oval(200, 288, 56, 54)),
        *sew.pair(tube([(116, 318), (96, 324), (78, 324)], 36, 37, 38)),
        *sew.pair(foot),
        *felt(oval(70, 326, 19, 15, -14), PINK, stitched=False),
        *felt(mirrored(oval(70, 326, 19, 15, -14)), PINK, stitched=False),
        *sew.pair(tube([(142, 210), (112, 242), (100, 280)], 24, 25, 27)),
    ]


def _cat_head(sew: _Cloth, eyes: str = THREAD) -> list[str]:
    ear = blob((92, 112), (86, 40), (104, 34), (158, 66), (150, 100))
    inner = blob((106, 96), (102, 58), (140, 74), (138, 92))
    return [
        cast(oval(200, 132, 100, 82), 2, 9),
        *sew.pair(ear),
        *felt(inner, PINK, stitched=False),
        *felt(mirrored(inner), PINK, stitched=False),
        *sew(oval(200, 130, 114, 84)),
        *sew.patch(oval(200, 160, 48, 33)),
        stitched_eye(152, 124, 12, 15, eyes),
        stitched_eye(248, 124, 12, 15, eyes),
        *felt(blob((184, 140), (200, 136), (216, 140), (200, 156)), PINK, stitched=False),
        _line("M200,156 L200,166 Q188,180 174,170 M200,166 Q212,180 226,170"),
    ]


def _whiskers(base: str) -> str:
    return _line("M136,158 L84,150 M136,168 L88,174 M264,158 L316,150 M264,168 L312,174", _on(base), 2)


def cat(sew: _Cloth) -> list[str]:
    tail = tube([(262, 320), (330, 300), (346, 236), (322, 196)], 20, 20, 19, 17)
    return [*_cat_body(sew, tail), *_cat_head(sew), _whiskers(sew.base)]


def ghost_cat(sew: _Cloth) -> list[str]:
    """The ghost's cat: eyes that glow in the dark, in a halo of their own light."""
    tail = tube([(262, 320), (330, 300), (346, 236), (322, 196)], 20, 20, 19, 17)
    glow = [
        f'<ellipse cx="{x}" cy="124" rx="{rx}" ry="{ry}" fill="#b8f56a" fill-opacity="{o}"/>'
        for x in (152, 248)
        for rx, ry, o in ((30, 33, 0.28), (22, 25, 0.5))
    ]
    pupils = [f'<ellipse cx="{x}" cy="124" rx="3.6" ry="12" fill="{THREAD}"/>' for x in (152, 248)]
    head = _cat_head(sew, "#8fdc3c")
    return [*_cat_body(sew, tail), *head[:-6], *glow, *head[-6:], *pupils, _whiskers(sew.base)]


def _mane(color: str, reach: float = 1.0) -> list[str]:
    ring = [
        (200 + (134 if k % 2 else 118) * reach * c, 130 + (112 if k % 2 else 96) * reach * s)
        for k, (c, s) in enumerate(_turns(18))
    ]
    return sewn(blob(*ring), color, color, "fur")


def _turns(n: int) -> list[tuple[float, float]]:
    return [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]


def lion(sew: _Cloth) -> list[str]:
    """A team's lion mascot: a full mane, a tufted tail and a baseball cap."""
    mane, cap = _shade(sew.base, 0.32), "#b3282d"
    tail = tube([(262, 326), (328, 318), (346, 262)], 11, 10, 10)
    crown = blob((112, 92), (128, 44), (200, 26), (272, 44), (288, 92), (200, 80))
    peak = blob((104, 94), (200, 76), (296, 94), (290, 112), (200, 98), (110, 112))
    return [
        *sew(tail),
        *sewn(oval(346, 246, 17, 26), mane, mane, "fur"),
        *_cat_body(sew, oval(200, 330, 60, 20)),
        *_mane(mane),
        *sew.pair(oval(108, 84, 24, 24)),
        *_cat_head(sew)[9:],
        *sewn(crown, cap, cap, "cotton"),
        seam("M200,28 L200,80 M154,36 Q142,58 142,84 M246,36 Q258,58 258,84", cap),
        cast(peak, 1, 8),
        *felt(peak, _shade(cap, 0.16)),
        *felt(oval(200, 28, 8, 5), cap, stitched=False),
        *felt(oval(200, 60, 17, 15), "#f4efe4", stitched=False),
        _line("M193,52 L193,68 L207,68", cap, 4),
    ]


def beast(sew: _Cloth) -> list[str]:
    """A gentle beast: horns, a shaggy mane and brows, under a velvet cape tied at the neck."""
    wine, horn = "#7a2136", "#e9dfc6"
    cape = blob((200, 170), (300, 186), (352, 290), (350, 346), (200, 352), (50, 346), (48, 290), (100, 186))
    horns = tube([(120, 78), (88, 62), (84, 36)], 14, 11, 5)
    collar = blob((110, 206), (200, 226), (290, 206), (284, 228), (200, 248), (116, 228))
    fangs = [f'<path d="M{x - 5},172 L{x},184 L{x + 5},172 Z" fill="#ffffff" stroke="{THREAD}" stroke-width="1.2"/>' for x in (182, 218)]
    return [
        *sewn(cape, wine, wine, "velvet"),
        _line("M88,232 Q72,290 74,340 M312,232 Q328,290 326,340", _shade(wine, 0.4), 4),
        *_cat_body(sew, oval(200, 330, 60, 20)),
        *_mane(_shade(sew.base, 0.3), 0.98),
        *sewn(collar, wine, wine, "velvet"),
        *felt(oval(200, 236, 12, 12), "#e2b84a", stitched=False),
        *felt(horns, horn, stitched=False),
        *felt(mirrored(horns), horn, stitched=False),
        *_cat_head(sew)[9:],
        *fangs,
        *felt(blob((128, 108), (150, 92), (172, 92), (174, 101), (152, 103), (134, 116)), _shade(sew.base, 0.45), stitched=False),
        *felt(mirrored(blob((128, 108), (150, 92), (172, 92), (174, 101), (152, 103), (134, 116))), _shade(sew.base, 0.45), stitched=False),
    ]


# --------------------------------------------------------------------------
# Birds
# --------------------------------------------------------------------------


def _owl_face(cy: float, base: str, asleep: bool = False) -> list[str]:
    """Two felt disks, an embroidered eye on each, and a felt beak between them."""
    out: list[str] = []
    for cx in (152, 248):
        out += felt(oval(cx, cy, 46, 46), "#f4efe4")
        if asleep:
            out.append(_line(f"M{cx - 22},{cy - 2} Q{cx},{cy + 20} {cx + 22},{cy - 2} M{cx - 12},{cy + 9} l-5,9 M{cx},{cy + 12} l0,10 M{cx + 12},{cy + 9} l5,9", THREAD, 3.4))
        else:
            out += [thread(path(oval(cx, cy, 27, 27)), _shade(base, 0.35), 2.4), stitched_eye(cx, cy, 16, 17)]
    return [*out, *felt(blob((182, cy + 14), (200, cy + 6), (218, cy + 14), (200, cy + 48)), FELT_BEAK)]


def owl(sew: _Cloth) -> list[str]:
    """A round owl with felt wings and embroidered eyes."""
    body = blob((90, 44), (136, 62), (200, 56), (264, 62), (310, 44), (330, 130), (334, 226), (290, 320), (200, 350), (110, 320), (66, 226), (70, 130))
    wing = blob((78, 148), (112, 172), (124, 238), (100, 306), (58, 290), (36, 226), (50, 170))
    chest = " ".join(f"M{x},{y} q9,12 18,0" for y, xs in ((236, (146, 172, 198, 224, 238)[:4]), (262, (158, 184, 210)), (288, (146, 172, 198, 224)), (312, (172, 198))) for x in xs)
    feather = _shade(sew.base, 0.3)
    return [
        *felt(oval(158, 346, 32, 15), FELT_BEAK),
        *felt(oval(242, 346, 32, 15), FELT_BEAK),
        *sew(body),
        *sew.patch(oval(200, 264, 76, 72)),
        _line(chest, _shade(sew.base, 0.4), 3),
        cast(wing, 5, 4),
        *felt(wing, feather),
        *felt(mirrored(wing), feather),
        thread("M58,214 Q80,228 112,216 M64,250 Q84,264 114,250", _tint(feather, 0.55)),
        thread("M342,214 Q320,228 288,216 M336,250 Q316,264 286,250", _tint(feather, 0.55)),
        *_owl_face(136, sew.base),
    ]


def sleep_owl(sew: _Cloth) -> list[str]:
    """A flat owl to hold at night: long wings, closed eyes and a loop for a buggy."""
    body = blob((116, 74), (156, 86), (200, 80), (244, 86), (284, 74), (300, 150), (290, 250), (274, 346), (200, 354), (126, 346), (110, 250), (100, 150))
    wing = blob((120, 160), (74, 176), (34, 226), (30, 304), (52, 328), (84, 300), (120, 292))
    rim = "M42,300 Q44,238 80,192 M62,310 Q66,254 98,214"
    return [
        _line("M186,86 Q170,40 200,38 Q230,40 214,86", _shade(sew.base, 0.45), 11),
        _line("M186,86 Q170,40 200,38 Q230,40 214,86", _tint(sew.base, 0.3), 7),
        *sew.pair(wing),
        thread(rim, _tint(sew.base, 0.7)),
        f'<g transform="translate(400 0) scale(-1 1)">{thread(rim, _tint(sew.base, 0.7))}</g>',
        cast(body, 0, 6),
        *sew(body),
        *sew.patch(blob((146, 224), (200, 212), (254, 224), (252, 322), (200, 332), (148, 322))),
        thread("M134,334 Q200,344 266,334", _shade(sew.base, 0.4)),
        _line("M200,252 q-22,-20 -22,2 q2,16 22,28 q20,-12 22,-28 q0,-22 -22,-2 Z", "#c96a72", 3.4),
        *_owl_face(150, sew.base, asleep=True),
    ]


def small_bird(sew: _Cloth) -> list[str]:
    """A small round bird with a crinkly tummy of printed cloth and a ribbon loop on its back."""
    body = blob((60, 226), (88, 140), (170, 96), (262, 96), (330, 158), (340, 240), (290, 320), (190, 342), (100, 312))
    tail = blob((96, 210), (52, 156), (30, 170), (34, 226), (44, 272), (96, 270))
    tummy = blob((150, 262), (240, 226), (322, 216), (322, 264), (282, 314), (196, 334), (150, 312))
    wing = blob((112, 206), (176, 168), (232, 194), (224, 240), (170, 266), (122, 248))
    print_ = _tint(sew.base, 0.8)
    dots = [f'<circle cx="{x}" cy="{y}" r="5" fill="{sew.base}"/>' for x, y in ((186, 292), (222, 306), (212, 272), (252, 286), (248, 252), (284, 258), (282, 296), (308, 234), (176, 318))]
    ribbon = "M176,108 Q130,40 172,36 Q220,36 196,106"
    return [
        _line(ribbon, "#7c5a86", 15),
        _line(ribbon, "#b794c4", 11),
        thread(ribbon, "#efe3f4", 1.6),
        *sew(tail),
        thread("M46,178 L92,224 M44,250 L92,246", _tint(sew.base, 0.7)),
        *felt(blob((322, 156), (368, 178), (322, 200), (312, 178)), FELT_BEAK),
        *sew(body),
        *sewn(tummy, print_, print_, "cotton"),
        *dots,
        _line("M196,262 l10,8 l-6,9 l10,8 M232,244 l9,9 l-7,9 l9,9 M264,268 l10,8 l-7,9 l8,8 M298,236 l8,9 l-7,9 l8,8 M206,304 l10,6 l-4,9 M160,290 l9,8 l-5,9", _shade(print_, 0.3), 1.8),
        cast(wing, 2, 6),
        *felt(wing, _shade(sew.base, 0.18)),
        thread("M142,222 Q172,226 206,204 M150,240 Q180,242 212,222", _tint(sew.base, 0.7)),
        stitched_eye(272, 156, 11, 12),
        *felt(oval(248, 186, 13, 9), PINK, stitched=False),
    ]


def _waterbird(sew: _Cloth, wing_color: str, beak: list[str], feet: Outline, tail: Outline) -> list[str]:
    """A plump bird that sits side on, its breast clear on the right (a film's emblem goes there)."""
    body = blob((52, 236), (92, 180), (180, 166), (262, 172), (326, 206), (338, 258), (302, 318), (200, 338), (100, 320))
    head = oval(250, 116, 82, 78)
    wing = blob((84, 226), (150, 192), (226, 214), (232, 254), (184, 294), (116, 290), (62, 250))
    return [
        *felt([(x - 58, y) for x, y in feet], FELT_BEAK),
        *felt(feet, FELT_BEAK),
        *sew(tail),
        *sew(body),
        *beak,
        cast(head, 0, 10),
        *sew(head),
        cast(wing, 3, 7),
        *sewn(wing, wing_color, wing_color, sew.cloth),
        thread("M98,244 Q150,240 206,232 M116,266 Q160,266 210,252", _tint(wing_color, 0.7)),
        stitched_eye(280, 102, 11, 13),
    ]


def duckling(sew: _Cloth) -> list[str]:
    beak = felt(blob((312, 108), (342, 112), (368, 128), (344, 146), (312, 146)), FELT_BEAK)
    tail = blob((96, 206), (62, 176), (36, 178), (40, 226), (72, 268))
    foot = blob((200, 330), (242, 326), (268, 342), (250, 356), (204, 356), (186, 344))
    tuft = sewn(tube([(244, 48), (232, 34), (246, 26)], 8, 7, 5), sew.base, sew.base, sew.cloth)
    return [*tuft, *_waterbird(sew, _shade(sew.base, 0.1), beak, foot, tail),
            *felt(oval(238, 140, 14, 9), "#f0a48c", stitched=False),
            _line("M320,128 Q340,134 360,129", _shade(FELT_BEAK, 0.45), 2.2)]  # fmt: skip


def seagull(sew: _Cloth) -> list[str]:
    grey = "#9a9ca0"
    beak = felt(blob((314, 104), (350, 106), (372, 124), (364, 140), (346, 132), (312, 136)), "#eeb93c")
    tail = blob((104, 214), (50, 206), (28, 222), (34, 250), (84, 262))
    foot = blob((200, 330), (242, 326), (268, 342), (250, 356), (204, 356), (186, 344))
    return [*_waterbird(sew, grey, beak, foot, tail),
            *felt(blob((76, 268), (52, 262), (30, 274), (56, 288), (92, 284)), "#3a3d44", stitched=False),
            '<circle cx="352" cy="124" r="4.5" fill="#cf3b32"/>',
            _line("M318,120 Q340,122 356,118", _shade("#eeb93c", 0.45), 2),
            _line("M262,84 L294,80", THREAD, 4)]  # fmt: skip


# --------------------------------------------------------------------------
# A whale, dinosaurs and a star
# --------------------------------------------------------------------------


def whale(sew: _Cloth) -> list[str]:
    """A long, squashy whale with a stitched smile and a ribbed belly."""
    fluke = blob((300, 176), (296, 122), (262, 92), (292, 78), (326, 96), (344, 76), (370, 86), (364, 126), (342, 160), (344, 214), (300, 240))
    body = blob((34, 226), (52, 148), (120, 102), (206, 104), (276, 146), (330, 172), (346, 218), (310, 282), (220, 322), (118, 322), (50, 286))
    belly = blob((40, 254), (110, 270), (200, 264), (298, 230), (328, 236), (300, 290), (220, 321), (118, 321), (56, 292))
    fin = blob((176, 246), (224, 236), (252, 276), (244, 330), (214, 336), (186, 300))
    ribs = "M76,276 Q86,296 104,316 M112,280 Q122,302 134,320 M150,280 Q158,302 166,322 M270,254 Q272,280 260,308 M298,244 Q302,262 294,288"
    return [
        *sew(fluke),
        seam("M322,100 Q326,130 324,164", sew.base),
        *sew(body),
        *sew.patch(belly),
        _line(ribs, _shade(sew.pale, 0.35), 2.4),
        seam("M58,150 Q160,90 290,158", sew.base),
        cast(fin, 4, 5),
        *sew(fin),
        stitched_eye(108, 206, 12, 14),
        _line("M46,238 Q80,264 128,240", _on(sew.base), 4),
        *felt(oval(136, 232, 13, 9), PINK, stitched=False),
    ]


def _dino_eye(cx: float, cy: float) -> str:
    return stitched_eye(cx, cy, 11, 13)


def big_foot(sew: _Cloth, brows: bool = False) -> list[str]:
    """A big-footed dinosaur sitting up, felt spines down its back and a long tail round it."""
    tail = tube([(130, 316), (74, 330), (38, 296), (36, 246)], 44, 34, 22, 9)
    body = blob((150, 156), (232, 150), (286, 196), (300, 270), (274, 338), (190, 352), (108, 332), (88, 262), (104, 196))
    head = blob((126, 100), (156, 50), (222, 40), (268, 66), (330, 82), (362, 116), (340, 156), (270, 172), (190, 172), (138, 146))
    spine = [
        ((44, 238), (18, 216), (52, 212)), ((40, 284), (12, 268), (38, 250)), ((66, 316), (24, 322), (46, 292)),
        ((96, 262), (56, 236), (90, 218)), ((100, 214), (64, 180), (112, 170)),
        ((126, 152), (82, 126), (128, 104)), ((132, 104), (98, 60), (152, 58)), ((160, 62), (150, 18), (200, 42)),
    ]  # fmt: skip
    foot = oval(150, 326, 52, 34, -8)
    return [
        *[el for tri in spine for el in felt(blob(*tri), _shade(sew.base, 0.38))],
        *sew(tail, body),
        *sew.patch(blob((178, 196), (226, 196), (258, 246), (240, 312), (184, 322), (146, 282), (150, 226))),
        _line("M154,228 Q200,240 248,226 M148,290 Q196,302 250,286", _shade(sew.pale, 0.3), 2.2),
        *sew(tube([(126, 206), (112, 238), (132, 262)], 20, 19, 17)),
        *sew(tube([(268, 206), (292, 230), (288, 256)], 20, 19, 17)),
        *sew(foot, oval(258, 328, 54, 34, 8)),
        *felt(oval(142, 330, 26, 18, -8), sew.pale),
        *felt(oval(268, 332, 26, 18, 8), sew.pale),
        cast(head, 0, 9),
        *sew(head),
        _dino_eye(238, 88),
        _line("M262,140 Q312,152 344,130", _on(sew.base), 3.6),
        _line("M336,104 l5,5", _on(sew.base), 4.5),
        *felt(oval(222, 126, 14, 10), PINK, stitched=False),
        *([_line("M220,70 L252,60", _on(sew.base), 4)] if brows else []),
    ]


def nervous(sew: _Cloth) -> list[str]:
    """The film's nervous dinosaur: a worried brow."""
    return big_foot(sew, brows=True)


def long_neck(sew: _Cloth) -> list[str]:
    """A long-necked dinosaur that sits on weighted feet."""
    tail = tube([(120, 312), (74, 326), (42, 296), (40, 242)], 46, 32, 20, 8)
    body = blob((186, 168), (264, 178), (312, 236), (314, 306), (270, 348), (180, 354), (96, 340), (76, 276), (104, 212))
    neck = tube([(200, 262), (212, 190), (216, 130), (236, 84)], 74, 54, 42, 40)
    head = blob((186, 82), (210, 46), (256, 38), (312, 60), (350, 88), (344, 122), (298, 134), (232, 130), (196, 114))
    spots = [oval(x, y, r, r * 0.86) for x, y, r in ((104, 262, 15), (134, 224, 12), (182, 176, 10), (188, 134, 9), (90, 304, 10))]
    tummy = blob((220, 208), (258, 220), (284, 264), (276, 318), (216, 334), (168, 300), (176, 240))
    return [
        *sew(tail, body, neck),
        # one panel, so the neck runs into the body without a line across it
        *sew.patch(tummy),
        *[el for s in spots for el in felt(s, _shade(sew.base, 0.24), stitched=False)],
        *sew(tube([(286, 220), (322, 250), (330, 282)], 22, 21, 19)),
        *sew(tube([(150, 218), (128, 250), (136, 284)], 22, 21, 19)),
        *sew(oval(148, 330, 54, 32, -6), oval(266, 332, 56, 32, 6)),
        *felt(oval(140, 334, 27, 17, -6), sew.pale),
        *felt(oval(276, 336, 27, 17, 6), sew.pale),
        cast(head, -2, 9),
        *sew(head),
        _dino_eye(254, 78),
        _line("M272,112 Q314,120 338,104", _on(sew.base), 3.6),
        _line("M328,80 l5,5", _on(sew.base), 4.5),
        *felt(oval(242, 106, 12, 8), PINK, stitched=False),
    ]


def star(sew: _Cloth) -> list[str]:
    """A squashy star: five stuffed points, a seam from its middle to each valley, and a face."""
    # up is the first point; each point is three points wide, so it is blunt and stuffed
    ray = [(math.sin(math.pi * k / 25), math.cos(math.pi * k / 25)) for k in range(50)]
    reach = {0: 178, 1: 169, 2: 144, 3: 0, 4: 0, 5: 112, 6: 0, 7: 0, 8: 144, 9: 169}
    points = [(200 + reach[k % 10] * s, 208 - reach[k % 10] * c) for k, (s, c) in enumerate(ray) if reach[k % 10]]
    folds = " ".join(f"M{200 + 106 * s:.0f},{208 - 106 * c:.0f} L{200 + 80 * s:.0f},{208 - 80 * c:.0f}" for k, (s, c) in enumerate(ray) if k % 10 == 5)
    return [
        *sew(blob(*points)),
        seam(folds, sew.base),
        stitched_eye(166, 190, 13, 16),
        stitched_eye(234, 190, 13, 16),
        _line("M176,222 Q200,248 224,222", _on(sew.base), 4),
        *felt(oval(140, 220, 16, 11), PINK, stitched=False),
        *felt(oval(260, 220, 16, 11), PINK, stitched=False),
    ]


#: The toy's name in :data:`toy_looks.TOYS` -> its drawing.
TOYS: dict[str, Callable[[_Cloth], list[str]]] = {
    "cat": cat, "ghost cat": ghost_cat, "lion": lion, "beast": beast,
    "owl": owl, "sleep owl": sleep_owl, "small bird": small_bird, "duckling": duckling, "seagull": seagull,
    "whale": whale, "big-foot dinosaur": big_foot, "nervous dinosaur": nervous,
    "long-neck dinosaur": long_neck, "star": star,
}  # fmt: skip


#: A toy that reaches past the area its picture may turn in is drawn smaller, about its foot.
SCALES = {"lion": 0.93, "beast": 0.94, "big-foot dinosaur": 0.93, "nervous dinosaur": 0.93}


def soft(paint: str, fill: Fill, label: str | None, toy: str, cloth: str) -> list[str]:
    """The soft toy ``toy``, sewn in ``cloth`` of the record's fill."""
    drawn, scale = TOYS[toy](_Cloth(paint, fill.base, cloth)), SCALES.get(toy, 1)
    if scale < 1:
        drawn = [f'<g transform="translate({200 * (1 - scale):g} {354 * (1 - scale):g}) scale({scale:g})">{"".join(drawn)}</g>']
    return [LIGHTS, _shadow(200, 354, 130), *drawn]


DRAWINGS = {"soft toy": soft}
