"""Toy animal figures as they are sold: hard, molded or carved, and painted by hand (#1197).

:mod:`light_figure_looks` says which product is drawn with which of these. Each is in the material
its record names: glossy plastic, felt sewn over a flat base, painted resin, wood with its grain,
or soft rubber. None is lit from inside, as a night light of the same animal is.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_play_parts as p
from synthetic_ecommerce_data.domains.retail.kit import INK, Fill, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow

WOOD, GRAIN, CREAM, CLAW = "#dcb07a", "#7a4d22", "#f3e6c8", "#f4eedd"


def _marks(cid: str, color: str, *outlines: str) -> list[str]:
    """Markings painted on the body of clip ``cid``."""
    return [p.within(cid, p.flat(d, color)) for d in outlines]


# --------------------------------------------------------------------------
# Dinosaurs
# --------------------------------------------------------------------------

_REX = p.blob(
    (118, 40), (166, 30), (206, 48), (224, 92), (246, 134), (294, 164), (338, 194), (374, 244),
    (372, 262), (334, 268), (294, 264), (268, 284), (196, 292), (146, 262), (128, 214), (134, 172),
    (112, 150), (78, 142), (44, 130), (32, 104), (44, 78), (80, 62),
)  # fmt: skip
_JAW = p.blob((56, 196), (88, 184), (128, 168), (158, 170), (160, 200), (116, 220), (72, 216))


def rex(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A T. rex of hard plastic, painted by hand, its hinged jaw open on its teeth."""
    dark, belly = _shade(fill.base, 0.32), _tint(fill.base, 0.62)
    leg = p.blob((196, 214), (242, 202), (284, 230), (286, 274), (262, 304), (264, 334), (232, 354), (178, 354), (170, 342), (206, 326), (208, 300), (188, 262))
    far = p.blob((148, 232), (190, 232), (204, 280), (184, 308), (184, 336), (156, 352), (104, 352), (98, 340), (134, 324), (144, 296))
    teeth = " ".join(f"M{x},{y} L{x + 9},{y + 2} L{x + 4},{y + 15} Z" for x, y in ((48, 131), (62, 137), (78, 141), (95, 145)))
    low = " ".join(f"M{x},{y} L{x + 9},{y} L{x + 5},{y - 11} Z" for x, y in ((64, 195), (79, 190), (95, 184), (111, 177)))
    stripes = [
        p.blob((204, 40), (232, 92), (216, 106), (196, 72)),
        p.blob((234, 112), (276, 156), (252, 176), (226, 142)),
        p.blob((284, 150), (318, 190), (300, 214), (276, 184)),
        p.blob((332, 186), (356, 226), (340, 242), (322, 214)),
    ]
    return [
        p.LIGHT,
        p.clip("rex", _REX),
        _shadow(196, 354, 130),
        *p.solid(far, _shade(fill.base, 0.24), "round"),
        *(p.flat(p.oval(x, 347, 8, 6), CLAW) for x in (108, 124, 140)),
        # inside the mouth, then the jaw on its hinge
        _path(p.blob((60, 132), (130, 140), (156, 172), (112, 192), (66, 200)), "#8d2f35", 2),
        p.flat(p.blob((78, 186), (104, 166), (140, 160), (128, 182)), "#e07a80"),
        *p.solid(_JAW, paint, "round"),
        p.flat(p.blob((64, 210), (108, 208), (152, 194), (150, 206), (112, 218), (76, 217)), belly),
        _path(_REX, paint),
        *_marks("rex", belly, p.blob((100, 160), (138, 166), (156, 214), (190, 262), (214, 296), (140, 296), (112, 220))),
        *_marks("rex", dark, *stripes),
        p.wash(_REX, "round"),
        p.ink(_REX, p.EDGE, 1),
        p.ink("M126,206 Q144,212 158,206 M136,232 Q154,238 170,230 M154,256 Q172,260 188,250", 1.8, 0.4, dark),
        p.flat(teeth, "#fffdf4"), p.ink(teeth, 1.2, 0.8),
        p.flat(low, "#fffdf4"), p.ink(low, 1.2, 0.8),
        *p.solid(p.oval(148, 168, 8, 8), "#c9ced4", "ball", 1.6),
        p.ink("M144,171 L152,165", 1.6, 0.8),
        # the arms
        *p.solid(p.blob((150, 190), (176, 190), (178, 214), (150, 226), (120, 236), (112, 226), (136, 214)), paint, "round", 2.2),
        p.flat("M113,226 L98,226 L112,233 Z M116,233 L104,242 L122,237 Z", CLAW), p.ink("M113,226 L98,226 L112,233 Z M116,233 L104,242 L122,237 Z", 1.1, 0.8),
        *p.solid(leg, paint, "round"),
        p.flat(p.blob((258, 218), (282, 238), (280, 262), (262, 246)), dark),
        *(p.flat(p.oval(x, 348, 9, 7), CLAW) for x in (184, 202, 220)),
        p.ink("M176,345 Q184,340 193,346 M194,345 Q202,340 211,346 M212,345 Q220,340 229,346", 1.4, 0.7),
        # the painted eye under its brow, the nostril and the scales
        p.flat(p.oval(124, 78, 13, 12), "#f6c945"),
        p.flat(p.oval(121, 79, 4.4, 9), "#20242b"),
        p.flat(p.oval(119, 74, 2.6, 2.6), "#ffffff"),
        p.ink("M104,68 Q124,56 142,68", 4.4, 0.9, dark),
        p.flat(p.oval(50, 94, 4.6, 3.4), INK, 0.7),
        p.ink("M170,110 q8,7 16,0 M186,128 q8,7 16,0 M170,142 q8,7 16,0 M190,160 q8,7 16,0 M208,180 q8,7 16,0 M182,184 q8,7 16,0", 1.8, 0.35, dark),
        p.gloss(p.curve((92, 66), (126, 48), (164, 42)), 6, 0.7),
        p.gloss(p.curve((214, 232), (236, 220), (256, 228)), 6, 0.6),
    ]  # fmt: skip


_STEGO = p.blob(
    (32, 236), (44, 204), (82, 192), (116, 182), (156, 136), (214, 116), (272, 138), (308, 188),
    (340, 210), (374, 206), (370, 226), (330, 258), (294, 274), (200, 284), (124, 272), (92, 254),
    (54, 258),
)  # fmt: skip


def stegosaurus(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A stegosaurus on a flat base. A felt one is stuffed pieces sewn with a running stitch."""
    plate, thread = _shade(fill.base, 0.34), _tint(fill.base, 0.62)
    leaf = p.blob((-24, 14), (-22, -20), (0, -52), (0, -52), (22, -20), (24, 14), (0, 22))
    plates = ((104, 172, -44, 0.72), (138, 134, -32, 0.95), (182, 104, -12, 1.12), (232, 98, 10, 1.15), (280, 126, 34, 1), (316, 170, 48, 0.74))
    sewn = material == "Felt"
    legs = [p.box(x, 238, 46, 86, 14) for x in (118, 238)]
    far = [p.box(x, 238, 42, 78, 14) for x in (164, 284)]
    spikes = "M352,212 L366,170 L366,208 Z M334,214 L342,176 L350,212 Z"
    seam = ' stroke-dasharray="7 5"'
    return [
        p.LIGHT,
        p.clip("stego", _STEGO),
        _shadow(200, 358, 168),
        # the flat base: two layers of felt over card
        *p.solid(p.drum(200, 322, 166, 13, 24), _shade(plate, 0.2), "drum"),
        *p.solid(p.oval(200, 322, 166, 24), _tint(fill.base, 0.4), "matte"),
        *([_line(p.oval(200, 322, 157, 19), 1.8, seam, _shade(fill.base, 0.4))] if sewn else []),
        *(part for d in far for part in p.solid(d, _shade(fill.base, 0.24), "matte", 2)),
        *(
            f'<g transform="translate({x} {y}) rotate({a}) scale({s})">{"".join(p.solid(leaf, plate, "matte", 2.2))}'
            f'{_line("M0,-40 L0,10", 1.8, seam if sewn else "", thread if sewn else _shade(plate, 0.3))}</g>'
            for x, y, a, s in plates
        ),
        *p.solid(spikes, CREAM, "matte", 1.8),
        *p.solid(_STEGO, paint, "matte"),
        *p.skin("stego", material, fill.base),
        *(part for d in legs for part in p.solid(d, paint, "matte", 2.2)),
        *([
            _line(p.curve((56, 244), (96, 244), (126, 260), (200, 272), (292, 262), (330, 246), (362, 222)), 2, seam, thread),
            _line(p.curve((52, 212), (86, 202), (122, 190), (160, 148), (214, 128), (266, 148), (302, 196), (338, 218)), 2, seam, thread),
        ] if sewn else []),
        *([_line(f"M{x},314 L{x + 34},314", 2, seam, thread) for x in (124, 244)] if sewn else [p.ink(f"M{x + 9},323 L{x + 9},313 M{x + 21},323 L{x + 21},313", 2) for x in (126, 246)]),
        # sewn spots and a bead eye
        *(part for x, y, r in ((186, 176, 17), (234, 168, 13), (222, 212, 15), (278, 202, 11), (150, 208, 11)) for part in (_path(p.oval(x, y, r, r * 0.9), plate, 1.2), *([_line(p.oval(x, y, r - 4, (r - 4) * 0.9), 1.4, ' stroke-dasharray="4 4"', thread)] if sewn else []))),
        *([] if sewn else [p.gloss(p.curve((158, 154), (186, 134), (218, 128)), 7, 0.55)]),
        *p.solid(p.oval(72, 216, 6.4, 6.4), "#20242b", "ball", 1),
        p.ink("M36,240 Q50,248 66,240", 2.4, 0.8),
    ]  # fmt: skip


_CHUNKY = p.blob(
    (56, 106), (66, 58), (110, 34), (158, 46), (178, 92), (190, 144), (238, 138), (298, 162),
    (330, 214), (346, 262), (370, 292), (368, 306), (326, 306), (284, 296), (200, 302), (122, 296),
    (92, 254), (98, 206), (100, 168), (72, 150),
)  # fmt: skip


def chunky(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A chunky long-necked dinosaur of thick, glossy plastic with painted spots and toes."""
    dark, belly = _shade(fill.base, 0.3), _tint(fill.base, 0.6)
    far = [p.box(150, 262, 52, 88, 18), p.box(274, 262, 50, 88, 18)]
    near = [p.box(96, 258, 60, 100, 20), p.box(222, 258, 60, 100, 20)]
    return [
        p.LIGHT,
        p.clip("chunky", _CHUNKY),
        _shadow(200, 356, 130),
        *(part for d in far for part in p.solid(d, _shade(fill.base, 0.26), "round")),
        _path(_CHUNKY, paint),
        *_marks("chunky", belly, p.blob((92, 170), (126, 172), (136, 224), (170, 276), (290, 290), (290, 316), (100, 316), (80, 250))),
        *_marks("chunky", dark, p.oval(214, 164, 24, 19), p.oval(266, 176, 17, 14), p.oval(240, 212, 14, 12), p.oval(300, 222, 16, 14), p.oval(168, 200, 12, 11), p.oval(160, 92, 13, 15), p.oval(336, 276, 12, 9)),
        *p.skin("chunky", material, fill.base),
        p.wash(_CHUNKY, "round"),
        p.ink(_CHUNKY, p.EDGE, 1),
        *(part for d in near for part in p.solid(d, paint, "round")),
        *(p.flat(p.box(x, 340, 15, 16, 6), CREAM) for x in (102, 119, 136, 228, 245, 262)),
        *p.eye(104, 88, 11),
        p.ink("M62,124 Q82,142 108,126", 3, 0.85),
        p.flat(p.oval(68, 96, 3.6, 3), INK, 0.7),
        p.gloss(p.curve((84, 60), (108, 46), (138, 50)), 8, 0.75),
        p.gloss(p.curve((206, 148), (240, 146), (276, 158)), 7, 0.65),
        p.gloss("M108,280 L108,318", 6, 0.5),
        p.gloss("M234,280 L234,318", 6, 0.5),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Cats
# --------------------------------------------------------------------------

_CAT = p.blob(
    (124, 168), (102, 214), (84, 280), (84, 330), (112, 352), (200, 354), (286, 352), (314, 330),
    (314, 280), (296, 214), (276, 168),
)  # fmt: skip
_FACE = p.blob(
    (92, 112), (96, 60), (100, 32), (112, 32), (152, 62), (200, 54), (248, 62), (288, 32), (300, 32),
    (304, 60), (308, 112), (286, 170), (242, 194), (200, 198), (158, 194), (114, 170),
)  # fmt: skip


def sitting_cat(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A sitting cat, painted: tabby bars, a pale bib and green eyes."""
    dark, pale = _shade(fill.base, 0.42), _tint(fill.base, 0.72)
    tail = p.blob((300, 268), (346, 250), (366, 282), (358, 330), (314, 356), (222, 358), (206, 342), (222, 326), (300, 322), (326, 300))
    paws = [p.blob((132, 330), (150, 314), (178, 316), (192, 334), (190, 356), (132, 356)), p.blob((208, 334), (222, 316), (250, 314), (268, 330), (268, 356), (210, 356))]
    return [
        p.LIGHT,
        p.clip("cat", _CAT),
        p.clip("face", _FACE),
        p.clip("tail", tail),
        _shadow(212, 356, 140),
        _path(tail, paint),
        *_marks("tail", dark, "M330,244 L352,240 L340,300 L318,296 Z", "M330,310 L372,318 L356,344 L322,326 Z", "M276,318 L296,318 L300,362 L278,362 Z"),
        p.wash(tail, "round"),
        p.ink(tail, p.EDGE, 1),
        _path(_CAT, paint),
        *_marks("cat", dark, "M82,228 Q116,232 132,250 Q108,250 80,246 Z", "M76,264 Q112,266 128,284 Q104,286 76,282 Z", "M72,302 Q106,302 120,318 Q100,322 72,320 Z", "M318,228 Q284,232 268,250 Q292,250 320,246 Z", "M324,264 Q288,266 272,284 Q296,286 324,282 Z", "M328,302 Q294,302 280,318 Q300,322 328,320 Z"),
        p.flat(p.blob((158, 184), (200, 190), (242, 184), (240, 246), (200, 296), (160, 246)), pale),
        *p.skin("cat", material, fill.base),
        p.wash(_CAT, "round"),
        p.ink(_CAT, p.EDGE, 1),
        *(part for d in paws for part in p.solid(d, pale, "round", 2)),
        p.ink("M150,356 L150,342 M168,356 L168,342 M230,356 L230,342 M248,356 L248,342", 2, 0.6),
        _path(_FACE, paint),
        *_marks("face", dark, "M184,50 L194,50 L196,92 L190,92 Z", "M206,50 L216,50 L210,92 L204,92 Z", "M164,56 L174,52 L180,82 L174,84 Z", "M226,52 L236,56 L226,84 L220,82 Z", "M86,116 Q112,118 124,130 Q104,132 88,128 Z", "M94,142 Q118,142 130,150 Q112,156 98,152 Z", "M314,116 Q288,118 276,130 Q296,132 312,128 Z", "M306,142 Q282,142 270,150 Q288,156 302,152 Z"),
        p.flat("M106,50 L108,90 L136,70 Z M294,50 L292,90 L264,70 Z", "#e9a3a3"),
        p.flat(p.blob((150, 158), (174, 140), (200, 148), (226, 140), (250, 158), (232, 186), (200, 190), (168, 186)), pale),
        *p.skin("face", material, fill.base),
        p.wash(_FACE, "round"),
        p.ink(_FACE, p.EDGE, 1),
        *(p.flat(p.oval(x, 118, 15, 16), "#a9c65a") for x in (156, 244)),
        *(p.ink(p.oval(x, 118, 15, 16), 1.8, 0.9) for x in (156, 244)),
        *(p.flat(p.oval(x, 119, 6, 13), "#20242b") for x in (156, 244)),
        *(p.flat(p.oval(x - 4, 111, 3.6, 3.8), "#ffffff") for x in (156, 244)),
        p.flat(p.blob((189, 146), (200, 143), (211, 146), (200, 158)), "#d9727f"),
        p.ink("M200,158 L200,166 Q190,176 180,168 M200,166 Q210,176 220,168", 2.2, 0.85),
        p.ink("M146,162 L104,156 M146,170 L106,176 M254,162 L296,156 M254,170 L294,176", 1.5, 0.6),
        p.gloss(p.curve((122, 98), (126, 80), (146, 72)), 7, 0.75),
        p.gloss(p.curve((110, 296), (114, 258), (126, 224)), 8, 0.6),
    ]  # fmt: skip


_BLOCK = p.blob(
    (142, 150), (200, 152), (262, 150), (318, 160), (342, 206), (342, 290), (342, 352), (342, 352),
    (280, 352), (280, 352), (276, 312), (244, 288), (206, 288), (172, 312), (168, 352), (168, 352),
    (104, 352), (104, 352), (104, 290), (106, 200),
)  # fmt: skip


def wooden_cat(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A standing cat sawn from a block of wood, sanded round, with the grain showing, painted
    patches and a face drawn with a brush."""
    patch, line = _shade(fill.base, 0.38), _shade(fill.base, 0.55)
    head = p.blob((34, 116), (36, 62), (40, 34), (52, 34), (84, 58), (124, 56), (158, 34), (170, 34), (174, 62), (178, 116), (164, 172), (124, 192), (84, 192), (46, 172))
    tail = p.blob((308, 196), (322, 130), (318, 84), (328, 50), (352, 44), (368, 66), (364, 128), (350, 210), (326, 222))
    return [
        p.LIGHT,
        p.clip("block", _BLOCK),
        p.clip("head", head),
        p.clip("tail", tail),
        _shadow(212, 354, 140),
        _path(tail, paint),
        *_marks("tail", patch, p.box(300, 30, 80, 44)),
        p.within("tail", p.ink("M330,210 Q344,130 336,40", 1.6, 0.4, line)),
        p.within("tail", p.ink("M342,214 Q358,130 350,36", 1.4, 0.35, line)),
        p.wash(tail, "round"),
        p.ink(tail, p.EDGE, 1),
        _path(_BLOCK, paint),
        *_marks("block", patch, p.blob((236, 140), (300, 140), (320, 190), (288, 226), (240, 206)), p.box(96, 330, 260, 30)),
        *_marks("block", CREAM, p.blob((140, 212), (196, 200), (222, 236), (196, 272), (146, 262))),
        *p.grain("block", 100, 160, 346, 350, line, 13),
        p.within("block", p.ink(p.oval(300, 262, 14, 7), 1.6, 0.5, line)),
        p.within("block", p.ink(p.oval(300, 262, 6, 3), 1.6, 0.5, line)),
        p.wash(_BLOCK, "matte"),
        p.ink(_BLOCK, p.EDGE, 1),
        _path(head, paint),
        *_marks("head", patch, p.blob((108, 40), (180, 28), (190, 104), (150, 122), (116, 96))),
        *p.grain("head", 28, 48, 182, 190, line, 14),
        p.wash(head, "matte"),
        p.ink(head, p.EDGE, 1),
        p.ink("M62,112 Q74,126 88,112 M122,112 Q134,126 148,112", 4, 0.95, "#2c2622"),
        p.flat(p.blob((95, 134), (105, 131), (115, 134), (105, 145)), "#c65f62"),
        p.ink("M105,145 L105,152 Q96,162 86,154 M105,152 Q114,162 124,154", 2.4, 0.9, "#2c2622"),
        p.ink("M60,142 L40,138 M60,150 L42,154 M150,142 L170,138 M150,150 L168,154", 1.8, 0.7, "#2c2622"),
        p.gloss(p.curve((48, 92), (52, 76), (66, 68)), 5, 0.4),
        p.gloss(p.curve((150, 164), (200, 162), (232, 162)), 5, 0.35),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Whales
# --------------------------------------------------------------------------

_LOG = p.blob(
    (30, 226), (38, 150), (92, 98), (172, 86), (244, 104), (290, 150), (312, 160), (330, 110),
    (318, 66), (330, 46), (352, 60), (372, 104), (368, 176), (346, 250), (300, 306), (222, 328),
    (120, 326), (52, 296),
)  # fmt: skip


def wooden_whale(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A whale carved from one piece of wood and sanded smooth: painted above, bare below."""
    line = _tint(fill.base, 0.35)
    below = "M10,232 C90,266 160,262 240,240 C300,222 340,230 392,190 L392,360 L10,360 Z"
    return [
        p.LIGHT,
        p.clip("log", _LOG),
        _shadow(190, 330, 130),
        _path(_LOG, paint),
        *_marks("log", WOOD, below),
        *p.grain("log", 20, 110, 380, 226, line, 14),
        *p.grain("log", 20, 262, 380, 326, GRAIN, 11),
        p.within("log", p.ink(p.oval(132, 288, 17, 7), 1.7, 0.6, GRAIN)),
        p.within("log", p.ink(p.oval(132, 288, 8, 3), 1.7, 0.6, GRAIN)),
        p.within("log", p.ink("M10,232 C90,266 160,262 240,240 C300,222 340,230 392,190", 2.2, 0.7)),
        p.wash(_LOG, "round"),
        p.ink(_LOG, p.EDGE, 1),
        # a fin let into the side, a pegged eye and a carved mouth
        *p.solid(p.blob((186, 232), (226, 222), (262, 250), (270, 292), (240, 300), (204, 272)), paint, "round", 2.2),
        p.ink(p.curve((204, 244), (228, 262), (246, 286)), 1.5, 0.5, line),
        *p.solid(p.oval(92, 196, 11, 11), WOOD, "ball", 2),
        p.flat(p.oval(92, 196, 5, 5), "#20242b"),
        p.ink(p.curve((36, 244), (62, 264), (96, 262)), 3, 0.7, GRAIN),
        p.gloss(p.curve((72, 136), (106, 112), (160, 104)), 8, 0.45),
    ]  # fmt: skip


_BATH = p.blob(
    (30, 214), (44, 134), (104, 76), (190, 62), (266, 92), (308, 146), (322, 212), (306, 280),
    (250, 326), (160, 336), (76, 312), (38, 268),
)  # fmt: skip


def round_whale(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A round whale made in one piece, its seam and the grooves of its belly showing."""
    dark, pale = _shade(fill.base, 0.3), _tint(fill.base, 0.66)
    fluke = p.blob((288, 182), (300, 142), (280, 112), (286, 88), (316, 92), (334, 118), (346, 84), (368, 72), (376, 94), (366, 138), (344, 176), (322, 232))
    return [
        p.LIGHT,
        p.clip("bath", _BATH),
        _shadow(180, 336, 120),
        *p.solid(fluke, paint, "round"),
        p.ink(p.curve((330, 126), (328, 152), (314, 180)), 2.4, 0.5, dark),
        _path(_BATH, paint),
        *_marks("bath", pale, "M10,238 C80,280 190,284 330,226 L330,350 L10,350 Z"),
        *(p.within("bath", p.ink(f"M{x},352 Q{x + 6},300 {x + 14},272", 2.4, 0.45, dark)) for x in range(64, 270, 26)),
        p.within("bath", p.ink("M10,238 C80,280 190,284 330,226", 2.6, 0.7)),
        p.within("bath", p.ink(p.curve((176, 58), (232, 120), (262, 196)), 1.6, 0.28, dark)),
        *p.skin("bath", material, fill.base),
        p.wash(_BATH, "round"),
        p.ink(_BATH, p.EDGE, 1),
        *p.solid(p.blob((214, 226), (258, 224), (296, 262), (292, 298), (254, 290), (222, 262)), paint, "round", 2.2),
        *p.solid(p.oval(182, 64, 24, 9), dark, "slab", 2),
        p.flat(p.oval(182, 62, 12, 4), "#20242b", 0.7),
        *p.eye(96, 192, 14),
        p.ink("M78,170 Q92,160 108,166", 3, 0.6, dark),
        p.flat(p.oval(124, 218, 16, 10), "#ef8f9c", 0.6),
        p.gloss(p.curve((74, 134), (102, 104), (146, 88)), 12, 0.7),
        p.gloss("M64,156 L62,164", 11, 0.7),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Bird
# --------------------------------------------------------------------------

_ROBIN = p.blob(
    (72, 130), (92, 72), (148, 40), (212, 50), (254, 96), (286, 160), (328, 196), (372, 206),
    (372, 224), (322, 246), (272, 292), (206, 322), (140, 312), (86, 262), (70, 192),
)  # fmt: skip


def robin(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A robin: its breast in the record's color, a brown back and a flat
    base to stand on."""
    back = fill.accent
    wing = p.blob((176, 172), (222, 152), (270, 176), (326, 216), (282, 258), (228, 262), (188, 228))
    return [
        p.LIGHT,
        p.clip("robin", _ROBIN),
        _shadow(190, 358, 130),
        *p.solid(p.drum(188, 324, 128, 15, 19), _shade(back, 0.12), "drum"),
        *p.solid(p.oval(188, 324, 128, 19), _tint(back, 0.24), "slab", p.PART),
        _line("M160,300 L156,326 M212,304 L214,326", 9),
        _line("M160,300 L156,326 M212,304 L214,326", 5.4, "", "#c98a3c"),
        *p.solid(p.blob((128, 326), (156, 318), (186, 326), (156, 332)), "#c98a3c", "round", 1.6),
        *p.solid(p.blob((188, 328), (214, 319), (244, 328), (214, 334)), "#c98a3c", "round", 1.6),
        _path(_ROBIN, back),
        *_marks("robin", "#efe3cf", p.blob((96, 220), (170, 226), (222, 262), (260, 290), (200, 340), (120, 330), (70, 260))),
        *_marks("robin", paint, p.blob((52, 128), (84, 78), (128, 66), (158, 96), (178, 156), (178, 216), (150, 252), (106, 252), (60, 214))),
        *p.skin("robin", material, back),
        p.wash(_ROBIN, "round"),
        p.ink(_ROBIN, p.EDGE, 1),
        *p.solid(wing, _shade(back, 0.1), "round", 2.2),
        p.ink(p.curve((208, 228), (250, 234), (292, 220)) + " " + p.curve((200, 206), (248, 212), (304, 206)) + " " + p.curve((216, 184), (250, 188), (280, 188)), 2.2, 0.5),
        p.ink("M332,214 L364,214 M326,226 L356,220", 2, 0.5),
        *p.solid(p.blob((78, 116), (50, 126), (28, 140), (52, 148), (80, 150), (88, 134)), "#e0a03a", "round", p.PART),
        p.ink("M32,140 Q58,136 82,134", 1.6, 0.7),
        *p.eye(128, 106, 11),
        p.gloss(p.curve((114, 72), (146, 56), (184, 62)), 8, 0.55),
        p.gloss(p.curve((86, 180), (88, 206), (100, 226)), 7, 0.5),
    ]  # fmt: skip


#: look -> its drawing.
DRAWINGS = {
    "chunky dinosaur": chunky,
    "stegosaurus": stegosaurus,
    "painted T. rex": rex,
    "sitting cat": sitting_cat,
    "robin figure": robin,
    "round whale": round_whale,
    "wooden cat": wooden_cat,
    "wooden whale": wooden_whale,
}
