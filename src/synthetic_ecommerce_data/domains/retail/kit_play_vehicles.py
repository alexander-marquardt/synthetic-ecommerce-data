"""Toy vehicles as they are sold: a small, stubby car with wheels, glass and paint (#1197).

:mod:`light_figure_looks` says which product is drawn with which of these. Each is in the material
its record names: glossy die-cast metal, painted wood with rubber tires, bamboo, or recycled
plastic with its colored flecks. A toy is shorter and taller than the car it copies, so each fills
its picture. A pack is several copies of one of them (:mod:`pack_copies`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_play_parts as p
from synthetic_ecommerce_data.domains.retail.kit import Fill, _line, _path, _shade, _tint, _word
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow

RUBBER, CHROME, WOOD, GRAIN = "#33363c", "#cfd5da", "#dcb07a", "#7a4d22"
GLASS, LAMP, STOP = "#bcdcec", "#ffe08a", "#d5382f"


def _wheel(cx: float, cy: float, r: float, hub: str, kind: str = "alloy") -> list[str]:
    """A rubber tire on its hub: a spoked ``alloy`` one, a turned ``wood`` disk on a peg or a
    plain ``disk`` cap."""
    inner = r * (0.62 if kind == "alloy" else 0.66)
    out = [
        *p.solid(p.oval(cx, cy, r, r), RUBBER, "ball"),
        p.ink(p.oval(cx, cy, r * 0.83, r * 0.83), 1.6, 0.35, "#ffffff"),
        *p.solid(p.oval(cx, cy, inner, inner), hub, "ball", p.PART),
    ]
    if kind == "alloy":
        for k in range(5):
            a = 2 * math.pi * k / 5 - math.pi / 2
            x, y = cx + inner * 0.6 * math.cos(a), cy + inner * 0.6 * math.sin(a)
            out.append(p.flat(p.oval(x, y, inner * 0.2, inner * 0.2), "#4a4f57"))
    elif kind == "wood":
        out.append(p.ink(p.oval(cx, cy, inner * 0.72, inner * 0.72), 1.4, 0.4, GRAIN))
    return [*out, *p.solid(p.oval(cx, cy, r * 0.17, r * 0.17), _shade(hub, 0.14), "ball", 1.4)]


def _raw(material: str, base: str) -> str:
    """The color of a part left bare in a toy of ``material``: a ladder, a boom, a wheel's disk."""
    bare = {"Bamboo": "#e3c07c", "Die-Cast": CHROME, "Recycled Plastic": _tint(base, 0.6)}
    return bare.get(material, WOOD)


def _hub(material: str) -> str:
    """The kind of wheel (:func:`_wheel`) a toy of ``material`` runs on."""
    if material == "Die-Cast":
        return "alloy"
    return "disk" if material == "Recycled Plastic" else "wood"


def _arch(cid: str, cx: float, cy: float, r: float) -> str:
    """The dark well a wheel turns in, cut out of the body of clip ``cid``."""
    return p.within(cid, p.flat(p.oval(cx, cy, r, r), "#1d2025", 0.82))


def _glass(d: str, *shines: str) -> list[str]:
    """A window with the sky across it."""
    return [*p.solid(d, GLASS, "slab", 2), *(p.flat(s, "#ffffff", 0.5) for s in shines)]


def _body(cid: str, d: str, paint: str, material: str, *marks: str) -> list[str]:
    """A car's body: its paint, what is painted on it, the light over both and its edge."""
    return [
        p.clip(cid, d),
        _path(d, paint),
        *p.skin(cid, material, paint),
        *(p.within(cid, m) for m in marks),
        p.wash(d, "slab"),
        p.wash(d, "round"),
        p.ink(d, p.EDGE, 1),
    ]


def _lamps(front: tuple[float, float], rear: tuple[float, float]) -> list[str]:
    return [
        *p.solid(p.oval(*front, 9, 13), LAMP, "ball", p.PART),
        *p.solid(p.box(rear[0] - 6, rear[1] - 13, 12, 26, 4), STOP, "slab", 1.6),
    ]


def _bumpers(y: float) -> list[str]:
    return [
        *p.solid(p.box(24, y, 44, 14, 7), CHROME, "slab", p.PART),
        *p.solid(p.box(332, y, 44, 14, 7), CHROME, "slab", p.PART),
    ]


# --------------------------------------------------------------------------
# Die-cast metal
# --------------------------------------------------------------------------

_SEDAN = p.blob(
    (32, 300), (28, 246), (40, 204), (84, 190), (112, 136), (150, 106), (204, 100), (254, 110),
    (290, 146), (316, 192), (354, 206), (372, 244), (368, 300), (368, 300), (32, 300),
    (32, 300),
)  # fmt: skip


def police_car(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A police car: its stripe and checks in the record's second color, a light bar on
    its roof and doors that open."""
    navy = fill.accent
    checks = " ".join(f"M{28 + 24 * k},{226 + 11 * (k % 2)} h24 v11 h-24 Z" for k in range(15))
    return [
        p.LIGHT,
        _shadow(200, 350, 160),
        *p.solid(p.box(148, 80, 104, 22, 9), "#3d434c", "slab"),
        *p.solid(p.box(144, 62, 50, 30, 11), "#2f66c8", "drum", 2.2),
        *p.solid(p.box(206, 62, 50, 30, 11), "#2f66c8", "drum", 2.2),
        p.gloss("M154,70 L180,70 M216,70 L242,70", 4, 0.75),
        *_body("police", _SEDAN, paint, material, p.flat(p.box(20, 226, 360, 34), navy), p.flat(checks, "#ffffff", 0.9)),
        _arch("police", 110, 300, 54), _arch("police", 296, 300, 54),
        *_glass("M104,188 L126,146 Q138,122 164,118 L192,116 L192,188 Z", "M124,184 L154,124 L168,121 L140,184 Z"),
        *_glass("M206,188 L206,116 L240,121 Q264,126 278,152 L298,188 Z", "M226,184 L240,126 L252,130 L242,184 Z"),
        p.ink("M199,112 L199,284 M160,284 L238,284 M104,192 L98,226 M304,192 L306,246", 2, 0.55),
        *p.solid(p.box(166, 204, 24, 8, 4), CHROME, "slab", 1.3),
        *p.solid(p.box(272, 204, 24, 8, 4), CHROME, "slab", 1.3),
        # the shield on the door
        *p.solid(p.blob((150, 240), (150, 240), (166, 234), (182, 240), (182, 240), (180, 262), (166, 276), (166, 276), (152, 262)), "#f2c94c", "round", 1.6),
        *_lamps((358, 238), (34, 240)),
        *_bumpers(282),
        *_wheel(110, 304, 45, CHROME), *_wheel(296, 304, 45, CHROME),
        p.gloss(p.curve((164, 110), (200, 107), (236, 110)), 4, 0.8),
        p.gloss(p.curve((50, 212), (70, 204), (92, 200)), 5, 0.8),
    ]  # fmt: skip


_COUPE = p.blob(
    (32, 290), (28, 232), (44, 176), (92, 128), (156, 102), (216, 106), (262, 138), (296, 180),
    (348, 198), (372, 236), (370, 290), (370, 290), (32, 290), (32, 290),
)  # fmt: skip


def die_cast_car(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A pocket-size die-cast car in gloss enamel, with a stripe in its color's own trim."""
    trim = fill.accent
    return [
        p.LIGHT,
        _shadow(200, 344, 160),
        *_body("coupe", _COUPE, paint, material, p.flat("M20,232 C120,222 280,226 384,244 L384,258 C280,240 120,236 20,248 Z", trim)),
        _arch("coupe", 108, 292, 56), _arch("coupe", 298, 292, 56),
        *_glass("M74,186 Q104,136 158,122 L184,120 L184,186 Z", "M102,182 L142,128 L160,122 L124,182 Z"),
        *_glass("M198,186 L198,120 Q236,122 254,146 L280,186 Z", "M218,182 L228,125 L242,132 L238,182 Z"),
        p.ink("M191,114 L191,276 M154,276 L236,276 M284,190 L290,236", 2, 0.55),
        *p.solid(p.box(202, 202, 24, 8, 4), CHROME, "slab", 1.3),
        *_lamps((358, 226), (35, 226)),
        *_bumpers(272),
        *_wheel(108, 294, 47, CHROME), *_wheel(298, 294, 47, CHROME),
        p.gloss(p.curve((92, 142), (136, 116), (190, 108)), 5, 0.8),
        p.gloss(p.curve((300, 192), (326, 200), (346, 210)), 5, 0.8),
    ]  # fmt: skip


_CAB = p.blob(
    (30, 300), (28, 230), (36, 172), (58, 114), (98, 90), (178, 84), (238, 92), (266, 126),
    (282, 178), (336, 186), (368, 208), (372, 250), (370, 300), (370, 300), (30, 300), (30, 300),
)  # fmt: skip


def taxi(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A London taxi: its tall cab, the lit sign on its roof and a chrome grille."""
    return [
        p.LIGHT,
        _shadow(200, 350, 160),
        *p.solid(p.box(108, 76, 104, 14, 5), "#4b515a", "slab", 2),
        *p.solid(p.box(114, 42, 92, 38, 10), "#f7b733", "slab", 2.2),
        *([_word(label, 160, 61, 86, 27)] if label else []),
        *_body("cab", _CAB, paint, material),
        _arch("cab", 104, 300, 54), _arch("cab", 294, 300, 54),
        *_glass("M56,178 L74,126 Q82,110 104,108 L152,106 L152,178 Z", "M82,174 L106,112 L122,110 L98,174 Z"),
        *_glass("M166,178 L166,106 L222,109 Q240,112 248,134 L260,178 Z", "M186,174 L200,111 L214,112 L204,174 Z"),
        p.gloss("M159,100 L159,286 M120,286 L236,286 M48,190 L262,190", 1.8, 0.5),
        *p.solid(p.box(126, 202, 24, 8, 4), CHROME, "slab", 1.3),
        *p.solid(p.box(174, 202, 24, 8, 4), CHROME, "slab", 1.3),
        # the grille and the round headlamp on the wing
        *p.solid(p.box(352, 204, 20, 66, 6), CHROME, "drum", p.PART),
        p.ink("M357,210 L357,264 M362,210 L362,264 M367,210 L367,264", 1.4, 0.7),
        *p.solid(p.oval(334, 210, 17, 17), CHROME, "ball", p.PART),
        *p.solid(p.oval(337, 210, 11, 12), LAMP, "ball", 1.3),
        *p.solid(p.box(28, 226, 12, 28, 4), STOP, "slab", 1.6),
        *_bumpers(280),
        *_wheel(104, 304, 45, CHROME, "disk"), *_wheel(294, 304, 45, CHROME, "disk"),
        p.gloss(p.curve((74, 104), (120, 94), (190, 92)), 5, 0.75),
        p.gloss(p.curve((284, 190), (306, 190), (318, 194)), 5, 0.7),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Wood and bamboo
# --------------------------------------------------------------------------

_RACER = p.blob(
    (32, 294), (26, 230), (36, 176), (84, 152), (138, 150), (224, 152), (290, 172), (346, 204),
    (374, 252), (362, 292), (300, 306), (120, 306),
)  # fmt: skip


def racing_car(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A chunky racing car with rubber tires, its peg driver sitting in the cockpit."""
    trim, raw = fill.accent, _raw(material, fill.base)
    return [
        p.LIGHT,
        _shadow(200, 352, 160),
        # the rear wing on its two posts
        *p.solid(p.box(50, 128, 14, 40, 2), raw, "drum", p.PART),
        *p.solid(p.box(82, 124, 14, 40, 2), raw, "drum", p.PART),
        *p.solid(p.box(28, 106, 90, 26, 8), paint, "slab", 2.2),
        # the driver: a turned peg in a helmet
        *p.solid(p.box(146, 108, 66, 72, 20), _tint(fill.base, 0.35), "drum", 2.2),
        *p.solid(p.oval(180, 86, 38, 39), WOOD, "ball", 2.2),
        *p.solid("M142,90 C138,34 222,34 218,82 L218,82 L186,82 L178,96 Z", trim, "round", 2.2),
        p.flat(p.oval(202, 92, 3.8, 5), "#20242b"),
        p.ink("M194,106 Q202,112 210,106", 2.2, 0.8),
        *_body("racer", _RACER, paint, material,
               p.flat("M10,196 C120,186 260,190 390,250 L390,270 C260,212 120,206 10,216 Z", trim)),
        # the cockpit's rim, the roundel and the nose
        p.flat(p.oval(180, 156, 52, 9), "#1d2025", 0.75),
        *p.solid("M226,152 L240,120 L252,124 L246,156 Z", GLASS, "slab", p.PART),
        *p.solid(p.oval(200, 232, 33, 33), "#fbf7ec", "round", p.PART),
        p.ink(p.oval(200, 232, 22, 22), 6, 0.95, fill.base if fill.base != "#f4f1ea" else trim),
        *p.solid(p.oval(362, 250, 11, 17), trim, "ball", p.PART),
        *_wheel(102, 296, 54, raw, _hub(material)), *_wheel(300, 296, 54, raw, _hub(material)),
        p.gloss(p.curve((48, 178), (84, 162), (128, 160)), 6, 0.55),
        p.gloss(p.curve((262, 172), (302, 186), (336, 208)), 6, 0.55),
    ]  # fmt: skip


def tow_truck(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A tow truck: its cab, and on its bed the boom, the winch and a cord to the hook."""
    raw, trim = _raw(material, fill.base), fill.accent
    cab = p.blob((178, 296), (178, 296), (178, 116), (178, 116), (190, 98), (214, 92), (276, 92), (300, 108), (318, 168), (330, 182), (358, 190), (372, 216), (372, 296), (372, 296))
    bed = p.box(28, 208, 170, 88, 12)
    return [
        p.LIGHT,
        _shadow(200, 352, 160),
        # the boom and its strut stand on the bed, behind the cab
        *p.solid("M128,216 L148,216 L112,120 L94,130 Z", raw, "slab", 2.2),
        *p.solid("M176,214 L176,176 L66,50 L42,52 L42,76 L148,214 Z", raw, "round"),
        p.ink("M156,200 L56,66 M166,190 L70,68", 1.5, 0.4, GRAIN),
        _line("M54,66 L54,140", 4.6), _line("M54,66 L54,140", 2.4, "", "#efe6d2"),
        _line("M54,62 L146,190", 4.6), _line("M54,62 L146,190", 2.4, "", "#efe6d2"),
        *p.solid(p.oval(54, 62, 14, 14), CHROME, "ball", p.PART),
        *p.solid(p.box(44, 136, 20, 18, 5), CHROME, "drum", p.PART),
        _line("M54,154 L54,166 C54,196 88,192 82,170", 11), _line("M54,154 L54,166 C54,196 88,192 82,170", 6.4, "", CHROME),
        *_body("bed", bed, paint, material, p.flat(p.box(20, 262, 190, 14), trim)),
        *p.solid(p.box(26, 200, 160, 16, 5), raw, "slab", 2.2),
        # the winch and its crank
        *p.solid(p.oval(142, 192, 25, 25), raw, "ball", 2.2),
        p.ink(p.oval(142, 192, 16, 16) + " " + p.oval(142, 192, 9, 9), 1.8, 0.55, GRAIN),
        *p.solid(p.oval(142, 192, 5, 5), CHROME, "ball", 1.3),
        *p.solid(p.box(220, 76, 42, 18, 8), "#ef9a2f", "drum", 2),
        *_body("truck", cab, paint, material, p.flat(p.box(170, 262, 210, 14), trim)),
        *_glass("M214,108 L268,108 Q284,110 290,126 L302,172 L214,172 Z", "M234,168 L250,112 L264,112 L250,168 Z"),
        p.ink("M206,104 L206,284 M308,180 L308,250", 2, 0.5),
        *p.solid(p.box(212, 190, 88, 48, 8), "#fbf7ec", "slab", 1.6),
        *([_word(label, 256, 214, 76, 38)] if label else []),
        *p.solid(p.oval(362, 224, 10, 14), LAMP, "ball", p.PART),
        *p.solid(p.box(340, 276, 36, 16, 6), raw, "slab", p.PART),
        *_wheel(92, 300, 50, raw, _hub(material)), *_wheel(300, 300, 50, raw, _hub(material)),
        p.gloss(p.curve((194, 116), (206, 102), (236, 100)), 5, 0.6),
        p.gloss("M42,222 L150,222", 5, 0.5),
    ]  # fmt: skip


def fire_engine(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A fire engine: a painted body, and on its turntable a bare ladder that slides out."""
    raw = _raw(material, fill.base)
    body = p.blob((28, 292), (28, 292), (28, 176), (28, 176), (44, 160), (44, 160), (228, 160), (228, 160), (234, 124), (252, 112), (318, 112), (344, 128), (366, 196), (372, 226), (372, 292), (372, 292))
    rungs = " ".join(f"M{x},{-15} L{x},{15}" for x in range(24, 262, 24))
    upper = " ".join(f"M{x},{-10} L{x},{10}" for x in range(150, 312, 24))
    return [
        p.LIGHT,
        _shadow(200, 352, 160),
        *p.solid(p.drum(112, 142, 46, 12, 7), CHROME, "drum", 2.2),
        *p.solid(p.oval(112, 142, 46, 8), _tint(CHROME, 0.4), "slab", p.PART),
        *p.solid(p.box(90, 112, 44, 32, 8), _shade(fill.base, 0.18), "slab", 2.2),
        # the ladder, its second length run out past the first
        '<g transform="translate(50 134) rotate(-17)">',
        _line(upper, 6.6), _line(upper, 3.6, "", raw),
        *p.solid(p.box(140, -16, 182, 9, 4), raw, "slab", 1.8),
        *p.solid(p.box(140, 7, 182, 9, 4), raw, "slab", 1.8),
        _line(rungs, 7.6), _line(rungs, 4.6, "", raw),
        *p.solid(p.box(0, -25, 266, 12, 5), raw, "slab", 2),
        *p.solid(p.box(0, 13, 266, 12, 5), raw, "slab", 2),
        p.ink("M58,-25 L58,-13 M130,-25 L130,-13 M204,-25 L204,-13 M58,13 L58,25 M130,13 L130,25 M204,13 L204,25", 2, 0.6, GRAIN),
        "</g>",
        *p.solid(p.box(276, 92, 40, 22, 9), "#2f66c8", "drum", 2.2),
        *_body("engine", body, paint, material, p.flat(p.box(20, 246, 360, 13), "#f4f1ea")),
        # two lockers with slatted raw shutters, and the reel
        *(part for x in (44, 108) for part in (*p.solid(p.box(x, 176, 54, 56, 5), raw, "slab", p.PART), p.ink(" ".join(f"M{x + 2},{y} h50" for y in range(185, 230, 9)), 1.6, 0.55, GRAIN))),
        *_glass("M250,130 L312,130 Q326,132 332,148 L348,190 L250,190 Z", "M272,186 L290,134 L304,134 L290,186 Z"),
        p.ink("M240,124 L240,284 M352,200 L352,250", 2, 0.55),
        *p.solid(p.box(170, 176, 62, 56, 6), "#fbf7ec", "slab", 1.6),
        *([_word(label, 201, 204, 56, 34)] if label else []),
        *p.solid(p.oval(362, 226, 9, 13), LAMP, "ball", p.PART),
        *p.solid(p.box(338, 274, 38, 16, 6), raw, "slab", p.PART),
        *_wheel(98, 298, 50, raw, _hub(material)), *_wheel(298, 298, 50, raw, _hub(material)),
        p.gloss(p.curve((246, 128), (262, 120), (302, 120)), 5, 0.6),
        p.gloss("M40,170 L214,170", 4, 0.5),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Recycled plastic
# --------------------------------------------------------------------------

_TUB = p.blob(
    (32, 288), (26, 220), (38, 164), (78, 148), (86, 178), (118, 196), (176, 194), (194, 158),
    (250, 154), (330, 162), (358, 184), (364, 236), (360, 288), (360, 288), (32, 288), (32, 288),
)  # fmt: skip


def vintage_car(paint: str, fill: Fill, label: str | None, material: str = "") -> list[str]:
    """A rounded vintage car: a roof on posts over one open seat, sweeping
    mudguards, round lamps and spoked wheels."""
    dark = _shade(fill.base, 0.3)
    rear = "M24,296 C24,198 176,198 182,284 L222,284 L222,300 L166,300 C160,226 44,226 40,296 Z"
    front = "M218,300 L218,284 C226,198 376,198 376,296 L360,296 C356,226 246,226 236,300 Z"
    return [
        p.LIGHT,
        _shadow(200, 354, 160),
        # inside: the far posts, the seat and the wheel
        _line("M62,84 L58,168 M194,84 L200,168", 9), _line("M62,84 L58,168 M194,84 L200,168", 5.4, "", dark),
        *p.solid(p.blob((58, 200), (56, 124), (74, 108), (96, 112), (104, 160), (150, 166), (158, 204)), "#8a5a3a", "round", 2.2),
        p.ink("M72,122 L78,178 M88,118 L94,176", 1.8, 0.45),
        _line("M196,186 L166,150", 5),
        _line("M156,166 L176,136", 9), _line("M156,166 L176,136", 5, "", "#4a4f57"),
        *p.solid("M194,164 L206,98 L218,98 L208,164 Z", GLASS, "slab", p.PART),
        *_body("tub", _TUB, paint, material),
        *p.solid(p.blob((26, 74), (40, 52), (122, 44), (214, 52), (236, 74), (232, 90), (232, 90), (28, 90), (28, 90)), dark, "round"),
        p.gloss(p.curve((52, 62), (120, 54), (190, 58)), 5, 0.6),
        p.ink("M198,166 L198,276 M100,200 L100,276 M100,276 L198,276", 2, 0.5),
        p.ink("M226,176 L226,232 M240,176 L240,232 M254,176 L254,232 M268,176 L268,232", 3, 0.45, dark),
        *p.solid(p.box(174, 214, 18, 8, 4), CHROME, "slab", 1.3),
        # the radiator and the lamp
        *p.solid(p.box(338, 150, 28, 92, 10), CHROME, "drum", 2.2),
        p.ink("M344,164 L344,232 M352,164 L352,232 M360,164 L360,232", 1.6, 0.6),
        *p.solid(p.oval(330, 188, 21, 21), CHROME, "ball", 2.2),
        *p.solid(p.oval(334, 188, 14, 16), LAMP, "ball", 1.4),
        *_wheel(104, 302, 50, "#efe6d2", "spoke"), *_wheel(298, 302, 50, "#efe6d2", "spoke"),
        *(p.ink(" ".join(f"M{cx},302 L{cx + 32 * math.cos(math.pi * k / 5):.1f},{302 + 32 * math.sin(math.pi * k / 5):.1f}" for k in range(10)), 2.4, 0.7) for cx in (104, 298)),
        *p.solid(rear, dark, "slab", 2.2), *p.solid(front, dark, "slab", 2.2),
        p.gloss(p.curve((44, 184), (52, 166), (70, 158)), 6, 0.6),
        p.gloss("M206,164 L318,170", 5, 0.55),
    ]  # fmt: skip


#: look -> its drawing.
DRAWINGS = {
    "die-cast car": die_cast_car,
    "fire engine": fire_engine,
    "police car": police_car,
    "taxi": taxi,
    "tow truck": tow_truck,
    "vintage car": vintage_car,
    "racing car": racing_car,
}
