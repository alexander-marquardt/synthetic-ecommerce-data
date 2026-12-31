"""The sets and the packs sold in the ``pouch`` shape (gen#1194): gift sets in a bag, a travel set,
a hospital bag kit, a bag of dishwasher salt and a sachet of foot peel socks.

:mod:`pouch_looks` says which product is drawn with which. A set draws each item its record counts,
in its own ``class="item"`` group. Each fills at least half of the product area
(``tests/test_pouches_fill_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _circle
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit


def glow_set(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A make-up gift set: the limited edition bag in satin with a bow, and the mascara, lipstick
    and highlighter it holds in front of it."""
    body = "M54,92 L346,92 Q358,92 360,106 L370,300 Q370,330 340,330 L60,330 Q30,330 30,300 L40,106 Q42,92 54,92 Z"
    ribbon = fill.accent
    return [
        *parts.stage(354, 160),
        *parts.cloth(body, paint),
        _lit("M44,150 Q130,120 210,150 Q140,220 40,240 Z", 0.2),
        _dim("M356,170 Q270,230 210,328 L340,328 Q366,326 366,300 Z", 0.1),
        *parts.zipped("M52,112 L348,112", 74, 112),
        # the gift ribbon round the bag, and its bow
        *parts.cloth("M286,92 L310,92 L316,330 L292,330 Z", ribbon, 2),
        *parts.cloth("M298,92 Q246,34 232,62 Q226,90 298,96 Z", ribbon, 2.2),
        *parts.cloth("M298,92 Q350,34 364,62 Q370,90 298,96 Z", ribbon, 2.2),
        *parts.cloth(parts.box(286, 78, 312, 104, 8), _shade(ribbon, 0.12), 2),
        *parts.named(82, 126, 150, 50, label, 32),
        parts.mascara(76, 354, 30, 172, "#2b2430"),
        parts.stick(134, 354, 42, 138, ribbon, "#2b2430"),
        parts.compact(238, 354, 62, "#f3cdb0", HARDWARE),
    ]


def velvet_set(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A lip and cheek duo: a drawstring bag in crushed velvet, its neck gathered by a gold cord,
    with the lipstick and the blusher before it."""
    neck = "M112,40 Q138,54 160,40 Q182,56 204,40 Q226,56 248,40 Q268,54 290,40 L276,112 L126,112 Z"
    body = "M128,112 Q60,144 38,228 Q18,350 92,354 L310,354 Q382,350 364,228 Q342,144 274,112 Z"
    cord = fill.accent
    folds = ["M148,118 Q110,190 102,276 Q128,200 160,118 Z", "M186,118 Q170,190 172,262 Q190,190 198,118 Z",
             "M222,118 Q236,190 236,262 Q246,190 236,118 Z", "M254,118 Q300,190 304,276 Q322,200 266,118 Z"]  # fmt: skip
    return [
        *parts.stage(355, 160),
        *parts.cloth(neck, _shade(fill.base, 0.14)),
        _dim("M140,56 L146,110 L154,110 Z M182,58 L180,110 L190,110 Z M226,58 L216,110 L226,110 Z M266,56 L250,110 L260,110 Z", 0.3),
        *parts.cloth(body, paint),
        *[_dim(d, 0.24) for d in folds],
        # the nap of velvet: pale where it is brushed back
        *[_lit(d, 0.17) for d in ("M70,196 Q120,150 132,150 Q96,220 88,300 Q54,270 70,196 Z", "M204,150 Q222,210 212,270 Q198,210 204,150 Z", "M292,170 Q340,210 342,280 Q316,230 292,170 Z")],
        *parts.strap("M124,112 Q200,130 278,112", cord, 9),
        *parts.strap("M196,120 Q150,150 168,190", cord, 6),
        *parts.strap("M206,120 Q256,148 240,190", cord, 6),
        *[p for x in (168, 240) for p in parts.cloth(f"M{x - 7},188 L{x + 7},188 L{x + 11},220 L{x - 11},220 Z", cord, 1.8)],
        *parts.named(134, 230, 98, 44, label, 26),
        parts.stick(96, 354, 52, 168, "#c2314f", "#2b2430"),
        parts.compact(294, 354, 62, "#e58a86", cord),
    ]  # fmt: skip


def beach_set(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A summer set: a striped beach bag with rope handles, the sun cream and the after-sun
    standing out of it, and the lip balm in front."""
    body = "M34,146 L366,146 L348,336 Q346,354 326,354 L74,354 Q54,354 52,336 Z"
    mouth = "M34,146 Q200,116 366,146 Q200,170 34,146 Z"
    rope = "#e6d3a8"
    near = "M104,190 C96,54 304,54 296,190"
    return [
        *parts.stage(355, 150),
        *parts.strap("M122,140 C122,24 278,24 278,140", _shade(rope, 0.18), 11),
        _path(mouth, _shade(fill.accent, 0.45)),
        parts.tube(132, 236, 78, 200, "#f2a93b", "#ffffff"),
        parts.bottle(258, 236, 76, 196, "#5fb8c9", "#ffffff"),
        *parts.cloth(body, paint),
        _path("M34,146 L366,146 L364,168 L36,168 Z", fill.accent, 2),
        light.stitch("M40,162 L360,162", "#ffffff"),
        *parts.strap(near, rope, 12),
        *[_circle(x, 190, 11, HARDWARE, 2.4) for x in (104, 296)],
        *[_circle(x, 190, 4.6, rope, 1.4) for x in (104, 296)],
        *parts.named(126, 232, 148, 58, label, 28),
        parts.stick(330, 355, 34, 104, "#f3b7ad", fill.accent),
    ]


def travel_minis(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Six travel minis seen through a clear zip bag with a colored binding."""
    trim = fill.accent
    bag = parts.box(28, 74, 372, 354, 22)
    minis = [
        parts.bottle(72, 334, 54, 168, _tint(trim, 0.45), trim),
        parts.tube(130, 334, 56, 150, "#e9a6a0", "#ffffff"),
        parts.bottle(188, 334, 50, 132, "#8fc1b5", "#ffffff"),
        parts.balm(242, 334, 50, 40, "#ffffff", trim),
        parts.tube(294, 334, 50, 144, "#f0cf86", trim),
        parts.bottle(344, 334, 40, 164, "#9db9dc", "#ffffff"),
    ]
    glare = ("M42,150 L106,150 L44,300 Z", "M150,150 L186,150 L104,334 L66,334 Z", "M306,150 L328,150 L250,334 L226,334 Z")  # fmt: skip
    drawn = [
        *parts.stage(355, 160),
        *parts.strap("M52,96 C12,34 116,26 88,92", trim, 10),
        *parts.cloth(bag, paint),
        _dim(parts.box(44, 300, 356, 340, 10), 0.1),
        *minis,
        *[_lit(d, 0.34) for d in glare],
        _line(parts.box(33, 79, 367, 349, 18), 9, "", trim),
        _line(parts.box(38, 84, 362, 344, 15), 1.4, ' stroke-opacity=".6"'),
        *parts.cloth("M34,96 L366,96 L366,132 L34,132 Z", _tint(trim, 0.12), 2),
        *parts.zipped("M42,114 L358,114", 334, 114, parts.STEEL),
        _line(bag, 3),
        _highlight("M48,146 L48,322", 4, 0.8),
        *parts.named(206, 146, 116, 40, label, 24),
    ]
    return parts.fit(drawn, 0.92)


def hospital_kit(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A hospital bag kit: the zip bag with its two handles, and the eight things it keeps
    together in front of it (two washes, a lotion, two balms and three packs of maternity pads)."""
    trim = fill.accent
    body = "M58,112 L342,112 Q368,112 368,140 L372,296 Q372,322 346,322 L54,322 Q28,322 28,296 L32,140 Q32,112 58,112 Z"
    return [
        *parts.stage(356, 164),
        *parts.strap("M122,138 C122,16 278,16 278,138", _shade(trim, 0.2), 13),
        *parts.cloth(body, paint),
        _path("M32,140 Q32,112 58,112 L342,112 Q368,112 368,140 L368,150 L32,150 Z", trim, 2.2),
        *parts.zipped("M46,132 L354,132", 332, 132),
        _lit("M44,166 L104,166 Q82,230 88,310 L56,310 Q40,308 40,292 Z", 0.24),
        light.stitch("M40,162 L360,162", trim),
        *parts.strap("M110,190 C104,60 296,60 290,190", trim, 13),
        *[p for x in (110, 290) for p in parts.cloth(parts.box(x - 14, 164, x + 14, 204, 5), trim, 2)],
        *parts.named(142, 176, 116, 50, label, 30),
        parts.pads(120, 330, 70, 82, "#c9b6de"),
        parts.pads(196, 330, 70, 82, "#f3c6cf"),
        parts.bottle(58, 354, 46, 146, "#7fb8c4", "#ffffff"),
        parts.tube(106, 354, 44, 122, "#f4e3c1", trim),
        parts.pads(134, 355, 92, 56, "#a9cbb7"),
        parts.balm(254, 354, 48, 38, "#ffffff", HARDWARE),
        parts.balm(300, 354, 40, 32, "#f3c6cf", "#ffffff"),
        parts.bottle(344, 354, 44, 138, "#e9a98e", "#ffffff"),
    ]  # fmt: skip


def _crystal(x: float, y: float, r: float) -> list[str]:
    """One grain of coarse salt: a lit cube seen on its corner."""
    top = f"M{x:.1f},{y - r:.1f} L{x + r * 0.87:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f} L{x - r * 0.87:.1f},{y - r * 0.5:.1f} Z"
    left = f"M{x - r * 0.87:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f} L{x:.1f},{y + r:.1f} L{x - r * 0.87:.1f},{y + r * 0.5:.1f} Z"
    right = f"M{x + r * 0.87:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f} L{x:.1f},{y + r:.1f} L{x + r * 0.87:.1f},{y + r * 0.5:.1f} Z"
    return [_path(top, "#ffffff", 1.3), _path(left, "#dbe9f2", 1.3), _path(right, "#a9c4d6", 1.3)]


def salt_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A 2 kg bag of dishwasher salt: a filled film bag, sealed top and foot, printed with its name,
    its weight and the coarse grains inside."""
    bag = "M72,62 L328,62 Q344,130 340,200 Q344,280 330,336 L70,336 Q56,280 60,200 Q56,130 72,62 Z"
    seals = ("M70,34 L330,34 L328,64 L72,64 Z", "M70,334 L330,334 L332,360 L68,360 Z")
    blue = "#1f6fae"
    wave = "M58,176 Q130,146 200,170 Q272,194 342,164 L340,200 Q343,270 331,334 L69,334 Q57,270 60,200 Z"
    grains = [(128, 300, 19), (164, 310, 22), (204, 302, 24), (246, 311, 21), (280, 300, 18), (146, 276, 17), (184, 272, 20), (226, 274, 18), (262, 278, 16), (206, 248, 16)]  # fmt: skip
    return [
        *parts.stage(361, 140),
        *[p for d in seals for p in parts.cloth(d, paint, 2.6)],
        *[_line(" ".join(f"M{x},{y} L{x},{y + 22}" for x in range(80, 326, 7)), 1, ' stroke-opacity=".35"') for y in (38, 337)],
        *parts.cloth(bag, paint),
        _path(wave, blue, 2),
        _line("M58,168 Q130,138 200,162 Q272,186 342,156", 6, "", "#59b7dd"),
        _word("SALT", 200, 124, 230, 60, blue),
        _word("DISHWASHER", 200, 86, 180, 18, "#33424f"),
        _word("2 kg", 200, 212, 120, 40, "#ffffff"),
        *[p for g in grains for p in _crystal(*g)],
        parts.over(bag, "side"),
        parts.over(bag, "fall"),
        # the film's creases where the fill pulls it
        _dim("M72,64 Q108,86 100,150 Q86,100 70,84 Z M328,64 Q292,86 302,150 Q316,100 330,84 Z", 0.12),
        _dim("M70,334 Q96,310 92,262 Q78,300 66,312 Z M330,334 Q304,310 308,262 Q322,300 334,312 Z", 0.18),
        _highlight("M78,96 Q70,190 80,300", 7, 0.6),
        _line(bag, 3),
    ]  # fmt: skip


#: One peel sock seen from the side: its leg, its heel and its foot, toe to the left.
_BOOTIE = "M96,0 L158,0 Q162,56 156,104 Q152,142 118,144 L34,144 Q0,142 2,116 Q6,96 40,90 Q88,80 92,52 Z"


def _bootie(x: float, y: float, film: str) -> str:
    sole = "M4,122 Q40,132 84,130 Q136,130 155,108 Q152,142 118,144 L34,144 Q4,142 4,122 Z"
    body = [
        *parts.cloth(_BOOTIE, film, 2.8),
        _dim(sole, 0.12),
        _lit("M100,12 L116,12 Q118,64 104,84 Q82,104 46,108 Q90,90 98,60 Z", 0.55),
        _line("M94,14 L158,14", 1.6, ' stroke-dasharray="5 3"'),
        _line("M108,96 Q124,92 134,78 M60,100 Q74,102 84,96", 1.4, ' stroke-opacity=".45"'),
    ]
    return f'<g transform="translate({x:g} {y:g})">{"".join(body)}</g>'


def peel_socks(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Foot peel socks: the foil sachet, torn along its notch, with a footprint on its front, and
    the pair of film socks that come out of it."""
    pack = parts.box(28, 32, 268, 352, 8)
    ink = _shade(fill.base, 0.45)
    pale = _tint(fill.base, 0.82)
    toes = [(118, 100, 12), (142, 92, 9), (160, 95, 8), (175, 102, 7), (187, 112, 6)]
    foot = "M108,128 Q142,104 186,128 Q196,150 176,176 Q170,196 174,212 Q174,240 146,240 Q120,238 122,206 Q124,176 110,158 Q102,142 108,128 Z"
    drawn = [
        *parts.stage(355, 158),
        *parts.cloth(pack, paint),
        _line("M28,58 L268,58 M28,328 L268,328", 1.6, ' stroke-opacity=".6"'),
        _line(" ".join(f"M{x},36 L{x},54 M{x},332 L{x},348" for x in range(38, 264, 7)), 1, ' stroke-opacity=".35"', ink),
        _circle(148, 166, 92, pale, 2.4),
        _path(foot, fill.base, 2),
        *[_circle(x, y, r, fill.base, 1.8) for x, y, r in toes],
        _line("M132,150 Q146,142 162,150 M136,216 Q146,222 158,216", 2, ' stroke-opacity=".5"'),
        _lit("M30,60 L92,60 L44,326 L30,326 Z", 0.24),
        _highlight("M40,70 L40,316", 5, 0.5),
        *parts.named(60, 276, 90, 34, label, 20),
        _bootie(210, 118, _tint(fill.base, 0.6)),
        _bootie(178, 208, _tint(fill.base, 0.74)),
    ]  # fmt: skip
    return parts.fit(drawn, 0.92)


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "glow set": glow_set,
    "velvet set": velvet_set,
    "beach set": beach_set,
    "travel minis": travel_minis,
    "hospital kit": hospital_kit,
    "salt bag": salt_bag,
    "peel socks": peel_socks,
}
