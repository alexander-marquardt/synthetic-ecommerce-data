"""Car polish, car shampoo and liquid car wax, each in the pack it is sold in (gen#1196).

All of them are the ``bottle`` shape of :mod:`kit_packs`; :mod:`household_car_looks` gives each
product the look named here. The record's base color is its brand's, on the bottle, and its accent
the cap. None carries a word on its label, so its picture says what it is for.

================  ==========================================  ==============================
look              the pack                                    on its label
================  ==========================================  ==============================
cutting compound  a straight bottle under a flip cap          a polishing pad on swirled paint
scratch kit       a tube before its box, with the pad in it   a scratch, half gone
headlight polish  a flat, waisted bottle under a flip cap     a lamp, half yellowed
neutral shampoo   a flask with a molded grip                  a car in suds, a balance scale
wash and wax      the same flask                              a car under a shine, a palm leaf
ceramic shampoo   the same flask                              a car in a shell of hexagons
snow foam         a canister with a handle on top             a car under a coat of foam
liquid wax        a glossy bottle, broad at the shoulder      a polished hood in reflection
================  ==========================================  ==============================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel_word,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_plastic_bottle import (
    LEAF,
    LIGHTS,
    RUBBER,
    STEEL,
    WATER,
    box,
    bubbles,
    car,
    disk,
    drop,
    flip_cap,
    gleam,
    lit,
    molded,
    outline,
    printed,
    screw_cap,
    sticker,
)

NIGHT = "#23272d"
FOAM = "#eef4f8"


def _stand(parts: list[str], reach: float = 132) -> list[str]:
    return [f"<defs>{LIGHTS}</defs>", _shadow(200, 358, reach), *parts]


# --------------------------------------------------------------------------
# Polishes
# --------------------------------------------------------------------------


def cutting_compound(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A polishing compound: a straight bottle under a wide flip cap, and on its dark label a foam
    pad working the swirl marks out of the paint."""
    body = outline(200, (76, 92), (((82, 96), (104, 104)), ((116, 110), (116, 130)), ((116, 340),), ((116, 360), (98, 360))))  # fmt: skip
    swirls = " ".join(
        f"M{200 - r},248 A{r},{r * 0.8:g} 0 0 1 {200 + r * 0.7:g},{248 - r * 0.57:.1f}"
        for r in (62, 72, 82, 92)
    )
    return _stand([
        *molded(body, paint),
        *flip_cap(200, 96, 80, 62, fill.accent),
        *sticker("M84,142 Q200,152 316,142 L316,334 Q200,344 84,334 Z", fill, NIGHT),
        _path("M84,142 Q200,152 316,142 L316,156 Q200,166 84,156 Z M84,320 Q200,330 316,320 L316,334 Q200,344 84,334 Z", _tint(fill.base, 0.25), 1),
        _path("M100,170 Q200,178 300,170 L300,310 Q200,318 100,310 Z", _tint(fill.base, 0.12), LW_DETAIL),
        _line(swirls, 2, ' stroke-opacity=".65"', "#ffffff"),
        _lit("M262,174 L298,172 L298,306 L214,312 Z", 0.22),
        # the pad, its hook-and-loop backing and the machine's spindle
        f'<ellipse cx="200" cy="262" rx="56" ry="42" fill="#e58a2e" stroke="{INK}" stroke-width="2.4"/>',
        '<ellipse cx="200" cy="262" rx="56" ry="42" fill="url(#side-light)"/>',
        f'<ellipse cx="200" cy="254" rx="44" ry="31" fill="{RUBBER}" stroke="{INK}" stroke-width="2"/>',
        disk(200, 252, 14, STEEL, 1.8),
        disk(200, 252, 5, NIGHT),
        _highlight("M166,244 Q176,230 196,228", 4, 0.6),
        gleam(276, 206, 17),
        gleam(284, 282, 10),
        *_panel_word(100, 160, 200, 26, label, 20),
        _highlight("M93,132 Q95,116 116,112 M93,162 L93,312", 5, 0.5),
    ])  # fmt: skip


def scratch_kit(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A scratch remover: the tube of cream standing on its cap before its box, and the pad that
    comes in it."""
    tube = "M190,92 L318,92 L304,304 L204,304 Z"
    crimp = " ".join(f"M{x},76 L{x},91" for x in range(196, 316, 8))
    pale = _tint(fill.base, 0.12)

    def scratched(x: float, y: float, w: float, h: float) -> list[str]:
        """A panel of paint, a scratch running into its polished half."""
        return [
            *lit(box(x, y, w, h), "#b8323a", "head-light"),
            _lit(f"M{x + w * 0.56:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x + w * 0.4:g},{y + h:g} Z", 0.3),
            _line(f"M{x + 7:g},{y + h * 0.74:g} L{x + w * 0.3:g},{y + h * 0.5:g} L{x + w * 0.52:g},{y + h * 0.4:g}", 3, "", "#f6ecec"),
            gleam(x + w * 0.76, y + h * 0.36, min(w, h) * 0.24),
        ]  # fmt: skip

    return _stand([
        # the box, seen a little from its left
        _path("M52,54 L74,42 L232,42 L232,54 Z", _tint(fill.base, 0.35), LW_DETAIL),
        *lit("M52,54 L232,54 L232,346 L52,346 Z", _tint(fill.base, 0.82), "sheet-light", LW),
        _path("M52,54 L232,54 L232,96 L52,96 Z", fill.base, LW_DETAIL),
        *lit(box(52, 318, 180, 28), _shade(fill.accent, 0.1), "head-light", LW_DETAIL),
        *scratched(68, 114, 112, 92),
        *car(64, 226, 1.02, pale),
        _highlight("M60,62 L60,312 M72,66 L180,66", 4, 0.5),
        # the tube on its cap
        _path("M188,74 L320,74 L318,94 L190,94 Z", _shade(fill.base, 0.12), LW),
        _line(crimp, 1.4, ' stroke-opacity=".5"'),
        *molded(tube, paint),
        _dim("M190,92 L318,92 L314,132 Q254,108 195,132 Z", 0.12),
        *lit("M206,300 L302,300 L306,352 Q306,358 298,358 L210,358 Q202,358 202,352 Z", fill.accent, width=LW),
        _line(" ".join(f"M{x},306 L{x},352" for x in range(214, 300, 9)), 1.3, ' stroke-opacity=".4"', _tint(fill.accent, 0.4)),
        *sticker("M203,140 L305,140 L299,282 L209,282 Z", fill),
        *scratched(216, 152, 76, 74),
        disk(254, 254, 17, "#e58a2e", 1.8),
        disk(254, 254, 8, "#f3b266", 1),
        *_panel_word(204, 270, 100, 14, label, 12),
        _highlight("M202,112 L211,290", 5, 0.6),
        # the round foam pad leaning on the box
        f'<ellipse cx="122" cy="331" rx="42" ry="27" fill="{_shade("#e58a2e", 0.25)}" stroke="{INK}" stroke-width="2.4"/>',
        f'<ellipse cx="122" cy="324" rx="42" ry="26" fill="#e58a2e" stroke="{INK}" stroke-width="2.4"/>',
        '<ellipse cx="122" cy="324" rx="42" ry="26" fill="url(#side-light)"/>',
        _highlight("M92,318 Q102,304 124,304", 4, 0.6),
    ], 150)  # fmt: skip


def headlight_polish(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A headlight restorer: a flat bottle waisted at its middle, and a lamp wiped half clear."""
    body = outline(200, (46, 92), (((52, 110), (94, 118)), ((134, 130), (128, 180)), ((116, 226), (126, 270)), ((132, 316), (126, 344)), ((122, 360), (104, 360))))  # fmt: skip
    lamp = "M112,256 Q116,204 176,192 Q250,180 290,206 Q292,250 262,280 Q214,300 150,294 Q112,286 112,256 Z"
    return _stand([
        *molded(body, paint),
        *flip_cap(200, 96, 50, 62, fill.accent),
        *sticker("M98,168 Q200,156 302,168 Q296,226 304,322 Q200,336 96,322 Q104,226 98,168 Z", fill, NIGHT),
        _path(lamp, STEEL, 3),
        _path("M122,254 Q126,212 180,202 Q246,190 280,212 Q280,246 256,272 Q212,290 154,284 Q122,276 122,254 Z", "#eaf6fb", LW_DETAIL),
        disk(170, 246, 27, "#cfdde4", 2),
        disk(170, 246, 16, "#ffffff", 1.4),
        disk(236, 236, 22, "#cfdde4", 2),
        disk(236, 236, 12, "#ffffff", 1.4),
        # the fogged half not yet wiped
        f'<path d="M122,254 Q126,212 180,202 L200,198 Q188,240 204,286 Q176,287 154,284 Q122,276 122,254 Z" fill="#d8ab3e" fill-opacity=".72" stroke="{_shade("#d8ab3e", 0.3)}" stroke-width="1.2"/>',
        _highlight("M214,206 Q250,200 270,216", 4, 0.95),
        gleam(268, 200, 18),
        gleam(230, 268, 10),
        _line("M110,306 Q200,320 290,306", 4, "", _tint(fill.base, 0.3)),
        *_panel_word(110, 300, 180, 24, label, 18),
        _highlight("M83,184 Q76,146 108,130", 7, 0.6),
        _highlight("M85,308 Q82,276 89,240", 5, 0.5),
    ])  # fmt: skip


# --------------------------------------------------------------------------
# Shampoos
# --------------------------------------------------------------------------


def _flask(paint: str, fill: Fill, sign: list[str], label: str | None) -> list[str]:
    """The shampoos' flask: a big bottle with a molded grip down one side, a car on its label under
    the ``sign`` of its formula."""
    body = "M150,84 L150,98 Q148,112 116,116 Q72,122 72,166 L72,338 Q72,360 94,360 L306,360 Q328,360 328,338 L328,190 Q328,150 292,130 Q252,114 250,98 L250,84 Z"
    grip = "M90,176 Q90,156 104,156 Q118,156 118,176 L118,316 Q118,334 104,334 Q90,334 90,316 Z"
    return _stand([
        *molded(body, paint),
        *screw_cap(200, 90, 56, 58, fill.accent),
        *lit(grip, _shade(fill.base, 0.35), "head-light", 2),
        _line(" ".join(f"M94,{y} L114,{y}" for y in range(182, 322, 17)), 2.4, ' stroke-opacity=".5"'),
        _highlight("M116,176 L116,316", 2.4, 0.55),
        *sticker("M132,152 L312,152 L312,340 L132,340 Z", fill),
        *sign,
        *_panel_word(136, 318, 172, 20, label, 16),
        _highlight("M84,170 Q88,134 128,128", 7, 0.6),
    ], 142)  # fmt: skip


def neutral_shampoo(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pH-neutral shampoo: a car in suds over a scale whose middle, the neutral green, is
    marked."""
    scale = ("#c8323a", "#e58a2e", "#f0c93a", "#4f9d58", "#3a9aa8", "#3a62a8", "#6a4a9a")
    return _flask(paint, fill, [
        _path(box(132, 152, 180, 116), _tint(WATER, 0.72), LW_DETAIL),
        *car(146, 200, 1.26, _tint(printed(fill), 0.1)),
        *bubbles(((158, 206, 9), (176, 192, 12), (196, 184, 10), (214, 178, 13), (236, 184, 10), (254, 196, 12), (276, 212, 10), (292, 222, 7), (188, 172, 7), (258, 176, 8), (150, 224, 7)), FOAM),
        *(_path(box(145 + 22 * i, 290, 22, 20), c, 1) for i, c in enumerate(scale)),
        _path("M222,288 L214,275 L230,275 Z", INK, 1),
        _path(box(210, 288, 24, 24), "none", 3),
    ], label)  # fmt: skip


def wash_and_wax(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wash-and-wax shampoo: a shining car over the leaf of the carnauba palm its wax is from."""
    fronds = "".join(
        f'<path d="M222,336 Q{222 + dx * 0.4:g},{306 - abs(dx) * 0.05:g} {222 + dx},{278 + abs(dx) * 0.42:g} Q{222 + dx * 0.75:g},{318 + abs(dx) * 0.05:g} 222,336 Z" fill="{LEAF if dx < 0 else _shade(LEAF, 0.2)}" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
        for dx in (-74, 74, -54, 54, -32, 32, -11, 11)
    )
    return _flask(paint, fill, [
        _path(box(132, 152, 180, 116), "#f6e2a2", LW_DETAIL),
        _path("M222,252 L132,170 L132,206 Z M222,252 L168,152 L200,152 Z M222,252 L238,152 L270,152 Z M222,252 L312,164 L312,200 Z", "#fbf3d6", 0.6, stroke="#e6c968"),
        *car(146, 196, 1.26, _tint(printed(fill), 0.1)),
        gleam(182, 204, 15),
        gleam(278, 212, 20),
        gleam(232, 184, 10),
        fronds,
    ], label)  # fmt: skip


def ceramic_shampoo(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A ceramic shampoo: a car behind a shell of hexagons, with the water beading off it."""

    def cell(x: float, y: float) -> str:
        points = ((0, -15), (12.7, -7.5), (12.7, 7.5), (0, 15), (-12.7, 7.5), (-12.7, -7.5))
        return "M" + " L".join(f"{x + dx:g},{y + dy:g}" for dx, dy in points) + " Z"

    cells = [(145.5 + 25.5 * i, 169) for i in range(7)] + [
        (158.2 + 25.5 * i, 191.5) for i in range(6)
    ]
    beads = (
        (152, 300, 9),
        (176, 316, 7),
        (196, 296, 11),
        (222, 312, 8),
        (246, 296, 10),
        (270, 314, 8),
        (292, 298, 9),
    )
    return _flask(paint, fill, [
        _path(box(132, 152, 180, 124), NIGHT, LW_DETAIL),
        *(_path(cell(x, y), _tint(WATER, 0.05 + 0.1 * (i % 4)), 1.4, ' fill-opacity=".75"', "#ffffff") for i, (x, y) in enumerate(cells)),
        *car(146, 206, 1.26, _tint(printed(fill), 0.25)),
        gleam(276, 216, 16),
        # beads of water standing on the paint
        _path(box(132, 276, 180, 64), _tint(fill.base, 0.25), LW_DETAIL),
        *(part for x, y, r in beads for part in (
            f'<ellipse cx="{x}" cy="{y + r * 0.7:g}" rx="{r}" ry="{r * 0.3:g}" fill="#000000" fill-opacity=".3"/>',
            *bubbles(((x, y, r),), _tint(WATER, 0.55)),
        )),
    ], label)  # fmt: skip


def snow_foam(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Snow foam for a foam lance: a canister with its handle over the shoulder, and a car under a
    thick white coat."""
    shell = "M92,92 L142,92 L146,82 L262,60 Q318,58 322,104 L322,336 Q322,360 298,360 L102,360 Q78,360 78,336 L78,132 Q78,112 92,104 Z"
    # drawn the other way round, so the handle's opening is a hole
    hole = "M170,106 Q158,110 162,122 Q166,130 178,130 L268,130 Q286,128 284,108 Q280,92 262,92 Z"
    coat = "M128,266 Q112,248 132,236 Q136,218 158,218 Q166,196 190,200 Q206,182 228,196 Q252,190 258,212 Q282,212 284,232 Q304,238 292,258 Q296,272 282,274 Q276,288 266,274 Q256,276 252,270 L176,270 Q172,286 162,274 Q150,284 146,272 Q134,276 128,266 Z"
    return _stand([
        *molded(f"{shell} {hole}", paint),
        *screw_cap(118, 98, 34, 58, fill.accent),
        _highlight("M160,90 L262,71 Q304,70 311,104", 5, 0.5),
        _line("M80,142 L320,142 M80,350 L320,350", 1.8, ' stroke-opacity=".35"'),
        *sticker("M92,156 L308,156 L308,336 L92,336 Z", fill, NIGHT),
        _path("M92,306 L308,306 L308,336 L92,336 Z", _tint(fill.base, 0.25), LW_DETAIL),
        *car(130, 226, 1.32, _tint(fill.base, 0.35)),
        _path(coat, FOAM, 2),
        _dim("M136,262 Q170,250 204,262 Q246,250 284,262 Q280,284 266,274 Q256,276 252,270 L176,270 Q172,286 162,274 Q150,284 146,272 Z", 0.12),
        *bubbles(((150, 236, 11), (174, 222, 13), (206, 212, 14), (236, 216, 12), (262, 232, 11), (190, 244, 9), (222, 240, 10)), "#ffffff"),
        # foam falling onto the car, and dripping off it
        *(disk(x, y, r, "#ffffff", 1) for x, y, r in ((118, 178, 5), (146, 190, 7), (176, 176, 5), (206, 172, 7), (238, 180, 5), (266, 188, 7), (290, 174, 5), (292, 206, 5), (112, 210, 6))),
        *_panel_word(100, 310, 200, 22, label, 18),
        _highlight("M88,150 L88,340", 5, 0.5),
    ], 138)  # fmt: skip


# --------------------------------------------------------------------------
# Wax
# --------------------------------------------------------------------------


def liquid_wax(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Liquid car wax: a glossy bottle broad at the shoulder, and on its steel label the nose of a
    car polished until the sky shows in it."""
    body = outline(200, (52, 90), (((56, 108), (90, 114)), ((130, 124), (128, 172)), ((122, 276), (108, 344)), ((104, 360), (88, 360))))  # fmt: skip
    ink = printed(fill)
    hood = "M112,250 Q118,206 168,194 Q200,188 232,194 Q282,206 288,250 L284,286 Q200,300 116,286 Z"
    return _stand([
        *molded(body, paint),
        *flip_cap(200, 94, 56, 62, fill.accent),
        *sticker("M84,162 Q200,174 316,162 Q312,254 296,326 Q200,338 104,326 Q88,254 84,162 Z", fill, STEEL),
        _lit("M138,170 L176,172 L134,330 L106,326 L100,310 Z", 0.45),
        # the nose of a car from in front: hood, screen, lamps and grille
        *lit("M146,198 Q158,178 200,178 Q242,178 254,198 Q200,186 146,198 Z", _tint(WATER, 0.4), "head-light", 2),
        *lit(hood, ink, "head-light", 2.4),
        _lit("M134,236 Q142,208 176,200 L190,199 Q160,218 154,246 Z", 0.75),
        _lit("M204,198 L220,199 Q200,220 198,248 L184,248 Q184,218 204,198 Z", 0.5),
        *(_path(f"M{x},250 Q{x + 14},242 {x + 30},252 L{x + 28},264 Q{x + 12},264 {x},260 Z", "#fff8d8", 1.6) for x in (120, 250)),
        *lit("M164,258 L236,258 L230,280 L170,280 Z", NIGHT, "head-light", 1.4),
        _line("M168,265 L232,265 M169,272 L231,272", 1.2, "", STEEL),
        gleam(160, 214, 19),
        gleam(250, 218, 14),
        *(drop(x, y, 4.5) for x, y in ((128, 304), (272, 304))),
        _line("M142,310 Q200,318 258,310", 5, "", ink),
        *_panel_word(130, 302, 140, 22, label, 16),
        _highlight("M84,170 Q82,136 118,128", 8, 0.7),
        _highlight("M80,196 Q84,280 98,338", 4, 0.55),
    ])  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "cutting compound": cutting_compound,
    "scratch kit": scratch_kit,
    "headlight polish": headlight_polish,
    "neutral shampoo": neutral_shampoo,
    "wash and wax": wash_and_wax,
    "ceramic shampoo": ceramic_shampoo,
    "snow foam": snow_foam,
    "liquid wax": liquid_wax,
}
