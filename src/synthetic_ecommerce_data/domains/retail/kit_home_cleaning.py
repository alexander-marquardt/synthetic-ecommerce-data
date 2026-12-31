"""Household cleaners and air fresheners, each in the pack it is sold in (gen#1196).

All of them are the ``bottle`` shape of :mod:`kit_packs`; :mod:`household_car_looks` gives each
product the look named here. The record's base color is the bottle, or the liquid in a clear one,
and its accent the closure. What a label shows is what the product cleans.

==================  =======================================  ===============================
look                the pack                                 on its label
==================  =======================================  ===============================
wall plug-in        a wall unit, its refill bottle in it     a blossom
aerosol             a steel can beside its cap               a blossom in the spray
room mist           a clear bottle, a fine-mist pump         a cut bergamot
bath spray          a waisted trigger bottle, a foam nozzle  a bath under a shower
limescale gel       a bottle with a bent neck                a tap with a drip of gel
kitchen spray       a square-shouldered trigger bottle       a pan and a wiped arc
worktop spray       a clear round trigger bottle             cut lemons
stain spray         a flat trigger bottle                    a spilled glass of red wine
glass refill        a square bottle, a screw cap             a window, a recycling loop
window concentrate  a stout bottle under a measuring cap     a bucket and squeegee
soap pump           a clear bottle, a lotion pump            a pomegranate
rinse aid           a tapered bottle, a flip cap             a clear glass
floor cleaner       a handled bottle, a measuring cap        a mopped, tiled floor
==================  =======================================  ===============================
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
    STEEL,
    WATER,
    box,
    bubbles,
    disk,
    drop,
    flip_cap,
    gleam,
    lit,
    molded,
    outline,
    printed,
    screw_cap,
    slice_of,
    sticker,
    trigger,
)

WINE = "#8e1f3a"


def _stand(parts: list[str], cx: float = 200, reach: float = 130) -> list[str]:
    return [f"<defs>{LIGHTS}</defs>", _shadow(cx, 358, reach), *parts]


def _blossom(cx: float, cy: float, k: float, petal: str, heart: str) -> list[str]:
    """A five-petaled blossom, its petals notched like a cherry's, ``k`` times 40 across."""
    one = "M0,-3 Q-11,-8 -9,-17 Q-6,-21 0,-17 Q6,-21 9,-17 Q11,-8 0,-3 Z"
    return [
        f'<g transform="translate({cx:g} {cy:g}) scale({k:g})">',
        *(
            f'<path d="{one}" transform="rotate({a})" fill="{petal}" stroke="{INK}" stroke-width="1"/>'
            for a in range(0, 360, 72)
        ),
        disk(0, 0, 4, heart, 0.8),
        "</g>",
    ]


# --------------------------------------------------------------------------
# Air fresheners
# --------------------------------------------------------------------------


def wall_plug_in(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A plug-in diffuser: the wall unit in the accent with its vents, dial and plug pins, and the
    refill bottle of scented oil hanging in it on its wick."""
    unit = outline(190, (70, 30), (((116, 30), (120, 84)), ((122, 160),), ((120, 214), (84, 218))))
    flask = outline(190, (40, 208), (((44, 226), (76, 232)), ((86, 240), (86, 262)), ((86, 336),), ((86, 358), (66, 358))))  # fmt: skip
    oil = outline(190, (72, 262), (((74, 330),), ((74, 346), (60, 346))))
    vents = " ".join(f"M{x},52 L{x},84" for x in range(136, 250, 12))
    return _stand([
        *lit(box(304, 92, 40, 15), STEEL, "head-light", 2),
        *lit(box(304, 142, 40, 15), STEEL, "head-light", 2),
        _path(flask, "#e6eef0", LW),
        _path(oil, paint, 1.2, ' class="bottle"', _shade(fill.base, 0.4)),
        _path("M184,214 L196,214 L196,340 L184,340 Z", "#f3ead2", 1.2),
        f'<ellipse cx="190" cy="262" rx="72" ry="5" fill="{_tint(fill.base, 0.45)}"/>',
        f'<path d="{flask}" fill="url(#side-light)"/>',
        _highlight("M118,262 L118,330", 6, 0.75),
        *lit(unit, fill.accent, width=LW),
        _dim("M296,60 Q308,80 311,160 Q310,206 290,214 Q300,150 296,60 Z", 0.14),
        _line(vents, 5, ' stroke-opacity=".7"', _shade(fill.accent, 0.45)),
        *_blossom(142, 134, 1.25, _tint(fill.base, 0.1), fill.third),
        *_blossom(110, 168, 0.7, _tint(fill.base, 0.35), fill.third),
        disk(236, 134, 21, _shade(fill.accent, 0.12), 2),
        _path("M231,117 L241,117 L241,142 L231,142 Z", _tint(fill.base, 0.2), 1.2),
        *_panel_word(110, 172, 164, 34, label, 26),
        _highlight("M82,72 Q86,44 118,41 L232,41", 5, 0.7),
    ])  # fmt: skip


def aerosol(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An aerosol can with its spray button showing, and beside it the cap it is sold under."""
    ink, x0, x1 = printed(fill), 52, 222
    can = f"M{x0},90 Q137,100 {x1},90 L{x1},344 Q137,362 {x0},344 Z"
    dome = f"M{x0},90 Q{x0 + 6},58 104,54 L170,54 Q{x1 - 6},58 {x1},90 Q137,100 {x0},90 Z"
    cap = "M238,262 Q240,240 262,238 L328,238 Q350,240 352,262 L354,346 Q296,360 236,346 Z"
    return _stand([
        *molded(can, paint),
        *lit(dome, STEEL, width=LW),
        _line(f"M{x0 + 2},86 Q137,97 {x1 - 2},86", 4, "", _shade(STEEL, 0.25)),
        *lit("M112,54 L114,42 L160,42 L162,54 Z", _shade(STEEL, 0.15), width=2),
        *lit("M121,43 L121,33 Q122,28 130,28 L147,28 Q153,29 153,35 L153,43 Z", "#f4f4f2", width=2),
        disk(148, 36, 2.6, INK, 0.5),
        *sticker(f"M{x0},122 Q137,134 {x1},122 L{x1},320 Q137,337 {x0},320 Z", fill),
        _path(f"M{x0},122 Q137,134 {x1},122 L{x1},138 Q137,150 {x0},138 Z M{x0},306 Q137,322 {x1},306 L{x1},320 Q137,337 {x0},320 Z", ink, LW_DETAIL),
        _path("M66,178 Q104,150 140,172 Q176,192 212,160 L212,232 Q176,252 140,236 Q100,220 66,244 Z", _tint(fill.base, 0.72), 1),
        *_blossom(134, 204, 1.7, "#fff7ec", "#e8a13a"),
        *_blossom(82, 176, 0.8, "#fff7ec", "#e8a13a"),
        *_blossom(192, 232, 0.8, "#fff7ec", "#e8a13a"),
        *_panel_word(60, 254, 154, 46, label, 32),
        _highlight(f"M{x0 + 13},104 L{x0 + 13},330", 5, 0.6),
        *lit(cap, fill.accent, width=LW),
        _line("M242,268 Q296,282 350,268", 1.6, ' stroke-opacity=".6"', _tint(fill.accent, 0.4)),
        _highlight("M250,278 L250,336 M264,247 L322,247", 5, 0.4),
    ])  # fmt: skip


def room_mist(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A room spray: a clear bottle of scented water under a fine-mist pump."""
    body = outline(200, (30, 104), (((30, 116),), ((34, 124), (80, 125)), ((124, 130), (124, 172)), ((124, 340),), ((124, 360), (102, 360))))  # fmt: skip
    ink = printed(fill)
    return _stand([
        _line("M200,112 L206,350", 6, ' stroke-opacity=".5"'),
        *molded(body, paint),
        _lit("M170,106 L170,116 Q166,124 120,125 Q84,130 78,158 Q200,170 322,158 Q316,130 280,125 Q234,124 230,116 L230,106 Z", 0.62),
        _line("M78,158 Q200,170 322,158", 2, ' stroke-opacity=".45"'),
        *lit(outline(200, (38, 84), (((40, 108),),)), _shade(fill.accent, 0.1), width=2),
        *lit("M174,86 L176,48 Q178,32 194,31 L212,31 Q226,32 227,48 L229,86 Z", fill.accent, width=LW),
        *lit("M225,46 L238,48 L238,64 L226,64 Z", STEEL, "head-light", 1.4),
        _highlight("M184,80 L186,50 Q188,41 198,40", 4, 0.5),
        *sticker("M100,186 Q200,194 300,186 L300,338 Q200,346 100,338 Z", fill),
        _path("M130,232 Q104,226 112,204 Q138,204 146,226 Z M270,232 Q296,226 288,204 Q262,204 254,226 Z", LEAF, LW_DETAIL),
        *slice_of(200, 238, 40, "#b7c23a", "#dfe07a"),
        *slice_of(254, 258, 20, "#b7c23a", "#dfe07a"),
        gleam(140, 262, 10, _tint(ink, 0.2)),
        *_panel_word(108, 290, 184, 44, label, 30),
        _highlight("M88,186 L88,332 M92,158 Q97,138 126,134", 5, 0.65),
    ])  # fmt: skip


# --------------------------------------------------------------------------
# Bathroom and kitchen
# --------------------------------------------------------------------------


def bath_spray(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Bathroom cleaner: a trigger bottle waisted for the hand, with a foam nozzle."""
    body = outline(200, (34, 130), (((34, 142),), ((84, 146), (102, 176)), ((112, 196), (102, 220)), ((118, 242), (118, 270)), ((118, 340),), ((118, 360), (98, 360))))  # fmt: skip
    ink = printed(fill)
    tiles = "M102,250 L298,250 M102,230 L298,230 M130,212 L130,250 M165,210 L165,250 M235,210 L235,250 M270,212 L270,250"
    return _stand([
        *molded(body, paint),
        _dim("M98,220 Q200,232 302,220 Q200,210 98,220 Z", 0.16),
        *sticker("M112,206 Q200,196 288,206 Q300,236 304,262 L304,340 Q200,348 96,340 L96,262 Q100,236 112,206 Z", fill),
        _line(tiles, 1.1, ' stroke-opacity=".5"', ink),
        # the bath, its suds and the shower over it
        *lit("M118,244 L282,244 Q280,272 258,274 L142,274 Q120,272 118,244 Z", "#f4f8fa", "head-light", 2),
        _line("M264,242 L264,216 Q264,207 254,207 L236,207", 4, "", _shade(STEEL, 0.25)),
        *lit("M218,218 Q220,206 234,206 Q248,206 250,218 Z", STEEL, "head-light", 1.4),
        *(drop(x, y, 2.8) for x, y in ((224, 228), (234, 231), (244, 228))),
        *bubbles(((134, 240, 9), (150, 235, 11), (168, 238, 10), (184, 240, 7), (142, 225, 6), (204, 241, 6))),
        *_panel_word(104, 278, 192, 62, label, 34),
        _highlight("M96,268 L95,332 M106,186 Q112,164 142,157", 6, 0.55),
        *trigger(fill.accent, foam=True),
    ])  # fmt: skip


def limescale_gel(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A clinging gel in a bottle whose neck bends, to squirt it under a rim or on a tap."""
    body = "M94,360 Q68,360 68,336 L72,204 Q78,156 136,138 Q176,124 190,92 L252,112 Q250,132 278,146 Q326,170 330,224 L332,336 Q332,360 306,360 Z"
    cap = "M182,95 L202,42 Q206,31 217,34 L262,50 Q272,55 269,65 L253,119 Z"
    gel = _tint(fill.base, 0.12)
    return _stand([
        *molded(body, paint),
        *lit(cap, fill.accent, width=LW),
        _line("M191,78 L258,101", 1.8, "", _tint(fill.accent, 0.35)),
        _highlight("M200,80 L213,46", 5, 0.5),
        *sticker("M88,206 Q200,190 312,206 L315,340 Q200,350 85,340 Z", fill),
        *lit("M122,236 L176,236 L176,224 L160,224 L160,214 L212,214 L212,224 L196,224 L196,236 L218,236 Q250,236 250,268 L250,274 L226,274 L226,268 Q226,260 216,260 L122,260 Z", STEEL, "head-light", 2),
        _highlight("M128,242 L216,242 Q238,243 243,260", 3, 0.8),
        # the gel clings to the spout and hangs from it
        _path("M190,234 L218,234 Q252,234 253,262 L253,276 Q252,296 244,297 Q236,296 236,284 Q233,280 230,286 Q225,288 224,274 L224,268 Q222,254 206,256 Q194,254 190,234 Z", gel, LW_DETAIL),
        _highlight("M206,241 Q236,240 243,262", 3, 0.7),
        gleam(276, 236, 12, _tint(WATER, 0.2)),
        gleam(124, 284, 9, _tint(WATER, 0.2)),
        *_panel_word(104, 294, 192, 44, label, 38),
        _highlight("M82,200 Q88,170 134,154 M80,222 L77,332", 6, 0.6),
    ])  # fmt: skip


def kitchen_spray(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Multi-surface kitchen cleaner: a square-shouldered trigger bottle, and a pan with an arc
    wiped through its grease."""
    body = outline(200, (34, 130), (((34, 144),), ((88, 150),), ((114, 154), (114, 182)), ((114, 336),), ((104, 360),)))  # fmt: skip
    ink = printed(fill)
    return _stand([
        *molded(body, paint),
        _line("M94,178 L306,178", 1.6, ' stroke-opacity=".4"'),
        *sticker("M98,190 L302,190 L302,342 L98,342 Z", fill),
        _path("M98,190 L302,190 L302,202 L98,202 Z", ink, LW_DETAIL),
        # a frying pan from above: one side greasy, the other wiped clean
        *lit("M206,232 L284,214 Q295,214 295,223 Q295,231 287,232 L210,250 Z", "#3a3f45", "head-light", 1.4),
        disk(178, 242, 35, "#4c5259", 2),
        disk(178, 242, 28, "#d9b24a", 1),
        _path("M178,214 A28,28 0 0 1 194,265 Q168,248 158,222 Q166,214 178,214 Z", "#737b84", 1),
        _highlight("M176,220 Q196,230 197,254", 3.5, 0.8),
        gleam(192, 226, 9),
        gleam(124, 222, 10, _tint(ink, 0.2)),
        *_panel_word(104, 278, 192, 62, label, 34),
        _highlight("M97,192 L97,334 M98,172 Q100,160 114,158 L150,156", 5, 0.6),
        *trigger(fill.accent),
    ])  # fmt: skip


def worktop_spray(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A lemon surface spray: a clear round bottle, and cut lemons on its label."""
    body = outline(200, (34, 130), (((34, 150), (66, 162)), ((116, 184), (116, 250)), ((116, 336),), ((116, 360), (92, 360))))  # fmt: skip
    return _stand([
        *molded(body, paint),
        _lit("M167,132 Q166,150 136,162 Q108,174 97,198 Q200,208 303,198 Q292,174 264,162 Q234,150 233,132 Z", 0.62),
        _line("M203,136 L206,200", 5, ' stroke-opacity=".3"'),
        _line("M97,198 Q200,208 303,198", 2, ' stroke-opacity=".45"'),
        *sticker("M200,210 Q304,210 304,278 Q304,346 200,346 Q96,346 96,278 Q96,210 200,210 Z", fill),
        _path("M150,238 Q120,236 118,212 Q148,206 162,226 Z M262,322 Q292,324 294,300 Q268,292 250,308 Z", LEAF, LW_DETAIL),
        # a whole lemon behind two cut ones
        *lit("M232,232 Q252,212 274,228 Q286,230 284,240 Q288,266 262,274 Q240,278 230,262 Q222,244 232,232 Z", "#f6d32d", "head-light"),
        *slice_of(172, 270, 44, "#f0c419", "#fbe36a"),
        *slice_of(238, 294, 32, "#f0c419", "#fbe36a"),
        gleam(140, 232, 11, _tint(WATER, 0.1)),
        gleam(204, 226, 8, _tint(WATER, 0.1)),
        *_panel_word(118, 316, 164, 28, label, 20),
        _highlight("M94,250 Q97,222 106,208", 5, 0.65),
        *trigger(fill.accent),
    ])  # fmt: skip


def stain_spray(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A red-wine stain remover for carpets: a flat trigger bottle, and a spilled glass."""
    body = outline(200, (34, 130), (((36, 146), (92, 156)), ((122, 164), (120, 194)), ((108, 340),), ((106, 360), (88, 360))))  # fmt: skip
    return _stand([
        *molded(body, paint),
        *sticker("M94,184 Q200,194 306,184 L297,338 Q200,346 103,338 Z", fill),
        # the carpet's pile, the spill on it and the clean patch the spray leaves
        _path("M99,284 Q200,292 301,284 L297,338 Q200,346 103,338 Z", "#d8c7ab", LW_DETAIL),
        _line(" ".join(f"M{x},{y} l3,-7" for y in (300, 316, 332) for x in range(112, 290, 13)), 1.3, ' stroke-opacity=".5"', "#8a7350"),
        _path("M150,292 Q190,280 236,290 Q276,296 262,314 Q240,332 196,324 Q150,330 136,312 Q132,298 150,292 Z", WINE, LW_DETAIL),
        _path("M206,288 Q240,284 262,296 Q268,308 250,318 Q222,328 204,316 Q194,300 206,288 Z", "#efe4d0", 1),
        gleam(234, 302, 12, "#ffffff"),
        # the glass on its side
        '<g transform="rotate(-24 160 250)">',
        _path("M122,216 Q166,206 196,222 Q208,238 196,254 Q166,270 122,260 Q132,238 122,216 Z", "#eaf3f6", 2),
        _path("M126,244 Q160,250 202,240 Q200,252 184,258 Q152,266 123,260 Q127,252 126,244 Z", WINE, 1),
        _line("M203,238 L252,238 M252,218 L252,258", 4.5, "", _shade(STEEL, 0.25)),
        _highlight("M134,222 Q162,216 184,224", 3, 0.95),
        "</g>",
        *_panel_word(110, 196, 180, 26, label, 20),
        _highlight("M92,190 Q92,170 110,166 L144,158", 6, 0.55),
        *trigger(fill.accent),
    ])  # fmt: skip


# --------------------------------------------------------------------------
# Bottles that pour
# --------------------------------------------------------------------------


def glass_refill(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A refill of glass cleaner: a square bottle of recycled plastic under a plain screw cap, with
    a window and the loop of arrows on its label."""
    body = outline(200, (32, 78), (((32, 88),), ((36, 104), (94, 110)), ((118, 116), (118, 144)), ((118, 342),), ((118, 360), (100, 360))))  # fmt: skip
    ink = printed(fill)
    arrow = "M-5,-22 L7,-22 L14,-10 L19,-13 L15,3 L-1,0 L5,-4 L0,-13 L-8,-13 Z"
    return _stand([
        *molded(body, paint),
        _lit("M169,80 L169,88 Q164,104 106,110 Q84,116 83,136 Q200,144 317,136 Q316,116 294,110 Q236,104 231,88 L231,80 Z", 0.6),
        _line("M83,136 Q200,144 317,136", 2, ' stroke-opacity=".45"'),
        *screw_cap(200, 82, 42, 50, fill.accent),
        *sticker("M100,160 L300,160 L300,340 L100,340 Z", fill),
        *lit(box(122, 176, 92, 96), _tint(WATER, 0.5), "head-light", 2),
        _lit("M126,268 Q146,204 210,182 L210,214 Q170,226 152,268 Z", 0.8),
        _line("M168,176 L168,272 M122,224 L214,224", 3, "", ink),
        gleam(206, 184, 13),
        '<g transform="translate(254 226) scale(1.15)">',
        *(_path(arrow, LEAF, 1, f' transform="rotate({a})"') for a in (0, 120, 240)),
        "</g>",
        *_panel_word(110, 280, 180, 54, label, 40),
        _highlight("M91,150 L91,336", 5, 0.7),
        _highlight("M309,170 L309,330", 2.5, 0.4),
    ])  # fmt: skip


def window_concentrate(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A window-cleaning concentrate: a stout bottle under the cap its dose is measured in, and a
    bucket with a squeegee on its label."""
    body = outline(200, (48, 116), (((50, 134), (88, 140)), ((122, 148), (122, 190)), ((122, 336),), ((122, 360), (100, 360))))  # fmt: skip
    ink = printed(fill)
    return _stand([
        *molded(body, paint),
        *lit(outline(200, (56, 32), (((64, 32), (64, 42)), ((62, 118),))), fill.accent, width=LW),
        # the dose lines of the measuring cap
        _line("M210,58 L250,58 M222,74 L250,74 M210,90 L250,90", 2.4, "", _tint(fill.accent, 0.6)),
        _highlight("M148,46 L150,108", 6, 0.45),
        *sticker("M94,176 Q200,186 306,176 L306,338 Q200,348 94,338 Z", fill),
        # the squeegee and what it has wiped, then the bucket
        _path("M220,196 L288,196 L288,264 L220,264 Z", _tint(WATER, 0.6), LW_DETAIL),
        _path("M232,196 L274,196 L274,238 L232,238 Z", "#ffffff", 0.8),
        *lit("M226,236 L280,236 L280,244 L226,244 Z M249,244 L257,244 L257,284 L249,284 Z", "#3a3f45", "head-light", 1.4),
        _line("M130,222 Q160,176 190,222", 3),
        *lit("M124,222 L196,222 L186,282 L134,282 Z", ink, "side-light", 2),
        f'<ellipse cx="160" cy="222" rx="36" ry="7" fill="{_tint(WATER, 0.3)}" stroke="{INK}" stroke-width="1.6"/>',
        *bubbles(((144, 216, 7), (158, 212, 9), (174, 216, 7))),
        gleam(262, 214, 11),
        *_panel_word(100, 290, 200, 44, label, 30),
        _highlight("M90,196 L90,330 M92,178 Q96,158 128,152", 5, 0.6),
    ])  # fmt: skip


def soap_pump(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Dish soap that stands by the sink: a clear bottle under a lotion pump, a pomegranate on its
    label."""
    body = outline(200, (36, 118), (((36, 130),), ((40, 140), (92, 142)), ((122, 146), (122, 182)), ((122, 338),), ((122, 360), (100, 360))))  # fmt: skip
    seeds = (
        (-12, -8),
        (0, -13),
        (12, -8),
        (-16, 4),
        (-5, -1),
        (6, 0),
        (16, 5),
        (-10, 14),
        (2, 12),
        (12, 16),
    )
    return _stand([
        _line("M200,120 L206,350", 7, ' stroke-opacity=".5"'),
        *molded(body, paint),
        _lit("M165,120 L165,130 Q160,140 108,142 Q80,146 79,170 Q200,182 321,170 Q320,146 292,142 Q240,140 235,130 L235,120 Z", 0.6),
        _line("M79,170 Q200,182 321,170", 2, ' stroke-opacity=".45"'),
        *lit(box(190, 62, 20, 34), STEEL, width=1.6),
        # the pump: its collar, and the head with the spout to one side
        *lit(outline(200, (24, 86), (((42, 88), (44, 100)), ((46, 124),))), fill.accent, width=LW),
        *lit("M166,66 L168,42 Q169,33 180,32 L238,32 Q282,33 296,56 L298,72 L282,74 Q276,58 250,57 L234,57 L234,66 Z", fill.accent, "head-light", LW),
        _highlight("M178,42 L238,41 Q270,42 284,58", 4, 0.5),
        _highlight("M164,96 L163,118", 4, 0.45),
        *sticker("M100,196 Q200,206 300,196 L300,338 Q200,348 100,338 Z", fill),
        # a pomegranate, cut open
        _path("M186,214 L190,200 L198,208 L204,198 L210,208 L218,202 L218,216 Z", _shade("#c43a4e", 0.15), LW_DETAIL),
        *lit("M200,212 Q246,212 246,252 Q246,290 200,290 Q154,290 154,252 Q154,212 200,212 Z", "#c43a4e", "side-light", 2),
        _path("M200,224 Q232,226 230,252 Q226,282 200,282 Q174,282 170,252 Q168,226 200,224 Z", "#fbe9d8", 1.2),
        *(disk(200 + x * 1.35, 251 + y * 1.35, 6.4, "#a3152f", 0.8) for x, y in seeds),
        _path("M250,284 Q252,262 282,256 Q284,282 250,284 Z", LEAF, LW_DETAIL),
        *bubbles(((122, 226, 9), (136, 212, 6), (124, 246, 6), (278, 228, 8), (268, 214, 5))),
        *_panel_word(108, 292, 184, 46, label, 36),
        _highlight("M90,184 L90,332", 6, 0.6),
    ])  # fmt: skip


def rinse_aid(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Dishwasher rinse aid: a bottle tapering to its flip cap, and a clear, dry glass."""
    body = outline(200, (44, 88), (((50, 116), (86, 142)), ((118, 168), (118, 214)), ((118, 336),), ((118, 360), (96, 360))))  # fmt: skip
    return _stand([
        *molded(body, paint),
        *flip_cap(200, 92, 46, 60, fill.accent),
        *sticker("M96,196 Q200,206 304,196 L304,338 Q200,348 96,338 Z", fill),
        _path("M96,196 Q200,206 304,196 L304,212 Q200,222 96,212 Z", printed(fill), LW_DETAIL),
        # a plate behind a wine glass
        disk(238, 270, 46, "#f2f6f8", 2),
        disk(238, 270, 31, "#ffffff", 1.2),
        _path("M134,226 L196,226 Q200,276 165,282 Q130,276 134,226 Z", _tint(WATER, 0.72), 2),
        _line("M165,282 L165,322", 5, "", _shade(WATER, 0.35)),
        f'<ellipse cx="165" cy="325" rx="25" ry="5.5" fill="{_tint(WATER, 0.6)}" stroke="{INK}" stroke-width="1.8"/>',
        _highlight("M143,236 Q142,260 152,270", 5, 0.95),
        gleam(196, 238, 17),
        gleam(258, 246, 12, _tint(WATER, 0.4)),
        *(drop(x, y, 5) for x, y in ((112, 252), (118, 284), (290, 316))),
        *_panel_word(108, 306, 184, 30, label, 22),
        _highlight("M93,214 Q92,180 118,158", 6, 0.6),
        _highlight("M92,226 L92,332", 4, 0.45),
    ])  # fmt: skip


def floor_cleaner(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Floor-cleaner concentrate: a bottle with a handle through it, under its measuring cap, and a
    mop on a tiled floor."""
    shell = "M118,88 L190,88 L190,100 Q194,110 220,110 L270,110 Q328,112 330,172 L332,336 Q332,360 308,360 L94,360 Q70,360 70,336 L72,176 Q74,124 118,110 Z"
    # drawn the other way round, so the handle's opening is a hole
    hole = "M246,142 Q234,144 238,162 L246,204 Q250,218 266,218 L276,218 Q288,216 287,202 L285,168 Q282,142 256,141 Z"
    ink = printed(fill)
    tiles = " ".join(f"M{200 + d * 0.62:g},304 L{200 + d:g},343" for d in range(-96, 97, 32))
    return _stand([
        *molded(f"{shell} {hole}", paint),
        _line("M230,134 Q222,146 227,164 L236,208 Q242,228 264,229 L280,229 Q300,226 298,200 L296,168", 1.8, ' stroke-opacity=".35"'),
        _highlight("M254,120 Q313,120 318,176 L319,226", 5, 0.45),
        *screw_cap(154, 92, 46, 60, fill.accent),
        *sticker("M86,238 Q200,246 316,238 L316,342 Q200,350 86,342 Z", fill),
        # the tiled floor, and the mop across it
        _path("M86,304 Q200,310 316,304 L316,342 Q200,350 86,342 Z", _tint(fill.base, 0.72), LW_DETAIL),
        _line(f"{tiles} M86,320 Q200,327 316,320", 1.3, ' stroke-opacity=".6"', ink),
        _line("M288,250 L268,312", 7),
        _line("M288,250 L268,312", 3.6, "", "#c98f4e"),
        *lit("M250,308 Q266,300 284,310 L298,334 Q264,344 230,336 Z", "#f3efe4", "head-light", 1.4),
        _line("M254,312 L242,334 M261,309 L254,337 M268,309 L267,338 M275,310 L280,337 M281,312 L291,334", 1.1, ' stroke-opacity=".5"'),
        gleam(134, 324, 12),
        gleam(196, 318, 8),
        *_panel_word(98, 243, 176, 60, label, 32),
        _highlight("M85,228 L86,182 Q88,142 118,128", 7, 0.6),
        _highlight("M99,226 L100,190", 3, 0.4),
    ])  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "wall plug-in": wall_plug_in,
    "aerosol": aerosol,
    "room mist": room_mist,
    "bath spray": bath_spray,
    "limescale gel": limescale_gel,
    "kitchen spray": kitchen_spray,
    "worktop spray": worktop_spray,
    "stain spray": stain_spray,
    "glass refill": glass_refill,
    "window concentrate": window_concentrate,
    "soap pump": soap_pump,
    "rinse aid": rinse_aid,
    "floor cleaner": floor_cleaner,
}
