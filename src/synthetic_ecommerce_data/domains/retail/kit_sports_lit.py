"""The shapes of :mod:`kit_sports` that are drawn textured (gen#1202, slice 6), and the helpers
the two modules share.

The sleeping bag, badminton set, yoga block, foam roller, batting helmet, football, tent, bike
helmet, baseball glove and swimming goggles are lit from the upper left, with a highlight and a
ground shadow. Eight fill half of the product area; a badminton set for two and the goggles hold
a named floor (docs/retail-prototype/helmets-camp-fill-1202.md). :mod:`kit_sports` registers
them with its other shapes, and its table says what each draws.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _ellipse_d, _shadow
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The gradient the textured drawings are lit by (gen#1202).
LIGHT = "sports-light"
#: The raised bumps a ``grid`` foam roller draws, as columns x rows.
BUMP_COLUMNS, BUMP_ROWS = 4, 3
POLE = "#8d949c"
FABRIC_DARK = "#3a3f46"
PAPER2 = "#f4f4ee"


def _rect(
    x: float, y: float, w: float, h: float, fill: str, r: float = 6, width: float = LW
) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _label(out: list[str], label: str | None) -> list[str]:
    if label:
        out += _panel(264, 350, 100, 28, label, 16)
    return out


def tent(paint: str, fill: Fill, label: str | None, style: str = "dome") -> list[str]:
    """A tent seen from a front corner on a ground shadow, lit from the upper left: a ``dome``
    (a round flysheet over crossed poles, a D door and a vent) or a ``tunnel`` (a tall front arch
    and a body that falls away over its hoops, a door in the arch); guy lines out to the pegs."""
    dark = _shade(fill.base, 0.35)
    side = _shade(fill.base, 0.16)
    if style.lower() == "tunnel":
        return _label(
            [
                _light(LIGHT),
                _shadow(200, 346, 186),
                *_shaded(
                    "M140,68 L300,122 Q384,148 384,252 L384,342 L248,342 Q250,92 140,68 Z",
                    side,
                    LIGHT,
                ),
                *_shaded("M16,342 Q14,88 140,68 Q250,92 248,342 Z", paint, LIGHT),
                _line(
                    "M222,96 Q312,118 314,342 M300,122 Q372,150 370,342", 6, ' class="hoop"', dark
                ),
                _path("M66,342 Q66,168 136,148 Q200,168 200,342 Z", dark, 2.4, ' class="door"'),
                _line("M136,150 L136,342", 2, ' stroke-dasharray="5 4" stroke-opacity=".7"'),
                _line(
                    "M16,342 L2,360 M384,342 L398,360 M140,68 L110,30", 1.6, ' stroke-opacity=".6"'
                ),
                _highlight("M44,236 Q52,116 124,86", 8, 0.5),
            ],
            label,
        )
    return _label(
        [
            _light(LIGHT),
            _shadow(200, 346, 186),
            *_shaded(
                "M20,342 Q46,318 56,262 C68,126 128,52 200,50 C272,52 332,126 344,262 Q354,318 380,342 Z",
                paint,
                LIGHT,
            ),
            *_shaded(
                "M200,50 C272,52 332,126 344,262 Q354,318 380,342 L272,342 Q268,170 200,50 Z",
                side,
                LIGHT,
            ),
            _line(
                "M36,336 C70,150 130,58 200,50 M364,336 C330,150 270,58 200,50 M74,180 Q200,118 326,180",
                4,
                ' class="pole"',
                POLE,
            ),
            _path("M88,342 Q88,196 172,160 Q206,180 214,342 Z", dark, 2.4, ' class="door"'),
            _line("M172,162 Q196,250 194,342", 2, ' stroke-dasharray="5 4" stroke-opacity=".7"'),
            _path(_ellipse_d(248, 108, 20, 12), dark, 2, ' class="vent"'),
            _line(
                "M20,342 L4,362 M380,342 L396,362 M56,262 L8,300 M344,262 L392,300",
                1.6,
                ' stroke-opacity=".6"',
            ),
            _highlight("M80,232 Q92,130 160,80", 8, 0.5),
        ],
        label,
    )


def sleeping_bag(paint: str, fill: Fill, label: str | None, style: str = "mummy") -> list[str]:
    """A sleeping bag half unrolled on a ground shadow, lit from the upper left: its foot still
    rolled under two compression straps at the back, its quilted body laid out toward the
    viewer, and a zip down one side. A ``mummy`` tapers to the foot and ends in a drawn hood;
    a ``rectangular`` bag is square-cut, one top corner folded back to show its lining."""
    lining = _tint(fill.base, 0.55)
    dark = _shade(fill.base, 0.3)
    if style.lower() == "rectangular":
        return _label(
            [
                _light(LIGHT),
                _shadow(200, 350, 176),
                *_shaded(
                    "M70,120 L330,120 L352,330 Q352,346 336,346 L64,346 Q48,346 48,330 Z",
                    paint,
                    LIGHT,
                ),
                _line(
                    "M64,178 L336,178 M58,236 L342,236 M52,292 L348,292",
                    2,
                    ' class="baffle" stroke-opacity=".35"',
                    dark,
                ),
                _path(
                    "M236,346 L352,240 L352,330 Q352,346 336,346 Z", lining, 2.4, ' class="lining"'
                ),
                _line("M330,120 L346,280", 2.4, ' class="zip" stroke-dasharray="6 5"'),
                *_shaded(
                    "M60,40 L340,40 Q374,40 374,88 Q374,136 340,136 L60,136 Q26,136 26,88 Q26,40 60,40 Z",
                    paint,
                    LIGHT,
                ),
                _path(_ellipse_d(60, 88, 32, 46), lining, 2.4),
                _line("M60,58 Q84,70 80,94 Q74,116 56,110 Q42,100 52,86", 2, "", dark),
                _path("M120,38 L144,38 L144,138 L120,138 Z", FABRIC_DARK, 2, ' class="strap"'),
                _path("M262,38 L286,38 L286,138 L262,138 Z", FABRIC_DARK, 2, ' class="strap"'),
                _highlight("M110,60 L330,60", 7, 0.45),
                _highlight("M82,150 L72,300", 7, 0.4),
            ],
            label,
        )
    return _label(
        [
            _light(LIGHT),
            _shadow(200, 350, 170),
            *_shaded(
                "M96,116 L304,116 Q340,180 352,236 Q362,284 318,314 Q280,352 200,352 Q120,352 82,314 Q38,284 48,236 Q60,180 96,116 Z",
                paint,
                LIGHT,
            ),
            _line(
                "M86,170 Q200,184 314,170 M66,226 Q200,244 334,226",
                2,
                ' class="baffle" stroke-opacity=".35"',
                dark,
            ),
            _path(_ellipse_d(200, 304, 80, 36), lining, 2.4, ' class="hood"'),
            _path(_ellipse_d(200, 308, 54, 21), dark, 2),
            _line("M112,300 Q200,252 288,300", 2, ' stroke-dasharray="3 4"', dark),
            _line("M304,116 Q340,200 326,280", 2.4, ' class="zip" stroke-dasharray="6 5"'),
            *_shaded(
                "M94,36 L306,36 Q340,36 340,82 Q340,128 306,128 L94,128 Q60,128 60,82 Q60,36 94,36 Z",
                paint,
                LIGHT,
            ),
            _path(_ellipse_d(94, 82, 30, 44), lining, 2.4),
            _line("M94,52 Q116,64 112,86 Q106,108 90,102 Q78,92 86,80", 2, "", dark),
            _path("M150,34 L172,34 L172,130 L150,130 Z", FABRIC_DARK, 2, ' class="strap"'),
            _path("M252,34 L274,34 L274,130 L252,130 Z", FABRIC_DARK, 2, ' class="strap"'),
            _highlight("M120,54 L296,54", 7, 0.45),
            _highlight("M82,170 Q64,220 62,280", 7, 0.4),
        ],
        label,
    )


def foam_roller(paint: str, fill: Fill, label: str | None, texture: str = "smooth") -> list[str]:
    """A foam roller lying on its side on a ground shadow, its near end toward the viewer and
    lit from the upper left: ``smooth`` (a glossy skin) or a ``grid`` of raised bumps
    (:data:`BUMP_COLUMNS` x :data:`BUMP_ROWS`, one ``class="bump"`` group each); the end shows
    its hollow core."""
    dark = _shade(fill.base, 0.3)
    out = [
        _light(LIGHT),
        _shadow(196, 320, 182),
        *_shaded("M58,112 L318,112 L318,308 L58,308 Q16,308 16,210 Q16,112 58,112 Z", paint, LIGHT),
    ]
    if texture.lower() == "grid":
        for col in range(BUMP_COLUMNS):
            for row in range(BUMP_ROWS):
                x, y = 76 + col * 60, 150 + row * 60
                out.append(
                    f'<g class="bump">{_path(_ellipse_d(x, y, 15, 16), _shade(fill.base, 0.18), 1.6)}{_highlight(f"M{x - 9},{y - 6} Q{x - 6},{y - 12} {x},{y - 13}", 3, 0.5)}</g>'
                )
    else:
        out.append(_line("M40,150 L318,150 M30,272 L318,272", 1.6, ' stroke-opacity=".25"', dark))
    out += [
        *_shaded(_ellipse_d(318, 210, 60, 98), _tint(fill.base, 0.25), LIGHT),
        _path(_ellipse_d(318, 210, 22, 36), dark, 2.4, ' class="core"'),
        _highlight("M56,132 L296,132", 8, 0.5),
    ]
    return _label(out, label)


def yoga_block(paint: str, fill: Fill, label: str | None, material: str = "foam") -> list[str]:
    """A yoga block seen from a front corner on a ground shadow, lit from the upper left: its
    top, its long face and its end, with rounded edges; ``cork`` is flecked and matte, ``foam``
    has a gloss line and a pressed grip texture on top."""
    top = _tint(fill.base, 0.3)
    end = _shade(fill.base, 0.3)
    out = [
        _light(LIGHT),
        _shadow(200, 346, 178),
        *_shaded("M36,180 L116,94 L370,94 L290,180 Z", top, LIGHT),
        *_shaded(
            "M290,180 L370,94 L370,250 Q370,262 362,270 L300,338 Q290,346 290,332 Z", end, LIGHT
        ),
        *_shaded(
            "M36,180 L290,180 L290,332 Q290,346 276,346 L50,346 Q36,346 36,332 Z", paint, LIGHT
        ),
    ]
    if material.lower() == "cork":
        flecks = (
            (66, 214),
            (110, 250),
            (170, 212),
            (226, 280),
            (84, 310),
            (196, 322),
            (250, 226),
            (140, 290),
            (160, 130),
            (240, 114),
            (300, 140),
            (320, 220),
            (340, 170),
        )
        out.append(
            _line(
                " ".join(f"M{x},{y} l6,2" for x, y in flecks),
                4,
                ' class="fleck" stroke-opacity=".55"',
                "#6e4424",
            )
        )
    else:
        out += [
            _line(
                " ".join(f"M{x},{y} l10,0" for x in range(110, 330, 36) for y in (116, 136, 156)),
                3,
                ' class="grip" stroke-opacity=".25"',
            ),
            _highlight("M54,198 L272,198", 7, 0.5),
        ]
    out.append(_highlight("M42,176 L118,98", 5, 0.5))
    return _label(out, label)


def baseball_glove(
    paint: str, fill: Fill, label: str | None, position: str = "infield"
) -> list[str]:
    """A baseball glove from the palm side on a ground shadow, lit from the upper left: four
    laced fingers, a thumb, a padded pocket and a heel; the ``infield`` web is a short laced
    basket, the ``outfield`` web a taller trapeze (one ``class="web"`` each)."""
    dark = _shade(fill.base, 0.35)
    pocket = _tint(fill.base, 0.18)
    lace = _shade(fill.base, 0.5)
    hand = (
        "M118,356 Q62,300 70,226 L80,132 Q84,98 112,100 Q134,104 134,132 L140,112 Q146,52 178,52 "
        "Q206,54 206,92 L212,74 Q222,34 254,38 Q282,44 278,84 L282,98 Q296,70 324,78 Q348,90 340,128 "
        "L326,212 Q332,290 296,338 Q270,360 222,362 L150,362 Q130,362 118,356 Z"
    )
    out = [
        _light(LIGHT),
        _shadow(206, 352, 168),
        *_shaded("M96,252 Q30,236 18,172 Q14,140 40,138 Q64,140 78,170 L104,218 Z", dark, LIGHT),
        *_shaded(hand, paint, LIGHT),
        _line(
            "M134,132 L144,236 M206,92 L206,232 M278,84 L268,232",
            2.4,
            ' class="seam" stroke-opacity=".5"',
            dark,
        ),
        _path(
            "M128,240 Q206,214 290,240 Q300,300 252,330 Q206,346 162,330 Q116,300 128,240 Z",
            pocket,
            2.4,
            ' class="pocket"',
        ),
        _line(
            "M112,106 L82,320 M340,128 L314,300", 3, ' class="lace" stroke-dasharray="7 6"', lace
        ),
        _line("M150,346 Q206,366 262,346", 3, ' stroke-dasharray="7 6"', lace),
    ]
    if position.lower() == "outfield":
        out += [
            _path("M70,150 L104,64 L148,74 L130,170 Z", lace, 2.4, ' class="web"'),
            _line(
                "M78,128 L136,140 M88,104 L140,116 M96,82 L144,94 M100,70 L126,164",
                2,
                ' stroke-opacity=".6"',
                pocket,
            ),
        ]
    else:
        out += [
            _path("M76,146 L94,98 L138,108 L132,160 Z", lace, 2.4, ' class="web"'),
            _line("M84,126 L134,136 M100,102 L122,154", 2, ' stroke-opacity=".6"', pocket),
        ]
    out += [
        _highlight("M98,230 Q92,170 108,120", 7, 0.45),
        _highlight("M156,96 Q166,70 184,64", 6, 0.5),
    ]
    return _label(out, label)


def batting_helmet(paint: str, fill: Fill, label: str | None, flaps: str = "single") -> list[str]:
    """A batting helmet from the side on a ground shadow, its glossy shell lit from the upper
    left: a dome with air vents and a bill at the front, its ear flap (``class="flap"``) curving
    down over the ear on the near side, with an ear hole; ``double`` flaps show the far one
    under the bill too."""
    dark = _shade(fill.base, 0.35)
    out = [_light(LIGHT), _shadow(196, 352, 170)]
    if flaps.lower() == "double":
        out += [
            _path(
                "M286,254 Q330,262 334,312 Q330,346 296,348 L270,348 Z", dark, 3.0, ' class="flap"'
            ),
            f'<path d="M286,254 Q330,262 334,312 Q330,346 296,348 L270,348 Z" fill="url(#{LIGHT})"/>',
        ]
    shell = (
        "M34,254 C26,114 110,40 206,40 C302,40 356,110 354,206 L350,238 Q330,246 300,250 "
        "Q290,300 260,340 Q246,352 222,352 L128,352 Q96,350 86,320 Q78,286 50,276 Q34,270 34,254 Z"
    )
    out += [
        *_shaded(shell, paint, LIGHT),
        _line(
            "M86,320 Q70,262 150,248 Q240,236 300,250",
            2.4,
            ' class="flap" stroke-opacity=".55"',
            dark,
        ),
        *_shaded("M294,232 Q354,220 398,250 Q392,270 360,274 L298,262 Z", dark, LIGHT),
        _path(_ellipse_d(176, 298, 28, 24), dark, 2.4, ' class="ear"'),
        _line(
            " ".join(
                f"M{x},{y} l.1,0"
                for x, y in ((158, 288), (176, 282), (194, 288), (164, 308), (188, 308), (176, 314))
            ),
            5,
            ' stroke-opacity=".8"',
            INK,
        ),
        _path(_ellipse_d(150, 92, 18, 8), dark, 2, ' class="vent"'),
        _path(_ellipse_d(230, 78, 18, 8), dark, 2, ' class="vent"'),
        _path(_ellipse_d(298, 114, 16, 8), dark, 2, ' class="vent"'),
        _highlight("M62,200 Q72,108 148,68", 9, 0.5),
    ]
    return _label(out, label)


def swim_goggles(paint: str, fill: Fill, label: str | None, lens: str = "clear") -> list[str]:
    """Swimming goggles lying on a ground shadow, seen from the front and a little above: the
    split silicone strap loops behind (one ``class="strap"`` band each side), two small lens
    cups in soft gaskets on a nose bridge, lit from the upper left; ``clear`` lenses are pale
    blue, ``mirrored`` ones dark with a sheen."""
    mirrored = lens.lower() == "mirrored"
    glass = "#4b5d78" if mirrored else "#cfe8f5"
    band = _shade(fill.base, 0.2)
    out = [
        _light(LIGHT),
        _shadow(200, 330, 172),
        _path(
            "M44,226 C30,120 120,58 200,58 C280,58 370,120 356,226 L336,224 C346,138 270,80 200,80 C130,80 54,138 64,224 Z",
            band,
            2.4,
            ' class="strap"',
        ),
        _path(
            "M50,250 C44,170 120,110 200,110 C280,110 356,170 350,250 L332,248 C334,184 270,132 200,132 C130,132 66,184 68,248 Z",
            band,
            2.4,
            ' class="strap"',
        ),
    ]
    for cx in (124, 276):
        out += [
            *_shaded(_ellipse_d(cx, 248, 78, 58), paint, LIGHT),
            _path(_ellipse_d(cx, 248, 64, 46), _tint(fill.base, 0.35), 2.4),
            *_shaded(_ellipse_d(cx, 248, 50, 34), glass, LIGHT, 2.4),
            _highlight(
                f"M{cx - 32},{240} Q{cx - 24},{222} {cx},{218}", 6, 0.75 if mirrored else 0.6
            ),
        ]
    out += [
        _path("M196,236 Q200,230 204,236 L204,258 Q200,252 196,258 Z", INK, 2),
        _highlight("M62,182 Q90,112 160,90", 6, 0.45),
    ]
    return _label(out, label)


#: The luminance under which a classic football's pentagons are drawn white, so they show on
#: a black ball (gen#1202).
PALE_BALL = 0.05


def _pentagon(cx: float, cy: float, r: float, turn: float, squash: float = 1.0) -> str:
    """A pentagon as path data, ``turn`` radians round, flattened toward the ball's rim by
    ``squash`` (1 is face on)."""
    pts = []
    for k in range(5):
        a = turn + k * 2 * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * squash))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def football(paint: str, fill: Fill, label: str | None, panels: str = "classic") -> list[str]:
    """A football on a ground shadow, lit from the upper left: ``classic`` black pentagon
    panels stitched to hexagons (one ``class="panel"`` each), or ``modern`` swirling thermal
    panels (``class="swirl"``)."""
    cx, cy, r = 200, 192, 162
    dark = _shade(fill.base, 0.6) if panels.lower() == "modern" else INK
    patch = PAPER2 if _luminance(fill.base) < PALE_BALL else INK
    out = [_light(LIGHT, 0.42), _shadow(200, 358, 140), *_shaded(_disk(cx, cy, r), paint, LIGHT)]
    if panels.lower() == "modern":
        swirls = (
            "M74,98 Q160,120 168,196 Q120,186 60,230 Q40,160 74,98 Z",
            "M230,46 Q250,130 320,150 Q350,110 336,88 Q290,50 230,46 Z",
            "M232,340 Q220,262 300,228 Q356,250 352,262 Q316,322 232,340 Z",
        )
        out += [_path(d, _tint(fill.base, 0.45), 2.4, ' class="swirl"') for d in swirls]
        out.append(
            _line(
                "M200,40 Q170,200 260,346 M48,196 Q200,170 356,214",
                2,
                ' class="seam" stroke-opacity=".45"',
                dark,
            )
        )
    else:
        out.append(_path(_pentagon(cx, cy, 52, -math.pi / 2), patch, 2, ' class="panel"'))
        for k in range(5):
            a = -math.pi / 2 + math.pi / 5 + k * 2 * math.pi / 5
            px, py = cx + 132 * math.cos(a), cy + 132 * math.sin(a)
            out.append(
                _path(_pentagon(px, py, 36, a + math.pi / 5, 0.8), patch, 2, ' class="panel"')
            )
            out.append(
                _line(
                    f"M{cx + 52 * math.cos(a - math.pi / 5):.1f},{cy + 52 * math.sin(a - math.pi / 5):.1f} L{cx + 100 * math.cos(a - math.pi / 5):.1f},{cy + 100 * math.sin(a - math.pi / 5):.1f}",
                    2,
                    ' class="seam" stroke-opacity=".5"',
                )
            )
    out.append(_highlight("M70,160 Q84,92 150,56", 11, 0.55))
    return _label(out, label)


def badminton_set(paint: str, fill: Fill, label: str | None, players: str = "2") -> list[str]:
    """A badminton set on a ground shadow, lit from the upper left: two or four light rackets
    (one ``class="racket"`` each: a strung oval head on a long thin shaft and a wrapped grip)
    fanned over a feather shuttlecock, and a tube of spare shuttles."""
    angles = (-36, -12, 12, 36) if players == "4" else (-20, 20)
    dark = _shade(fill.base, 0.35)
    strings = (
        " ".join(f"M{x},50 L{x},190" for x in range(166, 236, 12))
        + " "
        + " ".join(f"M150,{y} L250,{y}" for y in range(68, 182, 12))
    )
    out = [_light(LIGHT), _shadow(200, 352, 150)]
    for a in angles:
        out += [
            f'<g class="racket" transform="rotate({a} 200 340)">',
            _path(_ellipse_d(200, 120, 58, 74), "#eef1ec", 2),
            _line(strings, 1.2, ' stroke-opacity=".45"'),
            _path(_ellipse_d(200, 120, 58, 74) + " " + _ellipse_d(200, 120, 50, 66, 1), paint, 2),
            f'<path d="{_ellipse_d(200, 120, 58, 74)}" fill="url(#{LIGHT})"/>',
            _path("M190,192 L200,206 L210,192 L204,206 L196,206 Z", paint, 2),
            _path("M197,204 L203,204 L204,292 L196,292 Z", POLE, 1.6),
            _rect(191, 290, 18, 54, dark, 6, 2.4),
            _highlight("M150,110 Q154,70 186,52", 4, 0.6),
            "</g>",
        ]
    out += [
        *_shaded("M300,240 L366,240 L366,350 L300,350 Z", _tint(fill.base, 0.6), LIGHT),
        _path(_ellipse_d(333, 240, 33, 10), "#ffffff", 2),
    ]
    out += [
        _path("M170,334 L230,334 L216,302 L184,302 Z", "#f8f8f4", 2),
        _path(_ellipse_d(200, 342, 16, 11), INK, 2),
    ]
    return _label(out, label)


def _luminance(color: str) -> float:
    """The WCAG relative luminance of a ``#rrggbb`` color."""
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def bike_helmet(paint: str, fill: Fill, label: str | None, style: str = "road") -> list[str]:
    """A bike helmet from the side on a ground shadow, its shell lit from the upper left:
    ``road`` (a long sleek shell with swept vents), ``mountain`` (a deeper shell and a peak at
    the front, ``class="visor"``) or ``kids`` (a rounder shell with a fit dial at the back,
    ``class="dial"``); straps and a buckle under it."""
    kind = style.lower()
    dark = _shade(fill.base, 0.4)
    if kind == "kids":
        shell = "M42,290 C26,140 104,44 204,42 C304,44 378,140 360,290 Q356,306 336,306 L66,306 Q46,306 42,290 Z"
        vents: tuple[tuple[int, int], ...] = ((120, 110), (200, 90), (280, 110))
    elif kind == "mountain":
        shell = "M32,288 C24,136 110,40 210,40 C306,42 368,124 372,236 L372,288 Q372,306 350,306 L56,306 Q32,306 32,288 Z"
        vents = ((104, 128), (164, 96), (230, 90), (296, 112))
    else:
        shell = "M20,292 C18,150 112,48 222,42 C316,40 376,120 384,232 L384,280 Q384,300 360,300 L46,300 Q20,300 20,292 Z"
        vents = ((90, 140), (150, 104), (218, 92), (286, 108), (342, 156))
    out = [_light(LIGHT), _shadow(204, 350, 178), *_shaded(shell, paint, LIGHT)]
    for x, y in vents:
        out.append(
            _path(
                f"M{x - 22},{y + 70} Q{x - 18},{y} {x},{y - 4} Q{x + 18},{y} {x + 22},{y + 70} Q{x},{y + 58} {x - 22},{y + 70} Z",
                dark,
                2,
                ' class="vent"',
            )
        )
    out += [
        _path(
            "M44,262 L360,262 L360,290 Q360,300 348,300 L56,300 Q44,300 44,290 Z",
            _shade(fill.base, 0.2),
            2.4,
            ' class="rim"',
        ),
        _line(
            "M120,300 Q140,340 194,352 M290,300 Q270,340 214,352", 6, ' class="strap"', FABRIC_DARK
        ),
        _rect(188, 340, 32, 20, POLE, 4, 2.4),
    ]
    if kind == "mountain":
        out += _shaded("M300,196 L398,214 Q404,238 380,244 L296,236 Z", dark, LIGHT)
        out[-2] = out[-2].replace("<path ", '<path class="visor" ', 1)
    if kind == "kids":
        out.append(_path(_disk(60, 256, 18), dark, 2.4, ' class="dial"'))
    out.append(_highlight("M66,220 Q78,130 152,82", 9, 0.5))
    return _label(out, label)
