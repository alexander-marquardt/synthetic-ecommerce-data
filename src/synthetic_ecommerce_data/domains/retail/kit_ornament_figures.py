"""The ornaments for a shelf: a glazed vase, a carved and a painted bird, a glass orb and a ceramic
pumpkin, each in the material its record names (gen#1197).

They are the products of the ``ornament`` shape of :mod:`kit_decor` and the ``pumpkin`` ornament of
:mod:`kit_motifs`. The record's color is the glaze, the stain or the glass; its accent, where it has
one of its own, is the second glaze.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_festive_parts import (
    contrast,
    dot,
    globe,
    light,
    moved,
    specks,
    turned,
    washed,
)

CLAY = "#c9a583"


def vase(paint: str, fill: Fill, label: str | None, form: str = "") -> list[str]:
    """A thrown ceramic vase: a glossy glaze that runs down from the neck and stops above a bare
    clay foot."""
    body = "M160,36 L240,36 Q232,74 246,96 C318,114 362,170 356,240 Q348,328 272,374 Q200,384 128,374 Q52,328 44,240 C38,170 82,114 154,96 Q168,74 160,36 Z"
    foot = "M97,350 Q200,372 303,350 L272,374 Q200,384 128,374 Z"
    run = "M160,36 L240,36 Q232,74 246,96 C296,108 334,140 349,184 Q338,216 322,196 Q310,178 298,206 Q288,246 272,212 Q258,184 244,206 Q230,262 212,218 Q198,186 184,208 Q168,250 152,210 Q138,180 124,204 Q108,236 94,200 Q80,176 51,184 C66,140 104,108 154,96 Q168,74 160,36 Z"
    rings = " ".join(f"M{x0},{y} Q200,{y + 26} {400 - x0},{y}" for x0, y in ((47, 262), (55, 288), (68, 314)))
    return [
        turned("vase-light", 0.4, 0.4),
        specks(f"glaze-{fill.base.lstrip('#')}", (_shade(fill.base, 0.35), _tint(fill.base, 0.35)), 16, 2.2, 80),
        _shadow(200, 378, 108),
        _path(body, paint),
        washed(body, f"glaze-{fill.base.lstrip('#')}"),
        _path(run, _shade(fill.base, 0.16), 1.2, "", _shade(fill.base, 0.35)),
        _line(rings, 1.8, ' stroke-opacity=".3"', _shade(fill.base, 0.55)),
        _path(foot, CLAY, 1.6),
        washed(body, "vase-light"),
        f'<ellipse cx="200" cy="37" rx="41" ry="11" fill="{_tint(fill.base, 0.25)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<ellipse cx="200" cy="39" rx="31" ry="6.5" fill="{_shade(fill.base, 0.7)}"/>',
        '<path d="M98,176 Q116,138 154,124 Q148,160 124,206 Q108,236 92,232 Q86,200 98,176 Z" fill="#ffffff" fill-opacity=".5"/>',
        _highlight("M84,258 Q88,292 108,322", 7, 0.45),
        _highlight("M177,56 Q178,74 168,92", 5, 0.6),
    ]  # fmt: skip


#: A plump standing bird: its body with the head, its wing, and its tail.
_BIRD = "M34,252 C30,196 74,150 146,150 C160,144 166,132 170,112 C178,66 226,40 270,50 C316,60 338,100 326,146 C318,178 326,202 324,238 C320,312 262,350 186,350 C96,350 40,314 34,252 Z"
_WING = "M58,238 Q104,176 176,192 Q232,206 238,258 Q208,306 146,306 Q92,300 58,238 Z"
_TAIL = "M62,206 L20,178 Q13,191 22,207 Q11,213 16,227 Q23,236 33,238 Q29,254 46,262 L74,272 Z"


def carved_bird(paint: str, fill: Fill, label: str | None, form: str = "") -> list[str]:
    """A bird carved from mango wood: the grain runs through its body and round a knot, the wing
    is cut in with a gouge, and it stands on a turned base."""
    dark = _shade(fill.base, 0.5)
    grain = " ".join(
        f"M{40 + k * 6},{222 + k * 15} C{110},{176 + k * 17} {190},{196 + k * 16} {250},{150 + k * 20} S{322 - k * 4},{120 + k * 22} {325 - k * 5},{130 + k * 24}"
        for k in range(8)
    ) + " M178,120 Q220,86 296,62 M176,136 Q236,104 322,96 M172,104 Q206,70 262,52"
    cuts = " ".join(
        f"M{x},{y} q{26 - k},{-12} {50 - 3 * k},{2}"
        for x, y, k in ((78, 236, 0), (120, 222, 0), (164, 224, 1), (92, 258, 0), (136, 246, 0), (180, 250, 2), (116, 280, 1), (158, 274, 2))
    )
    base = "M108,356 Q108,346 122,346 L272,346 Q286,346 286,356 L292,374 Q200,388 102,374 Z"
    return [
        light("carved-light", 0.34, 0.4),
        turned("base-light"),
        _shadow(198, 378, 108),
        _path("M178,340 L172,358 M222,338 L226,358", "none", 9),
        _path("M178,340 L172,358 M222,338 L226,358", "none", 5, "", dark),
        _path(base, _shade(fill.base, 0.25)),
        washed(base, "base-light"),
        _path(_TAIL, _shade(fill.base, 0.14)),
        _line("M66,214 L27,192 M66,232 L29,217 M68,252 L40,245", 2.4, ' stroke-opacity=".6"', dark),
        _path("M322,98 L380,116 L324,136 Z", _shade(fill.base, 0.4)),
        _line("M326,117 L372,116", 1.6),
        _path(_BIRD, paint),
        _line(grain, 1.8, ' stroke-opacity=".42"', dark),
        f'<ellipse cx="272" cy="252" rx="17" ry="11" fill="{_shade(fill.base, 0.34)}" fill-opacity=".7" stroke="{dark}" stroke-width="1.4"/>',
        _line("M248,252 Q272,228 298,252 Q272,276 248,252", 1.5, ' stroke-opacity=".5"', dark),
        washed(_BIRD, "carved-light"),
        _path(_WING, _shade(fill.base, 0.1), 2.6),
        washed(_WING, "carved-light"),
        _line(cuts, 5, ' stroke-opacity=".5"', dark),
        moved("translate(0 3)", _line(cuts, 1.8, ' stroke-opacity=".5"', "#ffffff")),
        dot(272, 98, 9, dark, 1.6),
        dot(269, 95, 2.6, "#ffffff"),
        _highlight("M196,96 Q208,72 236,64 M74,190 Q100,168 134,164", 6, 0.42),
    ]  # fmt: skip


def painted_bird(paint: str, fill: Fill, label: str | None, form: str = "") -> list[str]:
    """A glazed ceramic bird, its flowers, feathers and dots put on by hand with a brush."""
    brush = contrast(fill.base)
    second = "#f4c542" if brush == "#ffffff" else "#2f6b8f"

    def flower(x: float, y: float, r: float) -> str:
        petals = "".join(
            f'<ellipse cx="{x:g}" cy="{y - r:g}" rx="{r * 0.55:.1f}" ry="{r * 0.8:.1f}" fill="{brush}" transform="rotate({a} {x:g} {y:g})"/>'
            for a in range(0, 360, 60)
        )
        return petals + dot(x, y, r * 0.42, second)

    feathers = " ".join(f"M{x},{y} q20,{-16} 40,0 q-20,16 -40,0 Z" for x, y in ((84, 240), (128, 232), (172, 240), (106, 264), (150, 264), (194, 266), (132, 288)))
    trail = "M176,330 Q236,322 268,286 Q292,254 288,204"
    leaves = " ".join(f"M{x},{y} q{a},{b} {c},{d} q{-a},{-b} {-c},{-d} Z" for x, y, a, b, c, d in ((214, 320, 2, -14, 20, -20), (252, 300, 16, 4, 26, 14), (282, 256, -16, 0, -24, -14), (290, 226, 12, -4, 18, -18)))
    return [
        light("fired-light", 0.5, 0.36),
        _shadow(192, 356, 116),
        _path(_TAIL, paint),
        _line("M58,216 L28,196 M60,234 L28,223 M62,252 L42,250", 4, "", brush),
        _path("M322,98 L376,116 L324,136 Z", "#e39a2d"),
        _line("M326,117 L366,116", 1.6),
        _path(_BIRD, paint),
        _path("M122,341 Q186,362 252,340 L246,352 Q186,364 130,352 Z", _shade(fill.base, 0.3), 1.6),
        _line(trail, 3.4, "", brush),
        _path(leaves, second, 0.8),
        flower(258, 226, 13),
        flower(224, 172, 12),
        flower(286, 172, 9),
        *[dot(x, y, 3.6, brush) for x, y in ((196, 118), (212, 106), (230, 100), (198, 138), (216, 128), (92, 196), (112, 184), (134, 176), (88, 320), (112, 330), (138, 336))],
        _path(_WING, _shade(fill.base, 0.12), 2.6),
        _path(feathers, brush, 0.8, ' fill-opacity=".92"'),
        *[dot(x + 20, y, 3, second) for x, y in ((84, 240), (128, 232), (172, 240), (106, 264), (150, 264), (194, 266), (132, 288))],
        washed(_BIRD, "fired-light"),
        dot(272, 96, 10, "#ffffff", 1.4),
        dot(274, 97, 6, INK),
        dot(271, 94, 2, "#ffffff"),
        '<path d="M190,94 Q204,66 238,58 Q236,72 212,86 Q200,100 192,108 Z" fill="#ffffff" fill-opacity=".62"/>',
        '<path d="M58,214 Q80,172 128,162 Q124,174 98,186 Q80,200 70,222 Z" fill="#ffffff" fill-opacity=".55"/>',
        _highlight("M302,262 Q296,296 268,318", 6, 0.4),
    ]  # fmt: skip


def glass_orb(paint: str, fill: Fill, label: str | None, form: str = "") -> list[str]:
    """A ball of clear tinted glass with a swirl and a few bubbles in it, on a small wooden stand."""
    cx, cy, r = 200, 176, 160
    ball = f"M{cx - r},{cy} A{r},{r} 0 1 1 {cx + r},{cy} A{r},{r} 0 1 1 {cx - r},{cy} Z"
    stand = "M118,336 Q200,364 282,336 L300,374 Q200,392 100,374 Z"
    wood = "#7b5434"
    deep, pale = _shade(fill.base, 0.3), _tint(fill.base, 0.5)
    return [
        globe("orb-light", 0.62, 0.46),
        turned("stand-light"),
        _shadow(200, 380, 112),
        _path(stand, wood),
        _line("M112,352 Q200,378 288,352 M106,364 Q200,388 294,364", 1.6, ' stroke-opacity=".5"', _shade(wood, 0.5)),
        washed(stand, "stand-light"),
        _path(ball, paint),
        # the color turns through the glass, dark at the back and pale at the front
        f'<path d="M74,122 C132,40 268,74 262,150 C256,222 140,196 132,254 C128,292 190,318 246,300 C178,340 84,300 84,238 C84,170 206,182 208,136 C208,92 122,92 74,122 Z" fill="{deep}" fill-opacity=".5"/>',
        f'<path d="M322,120 C338,200 300,280 212,280 C160,278 170,226 224,214 C290,200 312,170 322,120 Z" fill="{pale}" fill-opacity=".6"/>',
        washed(ball, "orb-light"),
        *[f'<circle cx="{x}" cy="{y}" r="{s}" fill="#ffffff" fill-opacity=".3" stroke="#ffffff" stroke-width="1.6" stroke-opacity=".8"/>' for x, y, s in ((236, 122, 7), (258, 252, 5), (166, 244, 8), (290, 176, 4), (206, 296, 4))],
        # a window in the upper left, and the light gathered at the far side
        '<path d="M84,128 Q108,74 158,50 L172,82 Q136,98 118,138 Z" fill="#ffffff" fill-opacity=".72"/>',
        _line("M120,64 L146,92 M96,104 L144,112", 2.4, ' stroke-opacity=".5"', deep),
        '<path d="M330,206 Q314,272 248,310 Q298,262 330,206 Z" fill="#ffffff" fill-opacity=".45"/>',
        _line(ball, 1.4, ' stroke-opacity=".5"', "#ffffff"),
        # the ball sinks into the stand's cup
        f'<path d="M124,316 Q200,350 276,316 L282,337 Q200,365 118,337 Z" fill="{_tint(wood, 0.2)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight("M134,331 Q160,343 190,345", 3, 0.5),
    ]  # fmt: skip


#: A pumpkin's lobes, back to front: the center of each and how wide and tall it is.
LOBES = ((82, 66, 118), (318, 66, 118), (122, 74, 130), (278, 74, 130), (162, 72, 137), (238, 72, 137), (200, 62, 140))


def pumpkin_body(cy: float, paint: str, base: str, gid: str) -> list[str]:
    """A ribbed pumpkin 360 wide round (200, ``cy``), each lobe under the light ``gid``."""
    out = []
    for i, (x, rx, ry) in enumerate(LOBES):
        d = f"M{x},{cy - ry:g} C{x + rx * 1.26:g},{cy - ry:g} {x + rx * 1.26:g},{cy + ry:g} {x},{cy + ry:g} C{x - rx * 1.26:g},{cy + ry:g} {x - rx * 1.26:g},{cy - ry:g} {x},{cy - ry:g} Z"
        out += [_path(d, paint, 2.4, "", _shade(base, 0.5)), washed(d, gid)]
        side = 0.13 if i % 2 else 0.04
        out.append(f'<path d="{d}" fill="#000000" fill-opacity="{side if i < 6 else 0}"/>')
    return out


def ceramic_pumpkin(paint: str, fill: Fill, label: str | None, form: str = "") -> list[str]:
    """A ceramic pumpkin: a high glaze that pools darker between its ribs, and a curled stem."""
    stem = "M178,92 Q186,66 176,38 Q190,18 222,22 Q236,28 230,42 Q212,42 212,60 Q212,80 224,94 Q200,108 178,92 Z"
    green = "#6b7f3e"
    shine = "".join(
        f'<path d="{d}" fill="#ffffff" fill-opacity=".58"/>'
        for d in ("M66,168 Q78,130 104,116 Q98,150 82,184 Q70,190 66,168 Z", "M134,142 Q144,116 162,110 Q160,142 148,172 Q134,172 134,142 Z", "M192,136 Q200,116 214,116 Q212,142 204,162 Q194,160 192,136 Z")
    )
    crackle = "M96,280 l14,-10 l4,-16 M150,316 l10,-14 l-4,-16 M250,300 l12,-12 l14,2 M296,262 l10,-14 M206,322 l6,-16"
    return [
        light("glazed-light", 0.4, 0.36),
        _shadow(200, 352, 142),
        *pumpkin_body(216, paint, fill.base, "glazed-light"),
        '<ellipse cx="200" cy="92" rx="52" ry="14" fill="#000000" fill-opacity=".26"/>',
        _path(stem, green),
        washed(stem, "glazed-light"),
        _line("M190,92 Q198,64 190,40 M204,92 Q200,62 206,34", 1.8, ' stroke-opacity=".6"', _shade(green, 0.5)),
        _highlight("M184,42 Q196,28 214,28", 3.6, 0.6),
        shine,
        _highlight("M330,196 Q336,240 318,278", 6, 0.35),
        _line(crackle, 1, ' stroke-opacity=".3"', _shade(fill.base, 0.6)),
    ]  # fmt: skip


DRAWINGS = {
    "glazed vase": vase,
    "carved bird": carved_bird,
    "painted bird": painted_bird,
    "glass orb": glass_orb,
    "ceramic pumpkin": ceramic_pumpkin,
}
