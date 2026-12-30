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
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _both,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

GOLD = "#e3b23c"
SILVER = "#b9bec6"
BONE = "#f7f3e8"
DARK = "#2d2d33"
LEAF = "#4f8a3a"
RED = "#c8312e"
CARD = "#efe6d2"
SKIN = "#f3d9c2"
#: The material each theme and style is made of.
STUFF: dict[str, str] = {}


def _light(d: str, opacity: float = 0.2) -> str:
    return f'<path d="{d}" fill="#ffffff" fill-opacity="{opacity:g}" stroke="none"/>'


def _dim(d: str, opacity: float = 0.14) -> str:
    return f'<path d="{d}" fill="#000000" fill-opacity="{opacity:g}" stroke="none"/>'


def _star(cx: float, cy: float, r: float, fill: str) -> str:
    pts = [(cx + (r if i % 2 == 0 else r * 0.42) * math.sin(math.pi * i / 5),
            cy - (r if i % 2 == 0 else r * 0.42) * math.cos(math.pi * i / 5))
           for i in range(10)]  # fmt: skip
    return _path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", fill, LW_DETAIL)


def _on(base: str) -> str:
    """A line color that shows on ``base``: light on a dark fabric, dark on a light one."""
    r, g, b = (int(base[i : i + 2], 16) for i in (1, 3, 5))
    return "#ffffff" if 0.3 * r + 0.59 * g + 0.11 * b < 110 else DARK


# -- costumes -----------------------------------------------------------------------------------


def _robe(paint: str, hem: str) -> list[str]:
    """A long robe with wide sleeves; ``hem`` closes the skirt from its right corner to its left."""
    d = ("M158,84 Q200,108 242,84 L292,104 L364,226 L312,262 L280,206 "
         f"L322,336 {hem} L120,206 L88,262 L36,226 L108,104 Z")  # fmt: skip
    return [
        _path(d, paint),
        _light("M112,108 L148,94 L134,206 L108,320 L86,330 L122,206 Z"),
        _dim("M288,106 L260,96 L268,206 L292,324 L316,332 L280,206 Z"),
        _line("M168,214 L150,330 M200,220 L200,336 M232,214 L250,330", LW_DETAIL,
              ' stroke-opacity=".45"'),
    ]  # fmt: skip


def _suit(paint: str) -> list[str]:
    """A one-piece jumpsuit with straight arms and legs."""
    d = ("M154,66 Q200,92 246,66 L300,86 L371,208 L312,243 L282,184 L306,348 L208,348 L200,254 "
         "L192,348 L94,348 L118,184 L88,243 L29,208 L100,86 Z")  # fmt: skip
    return [
        _path(d, paint),
        _light("M104,90 L142,74 L136,186 L122,344 L100,344 L124,184 Z"),
        _dim("M296,90 L262,76 L268,186 L282,344 L300,344 L278,184 Z"),
        _line("M118,184 L122,150 M282,184 L278,150", LW_DETAIL),
    ]


def _belt(y: float, x0: float, x1: float, color: str) -> list[str]:
    return [_rect(x0, y, x1 - x0, 18, color, 3, LW_DETAIL), _rect(186, y - 3, 28, 24, GOLD, 3, LW_DETAIL)]  # fmt: skip


def _witch(paint: str, base: str) -> list[str]:
    hem = "L296,350 L274,332 L248,352 L224,334 L200,352 L176,334 L152,352 L126,332 L104,350 L78,336"
    trim = _on(base)
    return [
        *_robe(paint, hem), *_belt(196, 122, 278, _shade(base, 0.5)),
        _line("M186,112 L214,132 M214,112 L186,132 M186,140 L214,160 M214,140 L186,160", 3,
              stroke=trim),
        _path("M156,76 Q176,56 186,30 Q214,24 226,40 L212,42 Q222,60 244,76 Z", paint),
        _ell(200, 78, 82, 13, paint), _rect(163, 62, 74, 11, "#7b4fa0", 2, LW_DETAIL),
    ]  # fmt: skip


def _wizard(paint: str, base: str) -> list[str]:
    return [
        *_robe(paint, "Q200,360 78,336"), *_belt(200, 122, 278, _shade(base, 0.4)),
        _path("M154,80 L200,28 L246,80 Z", paint), _star(200, 60, 11, GOLD),
        _ell(200, 82, 66, 9, _shade(base, 0.25)),
        *(_star(x, y, r, GOLD) for x, y, r in
          ((160, 142, 14), (238, 168, 12), (142, 280, 15), (206, 262, 12), (258, 296, 16),
           (72, 220, 10), (328, 220, 10))),
    ]  # fmt: skip


def _princess(paint: str, base: str) -> list[str]:
    pale = _tint(base, 0.55)
    skirt = "M146,196 L254,196 C342,214 366,290 370,346 Q200,366 30,346 C34,290 58,214 146,196 Z"
    return [
        _path(skirt, paint),
        _path("M200,200 C166,240 150,300 146,354 Q200,358 254,354 C250,300 234,240 200,200 Z", pale,
              LW_DETAIL),
        _light("M136,206 C80,232 50,296 44,344 L80,350 C92,296 112,240 150,204 Z"),
        _dim("M264,206 C320,232 350,296 356,344 L320,348 C310,296 288,240 250,204 Z"),
        _path("M142,84 Q200,128 258,84 L254,200 Q200,216 146,200 Z", paint),
        *_both("M144,84 C76,68 54,140 90,158 Q126,166 146,142 Z", pale),
        _line("M150,196 Q200,212 250,196", 6, stroke=GOLD),
        _path("M152,70 L146,34 L172,52 L200,26 L228,52 L254,34 L248,70 Q200,82 152,70 Z", GOLD),
        _ell(200, 56, 6, 6, RED, LW_DETAIL),
    ]  # fmt: skip


def _pirate(paint: str, base: str) -> list[str]:
    stripes = [_line(f"M150,{y} L250,{y}", 7, stroke=RED) for y in (104, 124, 144, 164, 184)]
    return [
        *_suit("#f7f3e8"), *stripes,
        _path("M118,206 L282,206 L306,348 L208,348 L200,262 L192,348 L94,348 Z", DARK),
        *_both("M152,68 L100,86 L112,214 L168,220 Q176,140 152,68 Z", paint),
        _light("M108,92 L132,80 L138,212 L118,210 Z"),
        *_belt(208, 116, 284, "#7a4a24"),
        _path("M136,62 Q200,22 264,62 Q200,82 136,62 Z", _shade(base, 0.3)),
        _path("M262,60 L292,50 L284,74 Z", _shade(base, 0.3)),
    ]  # fmt: skip


def _skeleton(paint: str, base: str) -> list[str]:
    ribs = [f"M200,{y} Q{200 - w},{y - 8} {200 - w - 8},{y + 12}"
            for y, w in ((112, 40), (134, 44), (156, 40), (178, 32))]  # fmt: skip
    bone = DARK if _on(base) == DARK else BONE
    out = [*_suit(paint), _line("M200,98 L200,214", 9, stroke=bone)]
    for d in ribs:
        out += [_line(d, 8, stroke=bone), _line(_mirror(d), 8, stroke=bone)]
    out.append(_path("M158,216 Q200,204 242,216 Q236,246 200,240 Q164,246 158,216 Z", bone, 2))
    for d in ("M152,250 L145,292", "M143,304 L140,340", "M102,106 L80,150", "M76,160 L62,200"):
        out += [_line(d, 11, stroke=bone), _line(_mirror(d), 11, stroke=bone)]
    return out


def _superhero(paint: str, base: str) -> list[str]:
    cape = _shade(base, 0.45)
    return [
        _path("M130,72 L270,72 L352,346 Q200,366 48,346 Z", cape), *_suit(paint),
        _path("M118,210 L282,210 L286,240 L214,268 L186,268 L114,240 Z", GOLD),
        _path("M200,102 L242,122 L230,164 L200,186 L170,164 L158,122 Z", GOLD),
        _star(200, 140, 24, RED),
        *_both("M99,296 L196,296 L192,348 L94,348 Z", GOLD),
        _path("M142,40 Q200,28 258,40 Q258,66 226,66 Q208,66 200,54 Q192,66 174,66 Q142,66 142,40 Z",
              cape),
        _ell(174, 50, 11, 6, "#ffffff", LW_DETAIL), _ell(226, 50, 11, 6, "#ffffff", LW_DETAIL),
    ]  # fmt: skip


def _dinosaur(paint: str, base: str) -> list[str]:
    spike = _shade(base, 0.35)
    return [
        _path("M284,236 Q344,250 362,338 Q316,330 282,300 Z", paint),
        *(_path(f"M{x},{y} L{x + 12},{y - 18} L{x + 20},{y + 6} Z", spike, LW_DETAIL)
          for x, y in ((302, 246), (326, 268), (344, 296))),
        *_suit(paint),
        _path("M160,112 Q200,96 240,112 L246,238 Q200,268 154,238 Z", _tint(base, 0.6)),
        *(_line(f"M158,{y} Q200,{y + 12} 242,{y}", LW_DETAIL) for y in (138, 164, 190, 216)),
        _path("M136,94 Q132,34 200,32 Q268,34 264,94 Q200,118 136,94 Z", paint),
        _path("M156,92 Q158,66 200,66 Q242,66 244,92 Q200,108 156,92 Z", SKIN, LW_DETAIL),
        *(_path(f"M{x},46 L{x + 10},24 L{x + 20},46 Z", spike, LW_DETAIL) for x in (160, 190, 220)),
        _ell(158, 60, 6, 6, "#ffffff", LW_DETAIL), _ell(242, 60, 6, 6, "#ffffff", LW_DETAIL),
    ]  # fmt: skip


def _astronaut(paint: str, base: str) -> list[str]:
    return [
        *_suit(paint), _ell(200, 74, 58, 18, SILVER), _ell(200, 72, 42, 10, _shade(base, 0.55)),
        _rect(152, 118, 96, 66, _tint(base, 0.6), 8), _rect(162, 128, 34, 20, "#3f6fb5", 3, LW_DETAIL),
        *(_ell(x, 138, 7, 7, c, LW_DETAIL) for x, c in ((212, RED), (232, GOLD))),
        _line("M164,164 L236,164 M164,173 L220,173", LW_DETAIL),
        _rect(120, 214, 160, 16, SILVER, 3, LW_DETAIL),
        *_both("M39,190 L99,224 L88,243 L29,208 Z", RED, LW_DETAIL),
        *_both("M97,318 L194,318 L192,348 L94,348 Z", SILVER),
        _star(270, 116, 11, GOLD),
    ]  # fmt: skip


def _knight(paint: str, base: str) -> list[str]:
    mail = [_line(f"M{x},{y} q5,7 10,0", 1.6, stroke="#6b7078")
            for x in (70, 88, 106, 284, 302, 320) for y in (140, 158, 176, 194)]  # fmt: skip
    return [
        *_suit(SILVER), *mail,
        _path("M140,78 Q200,108 260,78 L282,316 L200,336 L118,316 Z", paint),
        _light("M146,86 L166,92 L156,320 L126,314 Z"), _dim("M254,86 L236,92 L248,322 L274,314 Z"),
        _path("M200,112 L248,122 Q246,178 200,204 Q154,178 152,122 Z", GOLD),
        _line("M200,116 L200,200 M154,146 L246,146", 8, stroke=_shade(base, 0.2)),
        *_belt(222, 128, 272, "#7a4a24"),
        _path("M142,84 Q136,28 200,28 Q264,28 258,84 Q200,106 142,84 Z", SILVER),
        _path("M160,58 L240,58 L236,72 L164,72 Z", DARK, LW_DETAIL),
    ]  # fmt: skip


def _ghost(paint: str, base: str) -> list[str]:
    d = (
        "M200,32 C282,32 312,108 322,190 L356,300 L336,350 Q308,322 282,350 Q254,324 228,350 "
        "Q200,324 172,350 Q146,324 118,350 Q92,322 64,350 L44,300 L78,190 C88,108 118,32 200,32 Z"
    )
    face = _on(base)
    return [
        _path(d, paint), _light("M140,62 C104,100 98,190 78,300 L112,320 C124,220 124,120 160,54 Z"),
        _dim("M268,64 C302,110 312,220 336,326 L300,330 C292,230 280,130 246,48 Z", 0.1),
        _ell(166, 122, 16, 24, face), _ell(234, 122, 16, 24, face), _ell(200, 180, 18, 24, face),
        _line("M130,240 L118,320 M200,240 L200,318 M270,240 L282,320", LW_DETAIL),
    ]  # fmt: skip


def _pumpkin(paint: str, base: str) -> list[str]:
    body = ("M200,84 C300,64 366,140 362,222 C358,310 290,352 200,344 C110,352 42,310 38,222 "
            "C34,140 100,64 200,84 Z")  # fmt: skip
    return [
        _path(body, paint),
        _light("M112,98 C64,132 50,206 68,276 L100,304 C82,226 92,148 140,92 Z"),
        _dim("M288,98 C336,132 350,206 332,276 L300,304 C318,226 308,148 260,92 Z"),
        _line("M150,86 C96,150 96,280 150,342 M250,86 C304,150 304,280 250,342 M200,90 L200,342", 3,
              ' stroke-opacity=".5"', _shade(base, 0.45)),
        *_both("M122,196 L160,150 L178,200 Z", DARK), _path("M200,204 L214,228 L186,228 Z", DARK),
        _path("M104,246 L134,258 L148,246 L166,264 L184,254 L200,268 L216,254 L234,264 L252,246 "
              "L266,258 L296,246 Q260,316 200,314 Q140,316 104,246 Z", DARK),
        *_both("M196,74 C168,44 120,56 112,92 Q136,86 150,106 Q172,90 196,100 Z", LEAF),
        _rect(186, 34, 28, 48, "#6b7a2f", 6),
    ]  # fmt: skip


def _bee(paint: str, base: str) -> list[str]:
    wing = "M150,110 C96,30 22,60 40,132 C52,184 120,178 156,150 Z"
    body = "M200,78 C288,78 320,150 316,222 C312,302 256,350 200,352 C144,350 88,302 84,222 C80,150 112,78 200,78 Z"  # fmt: skip
    band = _shade(base, 0.8) if _on(base) == DARK else "#f2c230"
    return [
        *_both(wing, "#e8f1f8"), _line("M60,96 Q104,120 146,136 M340,96 Q296,120 254,136", LW_DETAIL),
        _path(body, paint),
        *(_path(f"M{200 - w},{y} Q200,{y + 18} {200 + w},{y} L{200 + v},{y + 30} "
                f"Q200,{y + 48} {200 - v},{y + 30} Z", band, LW_DETAIL)
          for y, w, v in ((136, 101, 111), (198, 116, 115), (260, 108, 92))),
        _light("M142,96 C104,130 96,220 116,300 L140,324 C132,230 138,140 174,86 Z"),
        _dim("M258,96 C296,130 304,220 284,300 L260,324 C268,230 262,140 226,86 Z"),
        _line("M176,82 Q168,54 146,44 M224,82 Q232,54 254,44", 4),
        _ell(144, 42, 10, 10, base), _ell(256, 42, 10, 10, base),
    ]  # fmt: skip


def _vampire(paint: str, base: str) -> list[str]:
    return [
        _path("M126,96 L274,96 L362,338 Q200,366 38,338 Z", paint),
        _path("M150,96 L250,96 L300,346 Q200,356 100,346 Z", RED if base != RED else DARK),
        _path("M154,96 L246,96 L254,250 L200,274 L146,250 Z", BONE),
        *_both("M154,96 L186,100 L200,170 L200,274 L146,250 Z", DARK),
        *(_ell(200, y, 5, 5, GOLD, LW_DETAIL) for y in (194, 218, 242)),
        _light("M126,104 L142,104 L82,336 L50,334 Z"), _dim("M274,104 L260,104 L318,336 L350,334 Z"),
        *_both("M160,112 L92,30 Q104,86 128,126 Z", paint),
        *_both("M200,112 L166,98 L166,128 Z", RED),
    ]  # fmt: skip


def _hooded_cape(paint: str, base: str) -> list[str]:
    return [
        _path("M136,122 C88,160 52,260 40,340 Q200,368 360,340 C348,260 312,160 264,122 Z", paint),
        _path("M192,132 L208,132 L232,354 L168,354 Z", _shade(base, 0.5), LW_DETAIL),
        _light("M132,134 C96,176 66,270 58,338 L96,344 C102,270 122,190 154,136 Z"),
        _dim("M268,134 C304,176 334,270 342,338 L306,344 C300,270 278,190 246,136 Z"),
        _line("M138,180 L116,344 M262,180 L284,344", LW_DETAIL, ' stroke-opacity=".45"'),
        _path("M200,30 C124,32 116,100 134,138 Q200,166 266,138 C284,100 276,32 200,30 Z", paint),
        _path("M200,54 C152,56 150,108 162,136 Q200,150 238,136 C250,108 248,56 200,54 Z",
              _shade(base, 0.6)),
        _line("M196,150 Q178,170 184,196 M204,150 Q222,170 216,196", 4, stroke=GOLD),
    ]  # fmt: skip


def _satin_cape(paint: str, base: str) -> list[str]:
    star = GOLD if _on(base) == "#ffffff" else RED
    return [
        _path("M146,72 C104,150 58,260 36,336 Q78,356 118,338 Q160,362 200,340 Q240,362 282,338 "
              "Q322,356 364,336 C342,260 296,150 254,72 Z", paint),
        _light("M144,92 C112,160 72,260 58,334 L92,340 C104,260 130,170 164,92 Z", 0.28),
        _dim("M256,92 C288,160 328,260 342,334 L308,340 C296,260 270,170 236,92 Z"),
        _line("M160,96 L118,336 M200,96 L200,150 M240,96 L282,336", LW_DETAIL,
              ' stroke-opacity=".5"'),
        _star(200, 224, 58, star),
        _path("M138,66 Q200,96 262,66 L254,40 Q200,66 146,40 Z", _shade(base, 0.3)),
        _ell(200, 78, 9, 9, GOLD, LW_DETAIL),
    ]  # fmt: skip


THEMES = {
    "witch": _witch, "vampire": _vampire, "skeleton": _skeleton, "ghost": _ghost,
    "pumpkin": _pumpkin, "pirate": _pirate, "wizard": _wizard, "knight": _knight,
    "superhero": _superhero, "princess": _princess, "dinosaur": _dinosaur,
    "astronaut": _astronaut, "bee": _bee, "hooded cape": _hooded_cape, "satin cape": _satin_cape,
}  # fmt: skip


def costume(paint: str, fill: Fill, label: str | None, theme: str = "witch") -> list[str]:
    """A costume laid flat, with the parts its ``theme`` is known by."""
    return _label(THEMES[theme](paint, fill.base), label)


# -- masks --------------------------------------------------------------------------------------


def _strap(y: float) -> str:
    return _line(f"M58,{y} Q34,{y + 10} 30,{y + 46} M342,{y} Q366,{y + 10} 370,{y + 46}", 5,
                 stroke="#8a8f98")  # fmt: skip


def _eyes(y: float, rx: float = 26, ry: float = 15) -> list[str]:
    return [_ell(144, y, rx, ry, "#ffffff"), _ell(256, y, rx, ry, "#ffffff")]


_FACE = "M200,40 C296,40 344,104 340,190 C336,280 270,348 200,352 C130,348 64,280 60,190 C56,104 104,40 200,40 Z"  # fmt: skip
_FACE_LIT = [
    _light("M126,66 C76,106 72,220 124,304 L152,326 C106,226 108,120 160,52 Z"),
    _dim("M280,70 C326,112 328,222 276,304 L248,326 C296,226 294,122 246,52 Z", 0.12),
]


def _art_mask(paint: str, base: str) -> list[str]:
    return [
        _strap(180), _path(_FACE, paint), *_FACE_LIT, *_eyes(168),
        _line("M112,136 Q144,116 176,136 M224,136 Q256,116 288,136", 4),
        _line("M200,160 L184,232 Q200,246 216,232", 4),
        _path("M150,276 Q176,258 200,270 Q224,258 250,276 Q200,308 150,276 Z", _shade(base, 0.12)),
        _line("M150,276 Q200,284 250,276", LW_DETAIL),
    ]  # fmt: skip


def _cat_mask(paint: str, base: str) -> list[str]:
    ear = "M72,150 L70,36 L166,74 Z"
    return [
        _strap(190), *_both(ear, paint), *_both("M90,118 L90,66 L136,82 Z", "#f2a1b8", LW_DETAIL),
        _path("M200,72 C300,70 350,140 340,214 C330,300 262,344 200,346 C138,344 70,300 60,214 "
              "C50,140 100,70 200,72 Z", paint),
        _light("M124,96 C80,140 78,240 128,306 L154,322 C112,240 112,150 158,82 Z"),
        _dim("M280,96 C322,140 324,240 272,306 L246,322 C290,240 290,150 242,82 Z", 0.12),
        *_both("M108,190 Q142,150 180,196 Q142,220 108,190 Z", "#ffffff"),
        _path("M182,240 L218,240 L200,262 Z", "#f2a1b8"),
        _line("M200,262 Q198,288 166,286 M200,262 Q202,288 234,286", 4, stroke=_on(base)),
        _line("M150,256 L84,244 M150,268 L86,276 M250,256 L316,244 M250,268 L314,276", 3,
              stroke=_on(base)),
    ]  # fmt: skip


def _wolf_mask(paint: str, base: str) -> list[str]:
    pale = _tint(base, 0.6)
    return [
        _strap(180), *_both("M74,150 L88,32 L172,92 Z", paint),
        *_both("M96,116 L104,64 L142,94 Z", _shade(base, 0.45), LW_DETAIL),
        _path("M200,80 L286,96 L352,186 L318,204 L334,246 L292,250 L252,322 L200,352 L148,322 "
              "L108,250 L66,246 L82,204 L48,186 L114,96 Z", paint),
        _light("M118,104 L68,184 L98,200 L112,244 L140,250 L132,190 L156,96 Z"),
        _dim("M282,104 L332,184 L302,200 L288,244 L260,250 L268,190 L244,96 Z"),
        _path("M168,216 L232,216 L246,300 L200,336 L154,300 Z", pale),
        *_both("M112,186 L178,206 L150,220 L122,210 Z", GOLD),
        _path("M178,238 L222,238 L200,268 Z", DARK), _line("M200,268 L200,300 M168,296 L200,300 L232,296", 4),
        *_both("M178,300 L186,318 L192,301 Z", "#ffffff", LW_DETAIL),
    ]  # fmt: skip


def _skull_mask(paint: str, base: str) -> list[str]:
    hole = _on(base)
    return [
        _strap(170),
        _path("M200,36 C300,36 350,108 340,190 C336,226 312,244 286,250 L280,340 Q200,358 120,340 "
              "L114,250 C88,244 64,226 60,190 C50,108 100,36 200,36 Z", paint),
        _light("M124,64 C76,106 74,190 118,236 L140,240 C108,180 112,110 158,50 Z"),
        _dim("M276,64 C324,106 326,190 282,236 L260,240 C292,180 288,110 242,50 Z", 0.12),
        _ell(144, 168, 38, 40, hole), _ell(256, 168, 38, 40, hole),
        _path("M200,206 L220,248 L200,240 L180,248 Z", hole),
        _path("M130,280 L270,280 L268,312 L132,312 Z", "#ffffff", LW_DETAIL),
        _line("M130,296 L270,296 M158,280 L158,312 M186,280 L186,312 M214,280 L214,312 "
              "M242,280 L242,312", LW_DETAIL),
    ]  # fmt: skip


def _venetian_mask(paint: str, base: str) -> list[str]:
    plumes = ["M196,150 C150,110 142,60 164,32 C196,54 212,104 208,150 Z",
              "M204,150 C196,96 214,46 246,34 C262,72 246,118 218,152 Z",
              "M214,152 C230,104 268,66 304,64 C304,106 268,140 226,160 Z"]  # fmt: skip
    return [
        *(_path(d, c) for d, c in zip(plumes, (_tint(base, 0.45), base, _tint(base, 0.25)), strict=True)),
        _line("M180,60 Q194,100 202,148 M238,62 Q222,104 212,150 M284,84 Q250,112 220,154", 2),
        _path("M200,176 C160,124 76,116 30,150 C36,238 78,310 142,306 C176,304 190,276 200,254 "
              "C210,276 224,304 258,306 C322,310 364,238 370,150 C324,116 240,124 200,176 Z", paint),
        _light("M44,158 C54,220 82,276 124,292 C92,250 76,200 78,142 Z"),
        _dim("M356,158 C346,220 318,276 276,292 C308,250 324,200 322,142 Z"),
        *_both("M86,208 Q128,172 170,214 Q128,246 86,208 Z", "#ffffff"),
        _line("M46,164 C92,140 156,150 200,200 C244,150 308,140 354,164", 5, stroke=GOLD),
        *(_ell(x, y, 5, 5, GOLD, LW_DETAIL) for x, y in ((100, 262), (128, 276), (272, 276), (300, 262))),
        _ell(200, 180, 12, 14, RED if base != RED else GOLD),
    ]  # fmt: skip


def _robot_mask(paint: str, base: str) -> list[str]:
    return [
        _strap(180), _line("M200,72 L200,44", 6), _ell(200, 38, 10, 10, RED),
        _rect(44, 150, 28, 76, SILVER), _rect(328, 150, 28, 76, SILVER),
        _rect(66, 68, 268, 276, paint, 30),
        _light("M84,96 Q86,84 100,82 L136,82 L120,330 L98,330 Q84,328 84,314 Z"),
        _dim("M316,96 Q314,84 300,82 L272,82 L286,330 L302,330 Q316,328 316,314 Z"),
        _rect(94, 126, 212, 72, _shade(base, 0.55), 20), *_eyes(162, 28, 20),
        _rect(116, 246, 168, 50, SILVER, 8),
        _line("M144,246 L144,296 M172,246 L172,296 M200,246 L200,296 M228,246 L228,296 "
              "M256,246 L256,296", LW_DETAIL),
        *(_ell(x, y, 6, 6, SILVER, LW_DETAIL) for x, y in ((90, 92), (310, 92), (90, 320), (310, 320))),
    ]  # fmt: skip


MASKS = {
    "blank face": _art_mask, "cat": _cat_mask, "wolf": _wolf_mask, "skull": _skull_mask,
    "venetian": _venetian_mask, "robot": _robot_mask,
}  # fmt: skip


def costume_mask(paint: str, fill: Fill, label: str | None, style: str = "blank face") -> list[str]:
    """A mask seen from the front, its eye holes showing the paper behind."""
    return _label(MASKS[style](paint, fill.base), label)


# -- accessories on a hang card -----------------------------------------------------------------


def _card() -> list[str]:
    """The printed backing card an accessory hangs on."""
    return [
        _rect(52, 30, 296, 322, CARD, 14), _light("M66,34 L150,34 L74,240 L56,240 L56,44 Z", 0.35),
        _dim("M344,120 L344,348 L250,348 Z", 0.06),
        _path("M176,44 L224,44 Q232,50 224,56 L176,56 Q168,50 176,44 Z", "#ffffff", LW_DETAIL),
    ]  # fmt: skip


def _cat_ears(paint: str, base: str) -> list[str]:
    return [*_both("M92,196 L104,82 L182,150 Z", paint),
            *_both("M108,170 L116,112 L158,148 Z", "#f2a1b8", LW_DETAIL)]  # fmt: skip


def _bunny_ears(paint: str, base: str) -> list[str]:
    return [*_both("M130,168 C84,110 92,66 124,64 C162,66 178,112 172,154 Z", paint),
            *_both("M138,148 C112,112 112,86 126,84 C146,88 156,118 156,142 Z", "#f2a1b8", LW_DETAIL)]  # fmt: skip


def _devil_horns(paint: str, base: str) -> list[str]:
    horn = "M100,190 C78,140 90,96 132,74 C124,112 140,138 166,152 Z"
    shine = "M102,164 C94,136 104,112 118,98"
    return [*_both(horn, paint), _highlight(shine, 5, 0.5), _highlight(_mirror(shine), 5, 0.3)]


def _unicorn(paint: str, base: str) -> list[str]:
    return [
        *_both("M104,184 L112,112 L160,154 Z", paint),
        _path("M178,152 L200,62 L222,152 Z", GOLD),
        _line("M184,132 L214,122 M189,110 L209,102 M194,90 L204,86", 3),
    ]  # fmt: skip


def _flowers() -> list[str]:
    row = ((160, "#f2a1b8"), (240, "#a9cbe8"), (182, "#f7e39a"), (218, "#f2a1b8"))
    return [_ell(x, 152, 15, 13, c, LW_DETAIL) for x, c in row]


def _antlers(paint: str, base: str) -> list[str]:
    d = ("M138,164 L126,128 L92,122 L92,108 L120,112 L108,76 L122,70 L136,108 L152,84 L164,92 "
         "L144,124 L158,154 Z")  # fmt: skip
    return [
        *_both(d, paint),
        *_both("M104,196 Q72,184 74,160 Q102,158 118,180 Z", _tint(base, 0.35)),
    ]


def _boppers(paint: str, base: str) -> list[str]:
    return [
        _line("M150,160 q-14,-12 0,-20 q12,-10 -4,-20 q-10,-6 -6,-14 M250,160 q14,-12 0,-20 "
              "q-12,-10 4,-20 q10,-6 6,-14", 4, stroke=SILVER),
        _ell(138, 92, 27, 27, paint), _ell(262, 92, 27, 27, paint),
        _highlight("M124,86 Q128,76 138,74", 5, 0.6), _highlight("M248,86 Q252,76 262,74", 5, 0.6),
        _ell(138, 94, 9, 11, "#ffffff", LW_DETAIL), _ell(262, 94, 9, 11, "#ffffff", LW_DETAIL),
        _ell(138, 96, 4, 5, DARK, 1), _ell(262, 96, 4, 5, DARK, 1),
    ]  # fmt: skip


HEADBANDS = {
    "cat ears": _cat_ears, "bunny ears": _bunny_ears, "devil horns": _devil_horns,
    "unicorn": _unicorn, "reindeer antlers": _antlers, "alien boppers": _boppers,
}  # fmt: skip
_BAND = "M84,326 C66,200 126,146 200,146 C274,146 334,200 316,326"


def novelty_headband(paint: str, fill: Fill, label: str | None, style: str = "cat ears") -> list[str]:  # fmt: skip
    """A headband on its card: the band in the color, and what stands on it."""
    band = [_line(_BAND, 23), _line(_BAND, 18, stroke=fill.base),
            _highlight("M88,280 C86,206 134,158 196,152", 4, 0.45)]  # fmt: skip
    front = _flowers() if style == "unicorn" else []  # they sit on the band, not behind it
    return _label([*_card(), *HEADBANDS[style](paint, fill.base), *band, *front], label)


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
#: The strands drawn on a cut's left half.
_STRANDS = {
    "handlebar": "M190,192 Q160,184 132,204 M190,204 Q156,204 124,224",
    "walrus": "M186,160 Q134,172 104,240 M190,180 Q150,196 130,252 M194,200 Q170,214 160,252",
    "chevron": "M190,176 Q148,186 116,222 M192,196 Q160,200 132,222",
    "horseshoe": "M186,156 Q122,158 112,216 L110,300 M188,176 Q134,176 124,216 L122,300",
}


def fake_mustache(paint: str, fill: Fill, label: str | None, style: str = "handlebar") -> list[str]:
    """A stick-on mustache on its card, cut by ``style``."""
    strand, out = _on(fill.base), _card()
    out += _both(_CUTS[style], paint, LW)
    for d in (_STRANDS[style], _mirror(_STRANDS[style])):
        out.append(_line(d, 2.4, ' stroke-opacity=".55"', strand))
    out.append(_line("M72,92 L328,92", 2, ' stroke-dasharray="6 6"', INK))
    return _label(out, label)


SHAPES = {
    "costume": costume,
    "costume_mask": costume_mask,
    "novelty_headband": novelty_headband,
    "fake_mustache": fake_mustache,
}
register(SHAPES)
