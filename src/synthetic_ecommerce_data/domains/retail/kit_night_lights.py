"""Night lights as they are sold: a lit, molded shell on its base, or with its plug (#1197).

:mod:`light_figure_looks` says which product is drawn with which of these. The shell keeps the
record's color and is bright where the lamp stands behind it. Its base or lead is the one its
record names: a touch base, a charging stand, a battery base with a timer button, or a plug.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_play_parts as p
from synthetic_ecommerce_data.domains.retail.kit import INK, Fill, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow

PLASTIC, BRASS, CORD = "#f3f1ea", "#d9b45a", "#e6e3da"
#: A lamp's own light, its on-light, and the pink of a cheek.
ON, CHEEK = "#54c46a", "#ef8f9c"


def _halo(cx: float, cy: float, r: float) -> str:
    """The lamp's light on the wall behind it. It stays inside the lamp's own height and width, so
    it makes no drawing larger; the fill test leaves it out (``class="halo"``)."""
    return p.wash(p.oval(cx, cy, r, r), "halo", "halo")


def _shell(d: str, paint: str, width: float = p.EDGE) -> list[str]:
    """A translucent shell lit from inside: bright at its middle, its own color at the edge."""
    return [*p.solid(d, paint, "rim", width), p.wash(d, "glow")]


def _dock(cx: float, top: float, rx: float, h: float, color: str = PLASTIC) -> list[str]:
    """A round base of two parts: its side with the seam, and its top with the lamp's light on it."""
    ry = rx * 0.17
    return [
        *p.solid(p.drum(cx, top, rx, h, ry), color, "drum"),
        p.ink(f"M{cx - rx:g},{top + h * 0.72:g} Q{cx:g},{top + h * 0.72 + ry * 1.8:g} {cx + rx:g},{top + h * 0.72:g}", 1.2, 0.35),
        *p.solid(p.oval(cx, top, rx, ry), _tint(color, 0.5), "slab", p.PART),
        p.wash(p.oval(cx, top, rx * 0.94, ry * 0.9), "halo"),
    ]


def _button(cx: float, cy: float, r: float) -> list[str]:
    """A round button standing on the front of a base."""
    return p.solid(p.oval(cx, cy, r, r * 0.8), "#ffffff", "ball", 1.4)


def _moon(cx: float, cy: float, s: float) -> str:
    """The crescent of a sleep timer's button."""
    return p.flat(
        f"M{cx + s * 0.4:g},{cy - s:g} C{cx - s * 1.3:g},{cy - s:g} {cx - s * 1.3:g},{cy + s:g} {cx + s * 0.4:g},{cy + s:g} "
        f"C{cx - s * 0.5:g},{cy + s * 0.5:g} {cx - s * 0.5:g},{cy - s * 0.5:g} {cx + s * 0.4:g},{cy - s:g} Z",
        "#4c5f86",
    )


def _lead(d: str) -> list[str]:
    """A round cable along ``d``."""
    return [_line(d, 8.4), _line(d, 5.4, "", CORD), p.gloss(d, 1.6, 0.8)]


def _socket(power: str, x: float, y: float) -> list[str]:
    """What a base shows at (``x``, ``y``) of the lamp's own power: a charging port and its light, or
    the door over its batteries. A lamp on a lead shows neither (:func:`_tail`)."""
    if power == "Rechargeable":
        return [*p.solid(p.box(x - 13, y - 4, 26, 9, 4), "#4a5058", "slab", 1.2), p.flat(p.oval(x + 22, y, 4.2, 3.4), ON)]
    if power == "Battery-Powered":
        return [
            *p.solid(p.box(x - 20, y - 7, 40, 14, 4), "#dcd9d0", "slab", 1.2),
            p.ink(f"M{x - 14:g},{y:g} h9 M{x - 9.5:g},{y - 4:g} v8 M{x + 5:g},{y:g} h9", 1.6, 0.8),
        ]
    return []


def _tail(power: str, x: float) -> list[str]:
    """The lead of a USB or a plug-in lamp, out of the right of its base at ``x`` to its connector."""
    if power not in ("USB-Powered", "Plug-In"):
        return []
    usb = power == "USB-Powered"
    mid = (x + 364) / 2
    pins = [(357.5, 12, "#c9ced4")] if usb else [(355.5, 5, BRASS), (366.5, 5, BRASS)]
    return [
        *_lead(p.curve((x - 12, 336), (x + 8, 330), (mid + 2, 306), (360, 306), (363.5, 322))),
        *(part for left, wide, color in pins for part in p.solid(p.box(left, 343, wide, 14, 1), color, "drum", 1.3)),
        *p.solid(p.box(355, 318, 17, 26, 3) if usb else p.box(352, 318, 23, 26, 6), "#ffffff", "drum", 1.6),
    ]


# --------------------------------------------------------------------------
# Animals
# --------------------------------------------------------------------------

_DINO = p.blob(
    (58, 116), (74, 66), (116, 44), (158, 62), (174, 108), (190, 152), (236, 146), (288, 172),
    (318, 222), (344, 240), (364, 200), (372, 208), (366, 262), (330, 304), (262, 318), (168, 318),
    (106, 308), (88, 262), (98, 212), (100, 172), (72, 156),
)  # fmt: skip
_PLATES = ((166, 84, -62), (188, 132, -40), (234, 136, -8), (282, 154, 26), (316, 198, 52))


def dinosaur(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A long-necked dinosaur of molded silicone on its touch base. One that states its power shows
    it, and the dots of its three brightness levels."""
    dark = _shade(fill.base, 0.2)
    plate = p.blob((-19, 8), (-9, -20), (0, -30), (9, -20), (19, 8), (0, 14))
    return [
        p.LIGHT,
        _shadow(186, 358, 160),
        _halo(200, 190, 160),
        *_tail(power, 336),
        *_dock(186, 306, 150, 26),
        *(
            f'<g transform="translate({x} {y}) rotate({a})">{"".join(_shell(plate, dark, p.PART))}</g>'
            for x, y, a in _PLATES
        ),
        *_shell(_DINO, paint),
        # the far foot, then the two near ones, each with its toes
        *_shell(p.blob((214, 250), (252, 214), (296, 232), (306, 284), (298, 326), (232, 328), (222, 296)), paint),
        *_shell(p.blob((114, 262), (144, 240), (172, 262), (174, 304), (176, 328), (112, 328), (112, 300)), paint),
        p.ink("M126,326 L126,316 M142,328 L142,316 M158,327 L158,316 M248,327 L248,316 M264,328 L264,316 M280,327 L280,316", 2, 0.5),
        *(p.flat(p.oval(x, y, r, r * 0.86), dark, 0.5) for x, y, r in ((206, 186, 13), (246, 184, 9), (178, 206, 8), (276, 204, 7), (134, 128, 7))),
        *p.eye(104, 98, 9),
        p.flat(p.oval(118, 124, 11, 7), CHEEK, 0.6),
        p.ink("M64,130 Q80,142 98,132", 2.4),
        p.flat(p.oval(68, 104, 2.6, 2.2), INK, 0.7),
        p.gloss(p.curve((86, 68), (108, 56), (134, 62)), 7, 0.75),
        p.gloss(p.curve((206, 160), (240, 156), (270, 168)), 6, 0.6),
        # the touch mark on the base: a finger's ring
        *p.solid(p.oval(176, 343, 25, 9), "#ffffff", "ball", 1.4),
        p.ink(p.oval(176, 343, 14, 4.6), 1.8, 0.8, "#3f7fb0"),
        *(p.flat(p.oval(x, 340, 4.4, 3.2), c) for x, c in (((222, ON), (238, ON), (254, "#c9ced4")) if power else ())),
        *_socket(power, 102, 338),
    ]  # fmt: skip


_BIRD = p.blob(
    (74, 146), (98, 84), (154, 46), (222, 54), (272, 102), (306, 160), (346, 158), (372, 140),
    (366, 190), (334, 250), (280, 298), (200, 314), (122, 300), (74, 246), (62, 192),
)  # fmt: skip


def bird(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A plump bird of molded silicone on a base, with its sleep timer's button."""
    dark = _shade(fill.base, 0.2)
    wing = p.blob((176, 196), (210, 162), (268, 176), (326, 212), (290, 250), (232, 262), (190, 238))
    return [
        p.LIGHT,
        _shadow(196, 358, 140),
        _halo(208, 188, 156),
        *_tail(power, 332),
        *_dock(196, 304, 136, 28),
        *_shell(_BIRD, paint),
        *_shell(wing, paint, p.PART),
        p.ink(p.curve((226, 236), (262, 236), (298, 220)), 2, 0.45, dark),
        p.ink(p.curve((212, 218), (252, 218), (304, 206)), 2, 0.45, dark),
        *p.solid(p.blob((78, 134), (52, 146), (30, 162), (54, 170), (80, 174), (88, 154)), "#f0b23e", "round", p.PART),
        p.ink("M34,162 Q60,158 82,156", 1.6, 0.6),
        *p.eye(122, 130, 10),
        p.flat(p.oval(128, 164, 14, 9), CHEEK, 0.6),
        p.gloss(p.curve((112, 86), (142, 66), (180, 62)), 8, 0.75),
        *_button(196, 340, 15),
        _moon(197, 340, 7),
        *_socket(power, 128, 336),
    ]  # fmt: skip


_CAT_BODY = p.blob(
    (92, 300), (92, 220), (138, 142), (216, 104), (300, 122), (352, 184), (366, 262), (350, 312),
    (220, 320),
)  # fmt: skip
_CAT_HEAD = p.blob(
    (32, 236), (36, 178), (40, 126), (52, 124), (92, 154), (134, 150), (170, 116), (184, 118),
    (190, 172), (200, 228), (176, 284), (116, 304), (56, 286),
)  # fmt: skip


def cat(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A sleeping cat of molded silicone, curled on a base with its one-hour timer."""
    line = "#6d5a52"
    tail = p.blob((352, 238), (374, 276), (352, 316), (284, 326), (214, 326), (194, 310), (214, 296), (290, 294), (326, 276))
    return [
        p.LIGHT,
        _shadow(200, 358, 160),
        _halo(204, 206, 150),
        *_tail(power, 336),
        *p.solid(p.box(36, 306, 306, 52, 22), PLASTIC, "slab"),
        p.ink("M38,344 L340,344", 1.2, 0.35),
        *_shell(_CAT_BODY, paint),
        p.ink(p.curve((262, 292), (252, 244), (286, 206), (332, 214)), 2.2, 0.4),
        *_shell(tail, paint, 2.2),
        *_shell(_CAT_HEAD, paint),
        p.flat("M50,140 L52,178 L80,162 Z", CHEEK, 0.55),
        p.flat("M176,132 L150,156 L180,174 Z", CHEEK, 0.55),
        p.ink("M62,220 Q80,238 98,222 M134,220 Q152,236 170,218", 3.6, 0.9, line),
        p.flat(p.blob((106, 240), (116, 237), (126, 240), (116, 250)), "#e58794"),
        p.ink("M116,250 Q114,262 102,260 M116,250 Q118,262 130,260", 2.4, 0.8, line),
        p.ink("M50,246 L18,240 M52,256 L22,260 M182,244 L212,236 M180,254 L210,258", 1.6, 0.5, line),
        p.flat(p.oval(68, 254, 13, 8), CHEEK, 0.5),
        p.flat(p.oval(162, 252, 13, 8), CHEEK, 0.5),
        p.ink("M250,120 Q256,134 252,148 M276,120 Q284,134 280,150 M302,128 Q310,142 306,158", 4, 0.18, line),
        p.gloss(p.curve((200, 124), (238, 116), (276, 122)), 7, 0.8),
        *_button(204, 342, 14),
        p.ink("M204,342 L204,335 M204,342 L209,344", 2, 0.9, "#4c5f86"),
        *_socket(power, 116, 342),
    ]  # fmt: skip


_WHALE = p.blob(
    (30, 206), (40, 128), (96, 72), (178, 54), (252, 76), (300, 124), (328, 134), (342, 108),
    (360, 122), (360, 186), (328, 248), (262, 292), (170, 304), (84, 286), (40, 250),
)  # fmt: skip


def whale(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A plump silicone whale that glows, with the lead it runs from, or the port or the battery door
    of one that has none."""
    plug = [
        *_lead(p.curve((318, 246), (352, 282), (352, 330), (300, 340), (246, 338), (214, 338))),
        # the strain relief, the body and the pins
        *p.solid(p.box(192, 330, 26, 16, 4), CORD, "slab", 1.6),
        *p.solid(p.box(122, 316, 74, 42, 11), PLASTIC, "slab", 2.2),
        *p.solid(p.box(92, 322, 31, 8, 2), BRASS, "slab", 1.4),
        *p.solid(p.box(92, 344, 31, 8, 2), BRASS, "slab", 1.4),
        p.ink("M146,322 L146,352 M156,322 L156,352 M166,322 L166,352", 1.8, 0.35),
    ]
    lead = [
        *_lead(p.curve((318, 246), (352, 282), (352, 330), (300, 340), (246, 338), (214, 338))),
        *p.solid(p.box(150, 324, 66, 28, 6), "#ffffff", "slab", 2),
        *p.solid(p.box(112, 328, 39, 20, 2), "#c9ced4", "slab", 1.6),
        p.ink("M120,334 h10 M120,342 h10", 3, 0.6),
    ]
    cable = {"Plug-In": plug, "USB-Powered": lead}.get(power, _dock(172, 306, 110, 30))
    fluke = p.blob((336, 132), (300, 92), (290, 48), (316, 46), (344, 72), (360, 40), (374, 44), (374, 88), (358, 134))
    return [
        p.LIGHT,
        _shadow(196, 356, 160),
        _halo(190, 180, 158),
        *cable,
        *_shell(fluke, paint),
        *_shell(_WHALE, paint),
        p.flat(p.blob((34, 226), (92, 244), (176, 240), (246, 216), (252, 270), (172, 300), (88, 284), (44, 252)), "#ffffff", 0.5),
        p.ink(p.curve((32, 214), (92, 238), (170, 238), (238, 212)), 2.6, 0.7),
        p.ink(p.curve((76, 250), (130, 260), (200, 252)) + " " + p.curve((84, 266), (136, 276), (206, 268)) + " " + p.curve((106, 281), (146, 288), (196, 284)), 1.8, 0.35),
        *_shell(p.blob((212, 224), (252, 222), (286, 258), (282, 290), (244, 276), (216, 254)), paint, 2.2),
        *p.eye(92, 186, 10),
        p.flat(p.oval(118, 208, 15, 9), CHEEK, 0.55),
        p.ink(p.curve((166, 66), (180, 60), (194, 66)), 4, 0.5),
        *_socket(power, 172, 340),
        p.gloss(p.curve((72, 118), (106, 88), (150, 74)), 9, 0.8),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Stars
# --------------------------------------------------------------------------


def star_lamp(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A plump silicone star standing on its base, with the charge light and the port of a rechargeable one."""
    body = p.star(200, 204, 190, 118, 0.36)
    inner = p.star(200, 204, 156, 96, 0.36)
    return [
        p.LIGHT,
        _shadow(200, 358, 130),
        _halo(200, 190, 156),
        *_tail(power, 304),
        *_dock(200, 326, 104, 18),
        *_shell(body, paint),
        p.ink(inner, 2, 0.16),
        *p.eye(168, 204, 9),
        *p.eye(232, 204, 9),
        p.ink("M184,226 Q200,242 216,226", 3.2, 0.85),
        p.flat(p.oval(146, 226, 14, 9), CHEEK, 0.55),
        p.flat(p.oval(254, 226, 14, 9), CHEEK, 0.55),
        p.gloss(p.curve((160, 122), (174, 92), (192, 56)), 9, 0.85),
        p.gloss(p.curve((58, 166), (84, 162), (106, 160)), 7, 0.7),
        *_socket(power, 200, 345),
    ]  # fmt: skip


def star_plug(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A star shade on its housing. A plug-in one hangs from two pins to the wall, with a light
    sensor; another has its USB lead or its battery door. The star's face is plain, for a film's badge."""
    face = p.star(192, 202, 188, 114, 0.28)
    back = p.star(206, 208, 188, 114, 0.28)
    return [
        p.LIGHT,
        _shadow(200, 358, 90),
        _halo(196, 190, 156),
        *(part for y in ((268, 312) if power == "Plug-In" else ()) for part in p.solid(p.box(276, y, 62, 9, 3), BRASS, "slab", 1.6)),
        *(_tail(power, 290) if power == "USB-Powered" else []),
        *p.solid(p.box(140, 236, 140, 122, 20), PLASTIC, "slab"),
        p.flat(p.box(254, 246, 20, 102, 10), "#000000", 0.1),
        p.ink("M148,332 L272,332", 1.2, 0.35),
        *p.solid(back, _shade(fill.base, 0.24), "slab"),
        *_shell(face, paint),
        p.ink(p.star(192, 202, 162, 98, 0.28), 2, 0.22),
        p.gloss(p.curve((154, 118), (168, 86), (184, 52)), 8, 0.85),
        p.gloss(p.curve((50, 158), (78, 154), (100, 152)), 7, 0.7),
        *(_socket(power, 200, 346) or p.solid(p.oval(200, 345, 7, 7), "#4a5058", "ball", 1.4)),
    ]  # fmt: skip


def star_lantern(paint: str, fill: Fill, label: str | None, power: str = "") -> list[str]:
    """A folded star lantern: ten facets in a metal frame, pierced with small holes, on a foot,
    with a ring to carry it by."""
    cx, cy, metal = 200.0, 206.0, "#b98b4a"
    rim = []
    for k in range(10):
        r = 112 if k % 2 else 174
        a = math.pi * k / 5 - math.pi / 2
        rim.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    outline = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in rim) + " Z"
    facets, holes = [], []
    for k, (x, y) in enumerate(rim):
        nx, ny = rim[(k + 1) % 10]
        side = f"M{cx:g},{cy:g} L{x:.1f},{y:.1f} L{nx:.1f},{ny:.1f} Z"
        facets.append(p.flat(side, "#000000", 0.17 if k % 2 == 0 else 0.03))
        mx, my = (cx + 1.45 * x + 1.45 * nx) / 3.9, (cy + 1.45 * y + 1.45 * ny) / 3.9
        holes += [p.flat(p.oval(cx + (mx - cx) * s, cy + (my - cy) * s, d, d), "#fffbe2")
                  for s, d in ((0.62, 3.2), (0.9, 4), (1.17, 3.2))]  # fmt: skip
    spokes = " ".join(f"M{cx:g},{cy:g} L{x:.1f},{y:.1f}" for x, y in rim)
    return [
        p.LIGHT,
        _shadow(200, 358, 110),
        _halo(200, 190, 156),
        _line(p.oval(200, 34, 13, 13), 5.6),
        _line(p.oval(200, 34, 13, 13), 3, "", metal),
        *_tail(power, 292),
        *_dock(200, 332, 92, 13, metal),
        *p.solid("M176,300 L224,300 L236,334 L164,334 Z", metal, "drum"),
        _path(outline, paint, 5),
        *facets,
        p.wash(outline, "glow"),
        p.ink(spokes, 2.6, 0.85, _shade(metal, 0.2)),
        *holes,
        _line(outline, 3, "", metal),
        *p.solid(p.oval(200, 206, 9, 9), metal, "ball", 1.4),
        *p.solid(p.box(184, 42, 32, 14, 4), metal, "drum", p.PART),
        p.gloss("M190,62 L166,104", 3, 0.7),
        *_socket(power, 200, 348),
    ]


#: look -> its drawing.
DRAWINGS = {
    "bird night light": bird,
    "cat night light": cat,
    "dinosaur night light": dinosaur,
    "star lamp": star_lamp,
    "star lantern": star_lantern,
    "star plug light": star_plug,
    "whale night light": whale,
}
