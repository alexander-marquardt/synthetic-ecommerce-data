"""Costumes and dress-up for the retail drawing kit (gen#1450).

=================  =============================================  ============================
shape              draws                                          params
=================  =============================================  ============================
costume            a costume laid flat, by ``theme``: a robe, a   theme (:data:`THEMES`)
                   gown, a jumpsuit, a sheet, a round body or a
                   cape, with the parts that name the character
costume_mask       a mask seen from the front, by ``style``       style (:data:`MASKS`)
novelty_headband   a headband on its hang card, by ``style`` the  style (:data:`HEADBANDS`)
                   ears, horns or boppers it carries
fake_mustache      a mustache on its hang card, by ``style`` its  style (:data:`MUSTACHES`)
                   cut
=================  =============================================  ============================

Each param's values are the lower-cased attribute values of the spec rows. The main surface takes
the record's color; what a character is known by (bones, a pumpkin's face, a star) keeps its own.
Every part is lit and shaded, and shows the material its row states (:data:`STUFF`): the light and
the materials are :mod:`costume_light`'s (gen#1550).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.costume_light import (
    GOLD_PAINT,
    STEEL_PAINT,
    box,
    cast,
    disc,
    fold,
    gleam,
    hair,
    lit,
    raised,
    stroke,
    tube,
    tufts,
    wash,
    with_defs,
)
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _mirror,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_sports import _label

GOLD = "#e3b23c"
SILVER = "#b9bec6"
BONE = "#f7f3e8"
DARK = "#2d2d33"
LEAF = "#4f8a3a"
RED = "#c8312e"
CARD = "#efe6d2"


#: The material each theme and style is made of, as its spec row states it.
STUFF = {
    "witch": "polyester", "vampire": "satin", "skeleton": "polyester", "ghost": "polyester",
    "pumpkin": "felt", "pirate": "polyester", "wizard": "satin", "knight": "polyester",
    "superhero": "polyester", "princess": "satin", "dinosaur": "fleece", "astronaut": "polyester",
    "bee": "felt", "hooded cape": "velvet", "satin cape": "satin",
    "blank face": "paper pulp", "cat": "felt", "wolf": "foam", "skull": "plastic",
    "venetian": "satin", "robot": "plastic",
    "cat ears": "felt", "bunny ears": "faux fur", "devil horns": "satin", "unicorn": "felt",
    "reindeer antlers": "faux fur", "alien boppers": "plastic",
}  # fmt: skip


def _star_d(cx: float, cy: float, r: float) -> str:
    pts = [(cx + (r if i % 2 == 0 else r * 0.42) * math.sin(math.pi * i / 5),
            cy - (r if i % 2 == 0 else r * 0.42) * math.cos(math.pi * i / 5))
           for i in range(10)]  # fmt: skip
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _star(cx: float, cy: float, r: float, paint: str = GOLD_PAINT) -> list[str]:
    return raised(_star_d(cx, cy, r), paint, reach=2)


def _pair(d: str, paint: str, light: str = "face", stuff: str = "plastic", width: float = LW,
          reach: float = 0) -> list[str]:  # fmt: skip
    """A part and its mirror, each lit from the same side."""
    out: list[str] = []
    for side in (d, _mirror(d)):
        out += [*(cast(side, reach) if reach else ()), *lit(side, paint, light, stuff, width)]
    return out


def _folds(*lines: str, width: float = 10) -> list[str]:
    return [part for d in lines for part in fold(d, width)]


def _on(base: str) -> str:
    """A line color that shows on ``base``: light on a dark fabric, dark on a light one."""
    r, g, b = (int(base[i : i + 2], 16) for i in (1, 3, 5))
    return "#ffffff" if 0.3 * r + 0.59 * g + 0.11 * b < 110 else DARK


# -- costumes -----------------------------------------------------------------------------------


def _cloth(d: str, paint: str, stuff: str) -> list[str]:
    """A garment's outline in its cloth, on the shadow it throws on the ground."""
    return [*cast(d, 6), *lit(d, paint, "face", stuff), wash(d, "down")]


def _robe(paint: str, hem: str, stuff: str) -> list[str]:
    """A long robe with wide sleeves; ``hem`` closes the skirt from its right corner to its left."""
    d = ("M158,84 Q200,108 242,84 L292,104 L364,226 L312,262 L280,206 "
         f"L322,336 {hem} L120,206 L88,262 L36,226 L108,104 Z")  # fmt: skip
    return [
        *_cloth(d, paint, stuff),
        *_folds("M150,222 Q138,270 116,322", "M176,222 Q172,276 158,328", "M206,222 Q210,276 206,328",
                "M234,222 Q246,274 254,326", "M258,222 Q276,270 294,318"),
        *_folds("M112,124 Q104,170 72,226", "M288,124 Q300,176 332,228", "M124,130 L124,196",
                "M280,130 L278,196", width=8),
        *_folds("M150,104 Q156,140 146,186", "M250,104 Q246,140 256,186", width=7),
    ]  # fmt: skip


def _suit(paint: str, stuff: str) -> list[str]:
    """A one-piece jumpsuit with straight arms and legs."""
    d = ("M154,66 Q200,92 246,66 L300,86 L371,208 L312,243 L282,184 L306,348 L208,348 L200,254 "
         "L192,348 L94,348 L118,184 L88,243 L29,208 L100,86 Z")  # fmt: skip
    return [
        *_cloth(d, paint, stuff),
        # each limb turns away from the light at its right
        *(stroke(line, "#000000", 14, 0.12) for line in
          ("M186,262 L182,338", "M280,200 L296,338", "M296,96 L358,206", "M112,176 L84,230")),
        *(stroke(line, "#ffffff", 9, 0.2) for line in
          ("M126,204 L108,338", "M218,264 L222,338", "M96,104 L44,204", "M288,192 L314,232")),
        *_folds("M118,186 Q128,166 124,140", "M282,186 Q272,166 276,140", "M200,252 Q176,240 150,244",
                "M202,252 Q226,240 252,244", width=8),
        *_folds("M108,292 Q132,300 150,292", "M288,292 Q266,302 246,294", "M66,164 Q80,176 96,176",
                "M334,164 Q320,178 304,176", width=6),
    ]  # fmt: skip


def _belt(y: float, x0: float, x1: float, color: str) -> list[str]:
    buckle = "M186,{0} L214,{0} L214,{1} L186,{1} Z M193,{2} L193,{3} L207,{3} L207,{2} Z"
    return [
        *raised(box(x0, y, x1 - x0, 18, 3), color, "roll"),
        stroke(f"M{x0 + 6},{y + 4} L{x1 - 6},{y + 4} M{x0 + 6},{y + 14} L{x1 - 6},{y + 14}",
               _tint(color, 0.45), 1, 0.8, ' stroke-dasharray="4 3"'),
        *raised(buckle.format(y - 3, y + 21, y + 4, y + 14), GOLD_PAINT, reach=2),
    ]  # fmt: skip


def _witch(paint: str, base: str, stuff: str) -> list[str]:
    hem = "L296,350 L274,332 L248,352 L224,334 L200,352 L176,334 L152,352 L126,332 L104,350 L78,336"
    crown = "M156,76 Q176,56 186,30 Q214,24 226,40 L212,42 Q222,60 244,76 Z"
    laces = "M186,112 L214,132 M214,112 L186,132 M186,140 L214,160 M214,140 L186,160"
    return [
        *_robe(paint, hem, stuff), *_belt(196, 122, 278, _shade(base, 0.5)),
        *tube(laces, "#ece6d8" if _on(base) == "#ffffff" else DARK, 4),
        *raised(disc(200, 78, 82, 13), paint, "face", stuff, LW, 5),
        *lit(crown, paint, "face", stuff), *_folds("M190,44 Q200,52 212,46", "M184,56 Q196,64 214,60", width=5),
        *raised(box(163, 62, 74, 11, 2), "#7b4fa0", "roll", "satin", reach=2),
    ]  # fmt: skip


def _wizard(paint: str, base: str, stuff: str) -> list[str]:
    stars = ((160, 142, 14), (238, 168, 12), (142, 280, 15), (206, 262, 12), (258, 296, 16),
             (72, 220, 10), (328, 220, 10))  # fmt: skip
    return [
        *_robe(paint, "Q200,360 78,336", stuff), *_belt(200, 122, 278, _shade(base, 0.4)),
        *raised(disc(200, 82, 66, 9), _shade(base, 0.25), "face", stuff, LW, 5),
        *lit("M154,80 L200,28 L246,80 Q200,92 154,80 Z", paint, "face", stuff),
        *_folds("M206,44 Q214,60 226,78", width=6), *_star(196, 62, 11),
        *(part for star in stars for part in _star(*star)),
    ]  # fmt: skip


def _princess(paint: str, base: str, stuff: str) -> list[str]:
    pale = _tint(base, 0.55)
    skirt = "M146,196 L254,196 C342,214 366,290 370,346 Q200,366 30,346 C34,290 58,214 146,196 Z"
    panel = "M200,200 C166,240 150,300 146,354 Q200,358 254,354 C250,300 234,240 200,200 Z"
    crown = "M152,70 L146,34 L172,52 L200,26 L228,52 L254,34 L248,70 Q200,82 152,70 Z"
    return [
        *_cloth(skirt, paint, stuff),
        *_folds("M134,212 Q84,252 58,336", "M150,212 Q112,262 96,342", "M266,212 Q316,252 342,336",
                "M250,212 Q290,262 304,342"),
        *gleam("M124,218 Q78,264 74,334", 11), *gleam("M282,226 Q318,270 322,330", 8),
        *raised(panel, pale, "face", stuff),
        *_folds("M196,216 Q178,270 172,346", "M204,216 Q222,270 230,346", width=8),
        *raised("M142,84 Q200,128 258,84 L254,200 Q200,216 146,200 Z", paint, "face", stuff, LW),
        *_folds("M170,106 L172,196", "M230,106 L228,196", width=7),
        *_pair("M144,84 C76,68 54,140 90,158 Q126,166 146,142 Z", pale, "dome", stuff, LW, 4),
        *_folds("M130,96 Q98,112 98,150", "M136,100 Q120,124 122,152", "M270,96 Q302,112 302,150",
                "M264,100 Q280,124 278,152", width=6),
        *tube("M150,198 Q200,214 250,198", GOLD, 7),
        *raised(crown, GOLD_PAINT, reach=3, width=LW),
        *(part for x, y, c in ((200, 56, RED), (168, 60, "#3f6fb5"), (232, 60, "#3f6fb5"))
          for part in lit(disc(x, y, 6, 6), c, "dome", width=LW_DETAIL)),
    ]  # fmt: skip


def _pirate(paint: str, base: str, stuff: str) -> list[str]:
    breeches = "M118,206 L282,206 L306,348 L208,348 L200,262 L192,348 L94,348 Z"
    vest = "M152,68 L100,86 L112,214 L168,220 Q176,140 152,68 Z"
    hat = "M136,62 Q200,22 264,62 Q200,82 136,62 Z"
    kerchief = _shade(base, 0.3)
    return [
        *_suit("#f7f3e8", stuff),
        *(stroke(f"M150,{y} Q200,{y + 8} 250,{y}", RED, 7, 0.92) for y in (100, 120, 140, 160, 180)),
        *lit(breeches, DARK, "face", stuff),
        *_folds("M140,232 L124,336", "M168,236 L164,338", "M240,236 L250,338", "M264,232 L280,336"),
        *_pair(vest, paint, "face", stuff, LW, 4),
        *_folds("M128,96 Q138,150 134,208", "M272,96 Q262,150 266,208", width=8),
        *(part for y in (112, 142, 172) for x in (158, 242)
          for part in raised(disc(x, y, 5, 5), GOLD_PAINT, reach=1.5)),
        *_belt(208, 116, 284, "#7a4a24"),
        *raised("M262,60 L292,50 L284,74 Z", kerchief, "face", stuff, LW),
        *raised(hat, kerchief, "face", stuff, LW, 4),
        *_folds("M158,58 Q200,46 244,60", "M150,64 Q200,60 236,68", width=5),
    ]  # fmt: skip


def _skeleton(paint: str, base: str, stuff: str) -> list[str]:
    bone = "#4a4a52" if _on(base) == DARK else BONE
    out = [*_suit(paint, stuff), *tube("M200,98 L200,214", bone, 9)]
    for y, w in ((112, 40), (134, 44), (156, 40), (178, 32)):
        rib = f"M200,{y} Q{200 - w},{y - 8} {200 - w - 8},{y + 12}"
        out += [*tube(rib, bone, 8), *tube(_mirror(rib), bone, 8)]
    out += raised("M158,216 Q200,204 242,216 Q236,246 200,240 Q164,246 158,216 Z", bone, "dome")
    for d in ("M152,250 L145,292", "M143,304 L140,340", "M102,106 L80,150", "M76,160 L62,200"):
        out += [*tube(d, bone, 11), *tube(_mirror(d), bone, 11)]
    return out


def _superhero(paint: str, base: str, stuff: str) -> list[str]:
    cape = _shade(base, 0.45)
    cowl = "M142,40 Q200,28 258,40 Q258,66 226,66 Q208,66 200,54 Q192,66 174,66 Q142,66 142,40 Z"
    return [
        *_cloth("M130,72 L270,72 L352,346 Q200,366 48,346 Z", cape, "satin"),
        *_folds("M106,260 L72,338", "M294,260 L328,338", "M200,280 L200,346"),
        *_suit(paint, stuff),
        *raised("M118,210 L282,210 L286,240 L214,268 L186,268 L114,240 Z", GOLD, "roll", stuff, LW),
        *raised("M200,102 L242,122 L230,164 L200,186 L170,164 L158,122 Z", GOLD_PAINT, width=LW),
        *_star(200, 140, 24, RED),
        *_pair("M99,296 L196,296 L192,348 L94,348 Z", GOLD, "face", "satin"),
        *gleam("M116,306 L112,338", 7), *gleam("M222,306 L222,338", 7),
        *raised(cowl, cape, "face", "satin", LW, 4),
        *(part for x in (174, 226) for part in lit(disc(x, 50, 11, 6), "#ffffff", "hole", width=LW_DETAIL)),
    ]  # fmt: skip


def _dinosaur(paint: str, base: str, stuff: str) -> list[str]:
    spike = _shade(base, 0.35)
    hood = "M136,94 Q132,34 200,32 Q268,34 264,94 Q200,118 136,94 Z"
    return [
        *_cloth("M284,236 Q344,250 362,338 Q316,330 282,300 Z", paint, stuff),
        *(part for x, y in ((302, 246), (326, 268), (344, 296))
          for part in lit(f"M{x},{y} L{x + 12},{y - 18} L{x + 20},{y + 6} Z", spike, "face", "felt", LW_DETAIL)),
        *_suit(paint, stuff),
        *raised("M160,112 Q200,96 240,112 L246,238 Q200,268 154,238 Z", _tint(base, 0.6), "dome", stuff, LW),
        *_folds("M160,138 Q200,150 240,138", "M160,164 Q200,176 240,164", "M160,190 Q200,202 240,190",
                "M160,216 Q200,228 240,216", width=6),
        *(part for x in (160, 190, 220)
          for part in lit(f"M{x},46 L{x + 10},20 L{x + 20},46 Z", spike, "face", "felt", LW_DETAIL)),
        *raised(hood, paint, "dome", stuff, LW, 5),
        *lit("M156,92 Q158,66 200,66 Q242,66 244,92 Q200,108 156,92 Z", _shade(base, 0.6), "hole", width=LW_DETAIL),
        *(part for x in (158, 242) for part in raised(disc(x, 58, 7, 7), "#ffffff", "dome", reach=1.5)),
        *(part for x in (159, 241) for part in lit(disc(x, 59, 3, 3), DARK, "dome", width=0)),
    ]  # fmt: skip


def _astronaut(paint: str, base: str, stuff: str) -> list[str]:
    pocket = box(152, 118, 96, 66, 8)
    return [
        *_suit(paint, stuff),
        *raised(disc(200, 74, 58, 18), STEEL_PAINT, width=LW, reach=5),
        *lit(disc(200, 72, 42, 10), _shade(base, 0.55), "hole"),
        *raised(pocket, _tint(base, 0.6), "face", stuff, LW, 4),
        stroke(box(156, 122, 88, 58, 5), "#6b7078", 1.2, 0.9, ' stroke-dasharray="4 3"'),
        *raised(box(162, 128, 34, 20, 3), "#3f6fb5", "face", "satin", reach=2),
        *(part for x, c in ((212, RED), (232, GOLD))
          for part in raised(disc(x, 138, 7, 7), c, "dome", reach=2)),
        *tube("M164,163 L236,163 M164,173 L220,173", SILVER, 4),
        *raised(box(120, 214, 160, 16, 3), STEEL_PAINT, reach=3),
        *_pair("M39,190 L99,224 L88,243 L29,208 Z", RED, "face", stuff, LW_DETAIL),
        *_pair("M97,318 L194,318 L192,348 L94,348 Z", STEEL_PAINT),
        *_star(270, 116, 11),
    ]  # fmt: skip


def _knight(paint: str, base: str, stuff: str) -> list[str]:
    tabard = "M140,78 Q200,108 260,78 L282,316 L200,336 L118,316 Z"
    helm = "M142,84 Q136,28 200,28 Q264,28 258,84 Q200,106 142,84 Z"
    return [
        *_suit(SILVER, "mail"),
        *raised(tabard, paint, "face", stuff, LW, 5), wash(tabard, "down"),
        *_folds("M148,214 Q148,266 136,306", "M178,240 Q180,280 172,316", "M224,240 Q222,280 230,316",
                "M252,214 Q254,266 264,306"),
        *raised("M200,112 L248,122 Q246,178 200,204 Q154,178 152,122 Z", GOLD_PAINT, width=LW),
        *tube("M200,122 L200,190 M164,146 L236,146", _shade(base, 0.2), 8),
        *_belt(222, 128, 272, "#7a4a24"),
        *raised(helm, STEEL_PAINT, width=LW, reach=5), wash(helm, "down"),
        *lit(box(160, 57, 80, 13, 4), DARK, "hole", width=LW_DETAIL),
        stroke("M200,30 L200,54", "#5b626c", 3), stroke("M196,31 L196,54", "#ffffff", 1.6, 0.8),
        *(part for x in (152, 172, 200, 228, 248) for part in lit(disc(x, 79, 3, 3), "#dfe3e8", "dome", width=0.6)),
    ]  # fmt: skip


def _ghost(paint: str, base: str, stuff: str) -> list[str]:
    d = (
        "M200,32 C282,32 312,108 322,190 L356,300 L336,350 Q308,322 282,350 Q254,324 228,350 "
        "Q200,324 172,350 Q146,324 118,350 Q92,322 64,350 L44,300 L78,190 C88,108 118,32 200,32 Z"
    )
    face = _on(base)
    return [
        *_cloth(d, paint, stuff), wash(d, "dome"),
        *_folds("M108,196 Q100,260 74,318", "M146,238 Q140,290 118,336", "M184,244 Q184,290 174,336",
                "M222,244 Q226,290 228,336", "M260,238 Q270,290 284,334", "M298,196 Q308,260 332,320", width=13),
        *_folds("M118,120 Q100,160 96,196", "M284,120 Q302,160 306,196", width=8),
        *(part for x, y, rx, ry in ((166, 122, 16, 24), (234, 122, 16, 24), (200, 180, 18, 24))
          for part in lit(disc(x, y, rx, ry), face, "hole")),
    ]  # fmt: skip


def _pumpkin(paint: str, base: str, stuff: str) -> list[str]:
    body = ("M200,84 C300,64 366,140 362,222 C358,310 290,352 200,344 C110,352 42,310 38,222 "
            "C34,140 100,64 200,84 Z")  # fmt: skip
    grin = ("M104,246 L134,258 L148,246 L166,264 L184,254 L200,268 L216,254 L234,264 L252,246 "
            "L266,258 L296,246 Q260,316 200,314 Q140,316 104,246 Z")  # fmt: skip
    leaf = "M196,74 C168,44 120,56 112,92 Q136,86 150,106 Q172,90 196,100 Z"
    return [
        *_cloth(body, paint, stuff), wash(body, "dome"),
        *_folds("M150,90 C92,150 92,280 150,338", "M256,90 C312,150 312,280 256,338",
                "M108,106 C52,160 56,276 108,326", "M296,106 C350,160 346,276 296,326", width=16),
        *_folds("M203,92 L203,338", width=12),
        *_pair("M122,196 L160,150 L178,200 Z", DARK, "face", "felt", LW_DETAIL, 3),
        *raised("M200,204 L214,228 L186,228 Z", DARK, "face", "felt"),
        *raised(grin, DARK, "face", "felt"),
        *_pair(leaf, LEAF, "face", "felt", LW, 4),
        stroke("M192,88 Q160,68 126,82 M208,88 Q240,68 274,82", _shade(LEAF, 0.45), 2),
        *raised(box(186, 34, 28, 48, 6), "#6b7a2f", "face", "felt", LW),
        *_folds("M196,40 L194,76", "M206,40 L207,76", width=4),
    ]  # fmt: skip


def _bee(paint: str, base: str, stuff: str) -> list[str]:
    wing = "M150,110 C96,30 22,60 40,132 C52,184 120,178 156,150 Z"
    veins = "M146,120 Q100,84 60,92 M146,130 Q96,116 48,122 M148,142 Q104,146 66,158"
    body = "M200,78 C288,78 320,150 316,222 C312,302 256,350 200,352 C144,350 88,302 84,222 C80,150 112,78 200,78 Z"  # fmt: skip
    band = _shade(base, 0.8) if _on(base) == DARK else "#f2c230"
    bands = [f"M{200 - w},{y} Q200,{y + 18} {200 + w},{y} L{200 + v},{y + 30} "
             f"Q200,{y + 48} {200 - v},{y + 30} Z"
             for y, w, v in ((136, 101, 111), (198, 116, 115), (260, 108, 92))]  # fmt: skip
    return [
        *_pair(wing, "#e8f1f8", "face", "plastic", LW, 5),
        *(stroke(d, "#8fa6b8", 1.6) for d in (veins, _mirror(veins))),
        *gleam("M62,84 Q86,68 112,84", 8), *gleam("M270,96 Q300,70 330,82", 8),
        *_cloth(body, paint, stuff),
        *(part for d in bands for part in (*lit(d, band, "roll", stuff, LW_DETAIL),)),
        wash(body, "dome"),
        *_folds("M170,88 Q176,112 172,130", "M228,88 Q224,112 228,130", width=7),
        *tube("M176,82 Q168,54 146,44 M224,82 Q232,54 254,44", DARK, 5),
        *(part for x in (144, 256) for part in raised(disc(x, 42, 11, 11), base, "dome", stuff, LW, 2)),
    ]  # fmt: skip


def _vampire(paint: str, base: str, stuff: str) -> list[str]:
    cape = "M126,96 L274,96 L362,338 Q200,366 38,338 Z"
    lining = "M150,96 L250,96 L300,346 Q200,356 100,346 Z"
    return [
        *_cloth(cape, paint, stuff),
        *_folds("M124,140 L70,326", "M136,150 L92,336", "M276,140 L330,326", "M264,150 L310,336"),
        *gleam("M116,150 L60,318", 9), *gleam("M288,176 L330,300", 6),
        *lit(lining, RED if base != RED else DARK, "face", stuff),
        *_folds("M146,280 L128,338", "M176,284 L168,344", "M226,284 L234,344", "M254,280 L274,338"),
        *gleam("M150,284 L138,336", 7), *gleam("M204,288 L204,340", 7),
        *raised("M154,96 L246,96 L254,250 L200,274 L146,250 Z", BONE, "face", "polyester", LW, 4),
        *_pair("M154,96 L186,100 L200,170 L200,274 L146,250 Z", DARK, "face", stuff, LW, 3),
        *_folds("M166,120 L166,246", "M236,120 L236,246", width=7),
        *(part for y in (194, 218, 242) for part in raised(disc(200, y, 5, 5), GOLD_PAINT, reach=1.5)),
        *_pair("M160,112 L92,30 Q104,86 128,126 Z", paint, "face", stuff, LW, 4),
        *gleam("M104,52 L136,98", 6), *gleam("M282,72 L258,102", 5),
        *_pair("M200,112 L166,98 L166,128 Z", RED, "face", "satin", LW, 3),
        *raised(box(193, 105, 14, 14, 4), RED, "dome", "satin", reach=1.5),
    ]  # fmt: skip


def _hooded_cape(paint: str, base: str, stuff: str) -> list[str]:
    cape = "M136,122 C88,160 52,260 40,340 Q200,368 360,340 C348,260 312,160 264,122 Z"
    hood = "M200,30 C124,32 116,100 134,138 Q200,166 266,138 C284,100 276,32 200,30 Z"
    return [
        *_cloth(cape, paint, stuff),
        *_folds("M124,160 Q84,240 68,334", "M144,164 Q116,250 106,340", "M162,168 Q148,260 142,344",
                "M238,168 Q252,260 258,344", "M256,164 Q284,250 294,340", "M276,160 Q316,240 332,334", width=14),
        *lit("M192,132 L208,132 L232,354 L168,354 Z", _shade(base, 0.5), "hole", stuff, LW_DETAIL),
        *raised(hood, paint, "dome", stuff, LW, 6),
        *_folds("M150,64 Q134,96 146,132", "M250,64 Q268,96 256,132", width=9),
        *lit("M200,54 C152,56 150,108 162,136 Q200,150 238,136 C250,108 248,56 200,54 Z",
             _shade(base, 0.6), "hole", stuff),
        *tube("M196,150 Q178,170 184,196 M204,150 Q222,170 216,196", GOLD, 5),
        *(part for x in (184, 216) for part in raised(disc(x, 199, 5, 7), GOLD_PAINT, reach=1.5)),
    ]  # fmt: skip


def _satin_cape(paint: str, base: str, stuff: str) -> list[str]:
    star = GOLD_PAINT if _on(base) == "#ffffff" else RED
    cape = ("M146,72 C104,150 58,260 36,336 Q78,356 118,338 Q160,362 200,340 Q240,362 282,338 "
            "Q322,356 364,336 C342,260 296,150 254,72 Z")  # fmt: skip
    return [
        *_cloth(cape, paint, stuff),
        *_folds("M152,100 Q112,200 78,336", "M172,100 Q140,220 118,328", "M200,96 L200,330",
                "M228,100 Q260,220 282,328", "M248,100 Q288,200 322,336", width=14),
        *gleam("M144,112 Q100,210 64,322", 12), *gleam("M178,110 Q160,210 150,336", 9),
        *gleam("M244,130 Q282,230 300,328", 9),
        *_star(200, 224, 58, star),
        *raised("M138,66 Q200,96 262,66 L254,40 Q200,66 146,40 Z", _shade(base, 0.3), "roll", stuff, LW, 5),
        *raised(disc(200, 78, 9, 9), GOLD_PAINT, reach=2),
    ]  # fmt: skip


THEMES = {
    "witch": _witch, "vampire": _vampire, "skeleton": _skeleton, "ghost": _ghost,
    "pumpkin": _pumpkin, "pirate": _pirate, "wizard": _wizard, "knight": _knight,
    "superhero": _superhero, "princess": _princess, "dinosaur": _dinosaur,
    "astronaut": _astronaut, "bee": _bee, "hooded cape": _hooded_cape, "satin cape": _satin_cape,
}  # fmt: skip


def costume(paint: str, fill: Fill, label: str | None, theme: str = "witch") -> list[str]:
    """A costume laid flat, with the parts its ``theme`` is known by, in its row's material."""
    return _label(with_defs(THEMES[theme](paint, fill.base, STUFF[theme])), label)


# -- masks --------------------------------------------------------------------------------------


def _strap(y: float) -> list[str]:
    return tube(
        f"M58,{y} Q34,{y + 10} 30,{y + 46} M342,{y} Q366,{y + 10} 370,{y + 46}", "#8a8f98", 6
    )


def _hole(d: str) -> list[str]:
    """An opening cut in a mask: the paper behind, shaded by the mask's edge, and the lit rim."""
    return [
        *lit(d, "#ffffff", "hole"),
        stroke(d, "#ffffff", 1.6, 0.7, ' transform="translate(1.5 3)"'),
    ]


def _eyes(y: float, rx: float = 26, ry: float = 15) -> list[str]:
    return [*_hole(disc(144, y, rx, ry)), *_hole(disc(256, y, rx, ry))]


_FACE = "M200,40 C296,40 344,104 340,190 C336,280 270,348 200,352 C130,348 64,280 60,190 C56,104 104,40 200,40 Z"  # fmt: skip


def _molded(d: str, paint: str, stuff: str) -> list[str]:
    """A mask's shell, domed toward the reader, on the shadow it throws."""
    return [*cast(d, 6), *lit(d, paint, "dome", stuff), wash(d, "down")]


def _art_mask(paint: str, base: str, stuff: str) -> list[str]:
    lips = "M150,276 Q176,258 200,270 Q224,258 250,276 Q200,308 150,276 Z"
    return [
        *_strap(180), *_molded(_FACE, paint, stuff),
        # brow, nose, cheeks and chin stand out of the shell
        *_folds("M110,140 Q144,116 178,142", "M222,142 Q256,116 290,140", width=9),
        *_folds("M214,150 Q214,200 224,232", width=15),
        stroke("M197,154 L195,222", "#ffffff", 9, 0.16), stroke("M197,160 L195,218", "#ffffff", 4, 0.2),
        stroke("M178,238 Q200,254 222,238", "#000000", 6, 0.22),
        stroke("M100,218 Q112,246 136,258", "#ffffff", 16, 0.07), stroke("M104,222 Q114,242 130,252", "#ffffff", 8, 0.08),
        *_eyes(168), *raised(lips, _shade(base, 0.12), "roll", stuff, reach=2),
        stroke("M152,276 Q200,286 248,276", "#000000", 2.4, 0.5),
        stroke("M182,322 Q200,328 218,322", "#000000", 6, 0.12),
    ]  # fmt: skip


def _cat_mask(paint: str, base: str, stuff: str) -> list[str]:
    head = ("M200,72 C300,70 350,140 340,214 C330,300 262,344 200,346 C138,344 70,300 60,214 "
            "C50,140 100,70 200,72 Z")  # fmt: skip
    seam = ("M200,82 C292,80 340,146 330,212 C320,292 258,334 200,336 C142,334 80,292 70,212 "
            "C60,146 108,80 200,82 Z")  # fmt: skip
    whisker = "#f4f1ea" if _on(base) == "#ffffff" else DARK
    return [
        *_strap(190), *_pair("M72,150 L70,36 L166,74 Z", paint, "face", stuff, LW, 5),
        *_pair("M90,118 L90,66 L136,82 Z", "#f2a1b8", "face", stuff, LW_DETAIL, 2),
        *_molded(head, paint, stuff),
        stroke(seam, whisker, 1.8, 0.6, ' stroke-dasharray="7 5"'),
        *_hole("M108,190 Q142,150 180,196 Q142,220 108,190 Z"),
        *_hole("M292,190 Q258,150 220,196 Q258,220 292,190 Z"),
        *raised(disc(172, 270, 34, 26), _tint(base, 0.18), "dome", stuff, reach=3),
        *raised(disc(228, 270, 34, 26), _tint(base, 0.18), "dome", stuff, reach=3),
        *raised("M180,238 L220,238 L200,264 Z", "#f2a1b8", "dome", "satin", reach=3),
        *tube("M200,264 Q198,290 168,288 M200,264 Q202,290 232,288", whisker, 4),
        *tube("M150,260 L82,244 M150,272 L84,276 M250,260 L318,244 M250,272 L316,276", whisker, 3.4),
    ]  # fmt: skip


def _wolf_mask(paint: str, base: str, stuff: str) -> list[str]:
    head = ("M200,80 L286,96 L352,186 L318,204 L334,246 L292,250 L252,322 L200,352 L148,322 "
            "L108,250 L66,246 L82,204 L48,186 L114,96 Z")  # fmt: skip
    # the fur is carved in the foam, in locks that run back from the face
    locks = ["M128,112 Q104,148 74,180", "M142,112 Q122,156 98,194", "M118,176 Q104,206 82,236",
             "M126,206 Q118,226 104,240", "M168,96 Q160,128 146,150", "M134,232 Q136,264 152,300"]  # fmt: skip
    muzzle = "M168,216 Q200,206 232,216 L246,300 L200,336 L154,300 Z"
    return [
        *_strap(180), *_pair("M74,150 L88,32 L172,92 Z", paint, "face", stuff, LW, 5),
        *_pair("M96,116 L104,64 L142,94 Z", _shade(base, 0.45), "hole", stuff, LW_DETAIL),
        *_molded(head, paint, stuff),
        *_folds(*locks, *(_mirror(d) for d in locks), width=8),
        *_folds("M176,130 Q190,170 186,212", "M226,130 Q212,170 218,212", width=7),
        *raised(muzzle, _tint(base, 0.6), "dome", stuff, LW, 4),
        *_folds("M172,250 Q168,276 172,298", "M232,250 Q234,276 228,298", width=6),
        *_pair("M112,186 L178,206 L150,220 L122,210 Z", GOLD_PAINT, "hole"),
        *(part for x in (146, 254) for part in lit(disc(x, 205, 6, 8), DARK, "dome", width=0)),
        *raised("M176,236 Q200,226 224,236 L200,270 Z", DARK, "dome", reach=3), *gleam("M188,240 L204,238", 5),
        *tube("M200,270 L200,300 M168,296 L200,302 L232,296", DARK, 4),
        *_pair("M178,300 L186,320 L193,302 Z", BONE, "face", "plastic", LW_DETAIL, 2),
    ]  # fmt: skip


def _skull_mask(paint: str, base: str, stuff: str) -> list[str]:
    hole = _on(base)
    skull = ("M200,36 C300,36 350,108 340,190 C336,226 312,244 286,250 L280,340 Q200,358 120,340 "
             "L114,250 C88,244 64,226 60,190 C50,108 100,36 200,36 Z")  # fmt: skip
    teeth = [box(x, 278, 26, 36, 7) for x in (131, 159, 187, 215, 243)]
    return [
        *_strap(170), *_molded(skull, paint, stuff),
        *_folds("M100,150 Q140,108 186,142", "M214,142 Q260,108 300,150", width=10),
        *_folds("M96,222 Q128,226 142,256", "M304,222 Q272,226 258,256", width=12),
        *(part for x in (144, 256) for part in lit(disc(x, 168, 38, 40), hole, "hole")),
        *(stroke(f"M{x - 28},190 Q{x},218 {x + 28},190", "#ffffff", 3, 0.5) for x in (144, 256)),
        *lit("M200,206 L220,248 L200,240 L180,248 Z", hole, "hole"),
        *lit(box(126, 274, 148, 44, 8), DARK, "hole", width=LW_DETAIL),
        *(part for d in teeth for part in lit(d, "#fbf8ee", "dome", width=1)),
        *gleam("M104,92 Q132,58 176,52", 14), *gleam("M86,142 Q86,126 92,114", 9),
        stroke("M268,58 L256,76 L270,88 L262,104", "#000000", 2.4, 0.45),
    ]  # fmt: skip


def _venetian_mask(paint: str, base: str, stuff: str) -> list[str]:
    plumes = (("M196,150 C150,110 142,60 164,32 C196,54 212,104 208,150 Z", "M170,46 Q192,100 202,148"),
              ("M204,150 C196,96 214,46 246,34 C262,72 246,118 218,152 Z", "M240,48 Q222,104 211,150"),
              ("M214,152 C230,104 268,66 304,64 C304,106 268,140 226,160 Z", "M292,76 Q250,108 220,154"))  # fmt: skip
    face = ("M200,176 C160,124 76,116 30,150 C36,238 78,310 142,306 C176,304 190,276 200,254 "
            "C210,276 224,304 258,306 C322,310 364,238 370,150 C324,116 240,124 200,176 Z")  # fmt: skip
    eye = "M86,208 Q128,172 170,214 Q128,246 86,208 Z"
    beads = ((78, 258), (100, 278), (128, 288), (272, 288), (300, 278), (322, 258))
    out: list[str] = []
    for (vane, quill), color in zip(
        plumes, (_tint(base, 0.45), base, _tint(base, 0.25)), strict=True
    ):
        out += [
            *tufts(vane, color, 6, 3),
            *raised(vane, color, "face", "barbs"),
            *tube(quill, BONE, 2.6),
        ]
    return [
        *out, *_molded(face, paint, stuff),
        *gleam("M52,176 Q58,232 96,272", 12), *gleam("M226,186 Q262,158 306,152", 9),
        *_hole(eye), *_hole(_mirror(eye)),
        *(part for d in (eye, _mirror(eye)) for part in tube(d, GOLD, 5)),
        *tube("M44,162 C92,140 156,150 200,200 C244,150 308,140 356,162", GOLD, 7),
        *(part for x, y in beads for part in raised(disc(x, y, 6, 6), GOLD_PAINT, reach=2)),
        *raised(disc(200, 180, 14, 16), GOLD_PAINT, reach=3),
        *lit(disc(200, 180, 9, 11), RED if base != RED else "#3f6fb5", "dome", width=LW_DETAIL),
        stroke("M196,174 l3,-2", "#ffffff", 3, 0.9),
    ]  # fmt: skip


def _robot_mask(paint: str, base: str, stuff: str) -> list[str]:
    shell = box(66, 68, 268, 276, 30)
    grille = " ".join(f"M{x},252 L{x},290" for x in range(134, 280, 19))
    return [
        *_strap(180), *tube("M200,72 L200,44", SILVER, 8),
        *raised(disc(200, 38, 12, 12), RED, "dome"),
        *raised(box(44, 150, 28, 76, 6), STEEL_PAINT, width=LW),
        *raised(box(328, 150, 28, 76, 6), STEEL_PAINT, width=LW),
        *cast(shell, 6), *lit(shell, paint, "face", stuff), wash(shell, "down"),
        stroke(box(76, 78, 248, 256, 24), "#ffffff", 3, 0.4),
        stroke("M322,106 L322,310 Q322,332 300,332 L104,332", "#000000", 6, 0.16),
        *gleam("M88,114 Q88,92 112,90", 11), *gleam("M88,140 L88,222", 7),
        *raised(box(94, 126, 212, 72, 20), _shade(base, 0.55), "roll", width=LW),
        *_eyes(162, 28, 20),
        *raised(box(116, 246, 168, 50, 8), STEEL_PAINT, width=LW),
        stroke(grille, "#3f454e", 5), stroke(grille, "#ffffff", 1.6, 0.8, ' transform="translate(4 0)"'),
        *(part for x, y in ((92, 94), (308, 94), (92, 318), (308, 318))
          for part in raised(disc(x, y, 7, 7), STEEL_PAINT, reach=2)),
    ]  # fmt: skip


MASKS = {
    "blank face": _art_mask, "cat": _cat_mask, "wolf": _wolf_mask, "skull": _skull_mask,
    "venetian": _venetian_mask, "robot": _robot_mask,
}  # fmt: skip


def costume_mask(paint: str, fill: Fill, label: str | None, style: str = "blank face") -> list[str]:
    """A mask seen from the front, its eye holes showing the paper behind."""
    return _label(with_defs(MASKS[style](paint, fill.base, STUFF[style])), label)


# -- accessories on a hang card -----------------------------------------------------------------


def _card() -> list[str]:
    """The printed backing card an accessory hangs on."""
    slot = "M176,44 L224,44 Q232,50 224,56 L176,56 Q168,50 176,44 Z"
    board = box(52, 30, 296, 322, 14)
    return [
        *cast(board, 5), *lit(board, CARD, "down", "paper pulp"),
        stroke(box(55, 33, 290, 316, 12), "#ffffff", 2, 0.7), *lit(slot, "#ffffff", "hole", width=LW_DETAIL),
    ]  # fmt: skip


_PINK = "#f2a1b8"


def _cat_ears(paint: str, base: str, stuff: str) -> list[str]:
    return [*_pair("M92,196 L104,82 L182,150 Z", paint, "face", stuff, LW, 5),
            *_pair("M108,170 L116,112 L158,148 Z", _PINK, "face", stuff, LW_DETAIL, 2)]  # fmt: skip


def _bunny_ears(paint: str, base: str, stuff: str) -> list[str]:
    ear = "M130,168 C84,110 92,66 124,64 C162,66 178,112 172,154 Z"
    inner = "M138,148 C112,112 112,86 126,84 C146,88 156,118 156,142 Z"
    return [
        *cast(ear, 6), *cast(_mirror(ear), 6), *tufts(ear, base, 9, 3), *tufts(_mirror(ear), base, 9, 3),
        *_pair(ear, paint, "face", stuff, 0), *tufts(inner, base, 7, 3), *tufts(_mirror(inner), base, 7, 3),
        *_pair(inner, _PINK, "hole", "satin", 0),
    ]  # fmt: skip


def _devil_horns(paint: str, base: str, stuff: str) -> list[str]:
    horn = "M100,190 C78,140 90,96 132,74 C124,112 140,138 166,152 Z"
    rings = "M92,150 Q112,150 136,128", "M94,130 Q110,130 128,112", "M100,110 Q112,110 126,98"
    return [
        *_pair(horn, paint, "face", stuff, LW, 5),
        *_folds(*rings, *(_mirror(d) for d in rings), width=6),
        *gleam("M102,164 C94,136 104,112 118,98", 9), *gleam("M282,100 C292,116 296,136 292,156", 7),
    ]  # fmt: skip


def _unicorn(paint: str, base: str, stuff: str) -> list[str]:
    horn = "M178,152 L200,62 L222,152 Z"
    return [
        *_pair("M104,184 L112,112 L160,154 Z", paint, "face", stuff, LW, 5),
        *_pair("M116,166 L120,130 L144,150 Z", _PINK, "face", stuff, LW_DETAIL, 2),
        *raised(horn, GOLD_PAINT, width=LW, reach=5),
        *_folds("M184,132 Q202,134 215,120", "M188,112 Q202,112 211,102", "M193,94 Q200,94 206,86", width=6),
    ]  # fmt: skip


def _flowers() -> list[str]:
    row = ((160, _PINK), (240, "#a9cbe8"), (182, "#f7e39a"), (218, _PINK))
    out: list[str] = []
    for x, color in row:
        for turn in range(5):  # five petals round a lit heart
            a = 2 * math.pi * turn / 5
            petal = disc(round(x + 9 * math.sin(a), 1), round(152 - 9 * math.cos(a), 1), 8, 8)
            out += raised(petal, color, "dome", "satin", 1, 2)
        out += lit(disc(x, 152, 5, 5), GOLD, "dome", width=1)
    return out


def _antlers(paint: str, base: str, stuff: str) -> list[str]:
    d = ("M138,164 L126,128 L92,122 L92,108 L120,112 L108,76 L122,70 L136,108 L152,84 L164,92 "
         "L144,124 L158,154 Z")  # fmt: skip
    ear = "M104,196 Q72,184 74,160 Q102,158 118,180 Z"
    pale = _tint(base, 0.35)
    out: list[str] = []
    for part, color, own in ((d, base, paint), (ear, pale, pale)):
        for side in (part, _mirror(part)):
            out += [*cast(side, 6), *tufts(side, color, 8, 3), *lit(side, own, "face", stuff, 0)]
    return out


def _boppers(paint: str, base: str, stuff: str) -> list[str]:
    spring = "M150,160 q-14,-12 0,-20 q12,-10 -4,-20 q-10,-6 -6,-14"
    out = [*tube(spring, SILVER, 5),
           *tube("M250,160 q14,-12 0,-20 q-12,-10 4,-20 q10,-6 6,-14", SILVER, 5)]  # fmt: skip
    for x in (138, 262):
        out += [*raised(disc(x, 92, 27, 27), paint, "dome", stuff, LW, 5),
                *raised(disc(x, 95, 10, 12), "#ffffff", "dome", reach=1.5),
                *lit(disc(x, 97, 5, 6), DARK, "dome", width=0),
                *gleam(f"M{x - 17},86 Q{x - 13},75 {x - 2},72", 7)]  # fmt: skip
    return out


HEADBANDS = {
    "cat ears": _cat_ears, "bunny ears": _bunny_ears, "devil horns": _devil_horns,
    "unicorn": _unicorn, "reindeer antlers": _antlers, "alien boppers": _boppers,
}  # fmt: skip
_BAND = "M84,326 C66,200 126,146 200,146 C274,146 334,200 316,326"


def novelty_headband(paint: str, fill: Fill, label: str | None, style: str = "cat ears") -> list[str]:  # fmt: skip
    """A headband on its card: the band in the color, and what stands on it."""
    band = [stroke(_BAND, "#000000", 22, 0.14, ' transform="translate(6 7)"'),
            *tube(_BAND, fill.base, 18, 5),
            stroke("M88,280 C86,206 134,158 196,152", "#ffffff", 4, 0.45)]  # fmt: skip
    front = _flowers() if style == "unicorn" else []  # they sit on the band, not behind it
    top = HEADBANDS[style](paint, fill.base, STUFF[style])
    return _label(with_defs([*_card(), *top, *band, *front]), label)


#: Each cut's left half, from the middle out; the right half is its mirror.
_CUTS = {
    "handlebar": "M200,186 C176,160 140,166 118,192 C104,208 84,206 78,184 C62,214 84,246 120,242 "
                 "C156,238 186,226 200,208 Z",
    "walrus": "M200,150 C164,140 112,160 88,214 C78,242 84,268 98,280 C112,262 122,270 132,284 "
              "C142,262 154,266 164,276 C172,250 186,238 200,232 Z",
    "chevron": "M200,164 C168,158 116,182 86,244 C126,234 170,238 200,228 Z",
    "horseshoe": "M200,144 C150,138 104,154 98,196 L96,312 L134,312 L136,212 Q160,190 200,194 Z",
}  # fmt: skip
MUSTACHES = tuple(_CUTS)
#: Where the hairs of a cut's left half end.
_TIPS = {"handlebar": (78, 184), "walrus": (98, 280), "chevron": (86, 244), "horseshoe": (96, 312)}
#: Where the light runs across the hairs.
_SHEEN = {
    "handlebar": "M184,184 Q150,176 122,206",
    "walrus": "M182,164 Q138,170 108,220",
    "chevron": "M182,178 Q148,186 120,216",
    "horseshoe": "M176,158 Q124,158 112,204",
}


def fake_mustache(paint: str, fill: Fill, label: str | None, style: str = "handlebar") -> list[str]:
    """A stick-on mustache on its card, cut by ``style`` and drawn hair by hair."""
    d, tip, base = _CUTS[style], _TIPS[style], fill.base
    out = [*_card(), *tube("M72,92 L328,92", _shade(CARD, 0.2), 3)]
    halves = ((d, tip), (_mirror(d), (400 - tip[0], tip[1])))
    for half, _ in halves:  # under both halves, so no edge shows where they meet
        out += [*cast(half, 6), *tufts(half, base, 6, 3)]
    for half, end in halves:
        out += [_path(half, paint, 0), *hair(half, end, base), wash(half, "face")]
    for line in (_SHEEN[style], _mirror(_SHEEN[style])):
        out += [stroke(line, "#ffffff", 14, 0.12), stroke(line, "#ffffff", 6, 0.16)]
    return _label(with_defs(out), label)


SHAPES = {
    "costume": costume,
    "costume_mask": costume_mask,
    "novelty_headband": novelty_headband,
    "fake_mustache": fake_mustache,
}
register(SHAPES)
