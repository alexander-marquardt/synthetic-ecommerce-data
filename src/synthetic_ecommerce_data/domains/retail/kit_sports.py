"""Camping and fitness shapes for the retail drawing kit (gen#265).

Each type of :mod:`sports_rows` has its own flat drawing in the kit's house style: outlines in
the kit's ink, the record's fill (color and pattern) on the product's main surface.

The sleeping bag, badminton set, yoga block, foam roller, batting helmet, football, tent, bike
helmet, baseball glove and swimming goggles are drawn textured (gen#1202, slice 6): lit from the
upper left, with a highlight and a ground shadow. Eight fill half of the product area; a
badminton set for two and the goggles hold a named floor
(docs/retail-prototype/helmets-camp-fill-1202.md).

==============  ==========================================  =====================
shape           draws                                       params
==============  ==========================================  =====================
tent            a dome (a half-round shell) or a tunnel     style
                (a long arch), door flap and poles
sleeping_bag    a tapered mummy bag with a hood or a        style
                rectangular bag with a zip
camp_chair      a folding chair, with or without arms       arms
yoga_mat        a mat laid flat or rolled up                state
dumbbell        a bar with hexagonal or rounded heads       style
kettlebell      a round body under a flat-topped handle     (none)
foam_roller     a cylinder, smooth or with a grid of        texture
                raised bumps (one ``class="bump"`` each)
yoga_block      a slab, foam (gloss) or cork (flecks)       material
yoga_strap      a coil and a tail, D-rings or a clip        buckle
resistance_band a flat loop or a tube with two handles      form
lantern         an LED glass body or a concertina           style
roll_mat        a rolled mat or a folded stack              form
bike_pump       a floor pump with a gauge or a hand pump    style
baseball_bat    a bat, wood (grain) or alloy (grip tape)    material
baseball_glove  a glove, infield or deeper outfield web     position
baseball        a ball, leather or synthetic (banded)       cover
batting_helmet  a helmet with one ear flap or two           flaps
swim_goggles    two lenses and a strap, clear or mirrored   lens
swim_cap        a dome, silicone or panelled lycra          material
kickboard       a float, plain or with hand cut-outs        grips
swim_armbands   a pair, two or three chambers each          chambers
football        a ball, classic or modern panels            panels
tennis_racket   a frame and handle, open or dense strings   strings
badminton_set   two or four rackets over a shuttlecock      players
picnic_blanket  a blanket laid flat, a corner lifted        backing
bicycle         a road, mountain, kids or electric bike     style
bike_helmet     a road, mountain or kids shell              style
kayak           a sit-on-top hull or inflatable tubes,      style, seats
                one seat or two
kick_scooter    a folding, stunt or commuter scooter        style
skateboard      a street deck, a cruiser or a longboard     style
==============  ==========================================  =====================

A drawing never prints a size, a berth, a thickness or a weight: a style's SKUs share one image
per colorway, except a bicycle's, whose sizes are on the size ladder (:mod:`size_ladder`, gen#718):
each size is the whole drawing scaled, with nothing redrawn. Every param is a string with a default, so each shape also draws bare. The foam
roller's bumps are drawn as that many marked groups, which ``tests/test_retail_sports_265.py``
counts against the record.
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
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _ellipse_d, _shadow
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The gradient the textured drawings are lit by (gen#1202).
LIGHT = "sports-light"
#: The raised bumps a ``grid`` foam roller draws, as columns x rows.
BUMP_COLUMNS, BUMP_ROWS = 4, 3
POLE = "#8d949c"
FABRIC_DARK = "#3a3f46"
#: A bicycle's frame tube, and the battery's two colors and the frame luminance it turns dark at:
#: either side of it the block is at least 3:1 against the frame.
TUBE = 8
BATTERY_DARK, BATTERY_LIGHT = "#1f2329", "#f5c842"
BATTERY_TURN = 0.16
#: The frame luminance past which the paint is as light as a brand's sheet, so the tubes take an
#: ink outline under it (gen#746). A colored frame stays bare: at the smallest size on a 120 px
#: thumbnail the outline is as wide as the paint, and a red frame would read as dark.
FRAME_PALE = 0.7


def _ell(
    cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = ""
) -> str:
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"{extra}/>'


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


def camp_chair(paint: str, fill: Fill, label: str | None, arms: str = "no") -> list[str]:
    """A folding camping chair: a fabric seat and back on crossed legs; ``yes`` adds arms and a cup holder."""
    dark = _shade(fill.base, 0.3)
    out = [
        _line("M110,230 L90,340 M290,230 L310,340", 9, stroke=INK),
        _line("M110,230 L90,340 M290,230 L310,340", 5, stroke=POLE),
        _line("M120,340 L280,250 M280,340 L120,250", 9, stroke=INK),
        _line("M120,340 L280,250 M280,340 L120,250", 5, stroke=POLE),
        _path("M98,92 Q200,76 302,92 L296,208 Q200,222 104,208 Z", paint),
        _path("M96,214 Q200,232 304,214 L318,262 Q200,282 82,262 Z", dark),
        _line("M130,110 L128,196 M200,104 L200,204 M270,110 L272,196", 1.6, ' stroke-opacity=".4"'),
    ]
    if arms.lower() == "yes":
        out += [
            _rect(68, 170, 52, 16, dark, 7),
            _rect(280, 170, 52, 16, dark, 7),
            _line("M94,186 L100,236 M306,186 L300,236", 6, stroke=INK),
            _ell(306, 160, 14, 5, "none", 2),
        ]
    return _label(out, label)


def yoga_mat(paint: str, fill: Fill, label: str | None, state: str = "flat") -> list[str]:
    """A yoga mat: laid ``flat`` (a slanted slab) or ``rolled`` up with a spiral end."""
    dark = _shade(fill.base, 0.3)
    if state.lower() == "rolled":
        out = [
            _path("M92,150 L292,150 L292,300 L92,300 Z", paint),
            _ell(292, 225, 44, 75, paint),
            _ell(292, 225, 30, 52, "none", 2),
            _ell(292, 225, 17, 29, "none", 2),
            _ell(292, 225, 6, 10, dark, 2),
            _ell(92, 225, 44, 75, _tint(fill.base, 0.25)),
            _line("M100,176 L284,176 M100,274 L284,274", 1.6, ' stroke-opacity=".35"'),
            _line(
                "M150,150 Q146,225 150,300 M236,150 Q232,225 236,300",
                5,
                ' stroke-opacity=".8"',
                dark,
            ),
        ]
    else:
        out = [
            _path("M96,136 L336,136 L304,314 L40,314 Z", paint),
            _path("M40,314 L304,314 L304,330 L40,330 Z", dark, 2.4),
            _line(
                "M110,176 L318,176 M96,226 L312,226 M80,276 L306,276", 1.6, ' stroke-opacity=".3"'
            ),
            _highlight("M120,152 L300,152", 4, 0.5),
        ]
    return _label(out, label)


def _hex_head(cx: float, cy: float, r: float, paint: str) -> str:
    pts = [
        (cx - r, cy - r * 0.5),
        (cx, cy - r),
        (cx + r, cy - r * 0.5),
        (cx + r, cy + r * 0.5),
        (cx, cy + r),
        (cx - r, cy + r * 0.5),
    ]
    return _path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", paint)


def dumbbell(paint: str, fill: Fill, label: str | None, style: str = "hex") -> list[str]:
    """A dumbbell: a steel bar between two heads, ``hex`` (six-sided) or ``round`` (neoprene)."""
    bar = [_line("M120,200 L280,200", 16, stroke=INK), _line("M120,200 L280,200", 10, stroke=POLE)]
    if style.lower() == "round":
        heads = [
            _ell(100, 200, 52, 64, paint),
            _ell(300, 200, 52, 64, paint),
            _highlight("M70,166 Q80,148 104,142", 4, 0.5),
            _highlight("M270,166 Q280,148 304,142", 4, 0.5),
        ]
    else:
        heads = [
            _hex_head(100, 200, 64, paint),
            _hex_head(300, 200, 64, paint),
            _highlight("M64,176 L90,150", 4, 0.5),
            _highlight("M264,176 L290,150", 4, 0.5),
        ]
    return _label([*bar, *heads], label)


def kettlebell(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A kettlebell: a round cast body under a flat-topped handle."""
    out = [
        _path(
            "M142,150 Q142,100 200,100 Q258,100 258,150 L258,176 L240,176 L240,150 Q240,120 200,120 Q160,120 160,150 L160,176 L142,176 Z",
            _shade(fill.base, 0.35),
        ),
        _path(
            "M200,164 Q300,164 300,246 Q300,330 200,330 Q100,330 100,246 Q100,164 200,164 Z", paint
        ),
        _ell(200, 322, 44, 8, _shade(fill.base, 0.3), 2),
        _highlight("M126,228 Q130,196 160,184", 5, 0.5),
    ]
    return _label(out, label)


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


# --------------------------------------------------------------------------
# Second increment (gen#368): blocks, straps, bands, lanterns, roll mats, pumps, baseball,
# swimming, team and racket sports.
# --------------------------------------------------------------------------

PAPER2 = "#f4f4ee"
GLOW = "#fff2b8"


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


def yoga_strap(paint: str, fill: Fill, label: str | None, buckle: str = "ring") -> list[str]:
    """A yoga strap: a coil and a tail ending in a ``ring`` (two D-rings) or a ``clip`` buckle."""
    dark = _shade(fill.base, 0.3)
    out = [
        _path("M170,176 L340,176 L340,214 L170,214 Z", paint),
        _ell(130, 200, 84, 84, paint),
        _ell(130, 200, 60, 60, "none", 2),
        _ell(130, 200, 38, 38, dark, 2),
        _ell(130, 200, 14, 14, PAPER2, 2),
    ]
    if buckle.lower() == "clip":
        out += [_rect(330, 168, 44, 54, POLE, 6), _line("M352,168 L352,222", 3)]
    else:
        out += [_rect(330, 164, 36, 62, "none", 12, 6), _rect(348, 164, 36, 62, "none", 12, 6)]
    return _label(out, label)


def resistance_band(paint: str, fill: Fill, label: str | None, form: str = "loop") -> list[str]:
    """A resistance band: a flat ``loop`` or a ``tube`` with a handle at each end."""
    if form.lower() == "tube":
        out = [
            _line("M84,262 Q200,70 316,262", 24, stroke=INK),
            _line("M84,262 Q200,70 316,262", 17, stroke=paint),
            _rect(58, 250, 52, 56, POLE, 10),
            _rect(290, 250, 52, 56, POLE, 10),
        ]
    else:
        out = [
            _ell(200, 200, 150, 84, paint),
            _ell(200, 200, 112, 52, PAPER2),
            _highlight("M96,160 Q150,124 220,122", 5, 0.5),
        ]
    return _label(out, label)


def lantern(paint: str, fill: Fill, label: str | None, style: str = "led") -> list[str]:
    """A camping lantern: an ``led`` glass body with a base and cap, or a ``collapsible`` concertina."""
    dark = _shade(fill.base, 0.35)
    out = [_line("M150,128 Q200,40 250,128", 9, stroke=INK)]
    if style.lower() == "collapsible":
        for i in range(4):
            y = 310 - i * 44
            out.append(
                _path(
                    f"M{140 - i * 4},{y} L{260 + i * 4},{y} L{250 + i * 4},{y - 44} L{150 - i * 4},{y - 44} Z",
                    paint if i % 2 == 0 else dark,
                    2.4,
                )
            )
        out.append(_ell(200, 126, 52, 12, GLOW))
    else:
        out += [
            _path("M120,150 L280,150 L262,118 L138,118 Z", dark),
            _rect(134, 150, 132, 170, paint, 16),
            _rect(152, 170, 96, 130, GLOW, 10),
            _line("M200,170 L200,300", 2, ' stroke-opacity=".4"'),
            _rect(124, 320, 152, 24, dark, 6),
        ]
    return _label(out, label)


def roll_mat(paint: str, fill: Fill, label: str | None, form: str = "rolled") -> list[str]:
    """A camping roll mat: ``rolled`` up with two straps, or ``folded`` into a concertina stack."""
    dark = _shade(fill.base, 0.3)
    if form.lower() == "folded":
        out = []
        for i in range(5):
            y = 300 - i * 46
            out.append(
                _path(
                    f"M70,{y} L330,{y} L330,{y - 36} L70,{y - 36} Z",
                    paint if i % 2 == 0 else dark,
                    2.4,
                )
            )
        out.append(_highlight("M84,118 L316,118", 4, 0.5))
    else:
        out = [
            _path("M92,150 L292,150 L292,300 L92,300 Z", paint),
            _ell(292, 225, 44, 75, _tint(fill.base, 0.25)),
            _ell(292, 225, 28, 48, "none", 2),
            _ell(292, 225, 10, 16, dark, 2),
            _ell(92, 225, 44, 75, paint),
            _line("M150,150 L150,300 M236,150 L236,300", 7, ' stroke-opacity=".9"', INK),
        ]
    return _label(out, label)


def bike_pump(paint: str, fill: Fill, label: str | None, style: str = "floor") -> list[str]:
    """A bike pump: a ``floor`` pump with a base, gauge and T handle, or a ``hand`` pump."""
    dark = _shade(fill.base, 0.35)
    if style.lower() == "hand":
        return _label(
            [
                _rect(100, 184, 210, 34, paint, 10),
                _rect(300, 180, 40, 42, dark, 8),
                _rect(60, 160, 26, 82, POLE, 7),
                _line("M86,201 L100,201", 10),
                _line("M340,200 Q386,250 340,300", 7, stroke=INK),
                _highlight("M116,194 L290,194", 4, 0.5),
            ],
            label,
        )
    return _label(
        [
            _rect(100, 318, 200, 24, POLE, 7),
            _rect(184, 140, 32, 180, paint, 8),
            _rect(140, 112, 120, 22, dark, 8),
            _line("M200,134 L200,150", 8),
            _ell(262, 250, 26, 26, PAPER2),
            _line("M262,250 L274,232", 3),
            _line("M216,300 Q300,330 330,300", 6, stroke=INK),
            _highlight("M192,160 L192,300", 4, 0.5),
        ],
        label,
    )


def _tilted(parts: list[str], angle: float, cx: float = 200, cy: float = 200) -> list[str]:
    return [f'<g transform="rotate({angle:g} {cx:g} {cy:g})">', *parts, "</g>"]


def baseball_bat(paint: str, fill: Fill, label: str | None, material: str = "wood") -> list[str]:
    """A baseball bat on the slant: ``wood`` shows grain, ``alloy`` a grip tape and a flared end."""
    dark = _shade(fill.base, 0.35)
    barrel = "M168,192 Q250,182 304,174 Q344,174 344,200 Q344,226 304,226 Q250,218 168,208 Z"
    parts = [
        _ell(54, 200, 10, 16, dark, 2.4),
        _path("M62,192 L170,192 L170,208 L62,208 Z", paint),
        _path(barrel, paint),
    ]
    if material.lower() == "alloy":
        parts += [
            _path("M64,193 L130,193 L130,207 L64,207 Z", dark, 2),
            _line("M310,176 L310,224", 3, ' stroke-opacity=".6"'),
        ]
    else:
        parts += [
            _line("M180,200 L330,200 M72,200 L170,200", 1.6, ' stroke-opacity=".35"'),
            _highlight("M190,190 L320,186", 4, 0.45),
        ]
    return _label([*_tilted(parts, -32)], label)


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


def baseball(paint: str, fill: Fill, label: str | None, cover: str = "leather") -> list[str]:
    """A baseball: a ball with two curved seams; a ``synthetic`` cover adds a band round it."""
    stitch = "#c8312e"
    out = [
        _ell(200, 200, 112, 112, paint),
        _line("M138,108 Q184,200 138,292", 3, stroke=stitch),
        _line("M262,108 Q216,200 262,292", 3, stroke=stitch),
        _line(
            "M138,108 Q184,200 138,292", 9, ' stroke-dasharray="2 12" stroke-opacity=".9"', stitch
        ),
        _line(
            "M262,108 Q216,200 262,292", 9, ' stroke-dasharray="2 12" stroke-opacity=".9"', stitch
        ),
        _highlight("M120,160 Q132,130 168,114", 5, 0.5),
    ]
    if cover.lower() == "synthetic":
        out.append(
            _line("M90,204 Q200,226 310,204", 8, ' stroke-opacity=".55"', _shade(fill.base, 0.4))
        )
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


def swim_cap(paint: str, fill: Fill, label: str | None, material: str = "silicone") -> list[str]:
    """A swim cap: a dome; ``lycra`` shows panel seams, ``silicone`` a smooth gloss."""
    out = [_path("M64,282 Q64,92 200,92 Q336,92 336,282 Q200,318 64,282 Z", paint)]
    if material.lower() == "lycra":
        out += [
            _line(
                "M200,92 L200,300 M138,100 Q118,200 146,296 M262,100 Q282,200 254,296",
                2,
                ' stroke-opacity=".55"',
            )
        ]
    else:
        out += [
            _highlight("M104,200 Q108,130 160,110", 6, 0.55),
            _line("M70,276 Q200,308 330,276", 3, ' stroke-opacity=".5"'),
        ]
    return _label(out, label)


def kickboard(paint: str, fill: Fill, label: str | None, grips: str = "none") -> list[str]:
    """A kickboard: a rounded float; ``cutouts`` adds two hand holes near the top."""
    out = [
        _path("M104,336 L104,120 Q104,64 160,64 L240,64 Q296,64 296,120 L296,336 Z", paint),
        _line("M104,300 L296,300 M104,260 L296,260", 1.6, ' stroke-opacity=".3"'),
        _highlight("M122,130 L122,290", 5, 0.5),
    ]
    if grips.lower() == "cutouts":
        out += [_ell(166, 126, 18, 26, PAPER2, 2.4), _ell(234, 126, 18, 26, PAPER2, 2.4)]
    return _label(out, label)


def swim_armbands(paint: str, fill: Fill, label: str | None, chambers: str = "two") -> list[str]:
    """A pair of inflatable armbands, each split into ``two`` or ``three`` chambers."""
    out = []
    for cx in (130, 270):
        out += [_ell(cx, 200, 60, 104, paint), _ell(cx, 200, 24, 46, PAPER2, 2.4)]
        cuts = (200,) if chambers.lower() == "two" else (166, 234)
        out += [
            _line(f"M{cx - 56},{y} Q{cx},{y + 14} {cx + 56},{y}", 2.4, ' stroke-opacity=".6"')
            for y in cuts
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


def tennis_racket(paint: str, fill: Fill, label: str | None, strings: str = "open") -> list[str]:
    """A tennis racket: an oval frame, a throat and a handle; the strings are ``open`` or ``dense``."""
    n = 9 if strings.lower() == "dense" else 5
    dark = _shade(fill.base, 0.35)
    out = [_ell(200, 150, 86, 108, paint), _ell(200, 150, 68, 90, PAPER2, 2.4)]
    for k in range(n):
        f = (k + 0.5) / n * 2 - 1
        dx, dy = 68 * f, 90 * f
        hy, hx = 90 * (1 - f * f) ** 0.5, 68 * (1 - f * f) ** 0.5
        out.append(
            _line(
                f"M{200 + dx:.1f},{150 - hy:.1f} L{200 + dx:.1f},{150 + hy:.1f}",
                1.4,
                ' stroke-opacity=".6"',
            )
        )
        out.append(
            _line(
                f"M{200 - hx:.1f},{150 + dy:.1f} L{200 + hx:.1f},{150 + dy:.1f}",
                1.4,
                ' stroke-opacity=".6"',
            )
        )
    out += [_path("M172,250 L200,300 L228,250 Z", paint), _rect(186, 296, 28, 76, dark, 8)]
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


def picnic_blanket(paint: str, fill: Fill, label: str | None, backing: str = "plain") -> list[str]:
    """A blanket laid flat with a lifted corner; the underside of a ``waterproof`` one is a glossy backing."""
    dark = _shade(fill.base, 0.3)
    under = "#8fb4c4" if backing.lower() == "waterproof" else dark
    out = [
        _path("M110,130 L370,130 L330,310 L40,310 Z", paint),
        _path("M40,310 L330,310 L330,324 L40,324 Z", dark, 2.4),
        _path("M330,310 L370,130 L378,142 L338,324 Z", dark, 2.4),
        _path("M40,310 L110,130 L150,236 Z", under, 2.4),
        _path("M40,310 L150,236 L150,310 Z", paint, 2.4),
        _line("M150,236 L124,310", 2, ' stroke-opacity=".5"'),
    ]
    for x in range(52, 334, 32):
        out.append(_line(f"M{x},324 L{x - 4},346", 2.4))
    if backing.lower() == "waterproof":
        out += [_highlight("M62,286 L112,166", 4, 0.6)]
    return _label(out, label)


# --------------------------------------------------------------------------
# Cycling and wheeled sports, water sports (gen#352): bicycles, bike helmets, kayaks, kick
# scooters and skateboards. Each is a flat side view in the house style.
# --------------------------------------------------------------------------


def _wheel(cx: float, cy: float, r: float, tire: float) -> list[str]:
    return [
        _ell(cx, cy, r, r, "none", tire, ' class="tire"'),
        _line(
            f"M{cx - r + 6:g},{cy:g} L{cx + r - 6:g},{cy:g} M{cx:g},{cy - r + 6:g} L{cx:g},{cy + r - 6:g}",
            1.2,
            ' stroke-opacity=".35"',
        ),
        _ell(cx, cy, 5, 5, INK),
    ]


def _luminance(color: str) -> float:
    """The WCAG relative luminance of a ``#rrggbb`` color."""
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _battery(hx: float, hy: float, bx: float, by: float, frame: str) -> list[str]:
    """The battery along the down tube from ``(hx, hy)`` to ``(bx, by)``: a block wider than the
    tube, dark on a light frame and light on a dark one, with a bolt in the frame's color."""
    length = math.hypot(bx - hx, by - hy)
    ux, uy = (bx - hx) / length, (by - hy) / length
    mx, my = (hx + bx) / 2, (hy + by) / 2

    def at(along: float, across: float) -> str:
        return f"{mx + ux * along - uy * across:.1f},{my + uy * along + ux * across:.1f}"

    block = BATTERY_DARK if _luminance(frame) >= BATTERY_TURN else BATTERY_LIGHT
    half, side = 46, 17
    corners = (at(-half, -side), at(half, -side), at(half, side), at(-half, side))
    bolt = (at(-26, 5), at(-3, -9), at(-3, -2), at(26, -5), at(3, 9), at(3, 2))
    return [
        _path(f"M{' L'.join(corners)} Z", block, 2.4, ' class="battery"'),
        _path(f"M{' L'.join(bolt)} Z", frame, 1.2, ' class="bolt"'),
    ]


def _stabilizer(rx: float, cy: float, r: float, tire: float, fill: str) -> str:
    """The far stabilizer of a side view: a small wheel on a bracket from the rear axle, behind and
    below it, on the main wheels' ground and lighter than they are. Drawn before them, so the main
    wheel's tire runs over it."""
    small = 14
    x, y = rx - 36, cy + r - small
    wheel = _ell(x, y, small, small, fill, tire, ' class="stabilizer"')
    return f'<g opacity=".6">{_line(f"M{rx},{cy} L{x},{y}", 4)}{wheel}{_ell(x, y, 3, 3, INK)}</g>'


def bicycle(paint: str, fill: Fill, label: str | None, style: str = "road") -> list[str]:
    """A bicycle: ``road`` (drop bars, thin tires), ``mountain`` (large wheels, fat knobbly tires, a
    flat bar, a sloping top tube and a fork spring), ``kids`` (small wheels, one stabilizer beside
    the rear wheel and a basket) or ``electric`` (a thick down tube carrying a large battery, and a
    rear hub motor). The kinds read apart at thumbnail size (gen#718)."""
    kind = style.lower()
    dark = _shade(fill.base, 0.35)
    # wheel radius, tire width, rear axle, front axle, bottom bracket, seat top, head top. Each
    # kind spans about the whole figure area at full size, so its smallest frame still fills most
    # of it on the bicycle's own size ladder (#1049).
    r, tire, rx, fx, by, sy, hy = {
        "mountain": (78, 18, 100, 300, 268, 200, 160),
        "kids": (54, 6, 82, 318, 292, 210, 208),
        "electric": (62, 5, 90, 310, 274, 168, 164),
    }.get(kind, (64, 4, 92, 308, 275, 168, 168))
    cy = by
    bx, sx, hx = 198, 168, 262
    out = [_stabilizer(rx, cy, r, tire, dark)] if kind == "kids" else []
    out += [*_wheel(rx, cy, r, tire), *_wheel(fx, cy, r, tire)]
    if kind == "mountain":  # the tread: short dashes round each tire's outer edge
        out += [
            _ell(
                x,
                cy,
                r + tire / 2 + 1,
                r + tire / 2 + 1,
                "none",
                6,
                ' class="tread" stroke-dasharray="5 9"',
            )
            for x in (rx, fx)
        ]
    frame = fill.base
    tubes = [
        (f"M{bx},{by} L{sx},{sy} L{rx},{cy} L{bx},{by}", TUBE, "", frame),
        (f"M{sx},{sy} L{hx},{hy}", TUBE, ' class="top-tube"', frame),
        (
            f"M{hx},{hy} L{bx},{by}",
            TUBE * 2.5 if kind == "electric" else TUBE,
            ' class="down-tube"',
            frame,
        ),
        (
            f"M{hx},{hy} L{fx},{cy}",
            7 if kind != "mountain" else 11,
            "",
            POLE if kind == "mountain" else frame,
        ),
    ]
    # Every outline goes down before any paint, so a tube's joint with the next stays open.
    if _luminance(frame) >= FRAME_PALE:
        out += [_line(d, width + 2 * LW, ' class="tube-outline"') for d, width, _, _ in tubes]
    out += [_line(d, width, extra, stroke=color) for d, width, extra, color in tubes]
    out += [
        _line(f"M{sx},{sy} L{sx - 6},{sy - 22}", 5),
        _path(
            f"M{sx - 28},{sy - 24} Q{sx - 6},{sy - 36} {sx + 20},{sy - 26} L{sx + 18},{sy - 18} L{sx - 28},{sy - 17} Z",
            INK,
        ),
        _line(f"M{bx - 16},{by + 8} L{bx + 16},{by - 8}", 5),
        _ell(bx, by, 11, 11, dark),
    ]
    if kind == "road":
        out += [
            _line(f"M{hx},{hy} L{hx + 4},{hy - 22}", 5),
            _line(f"M{hx + 4},{hy - 22} Q{hx + 34},{hy - 30} {hx + 30},{hy + 6}", 5),
        ]
    elif kind == "kids":
        out += [
            _line(f"M{hx},{hy} L{hx + 2},{hy - 30} M{hx - 14},{hy - 30} L{hx + 18},{hy - 30}", 5),
            _rect(hx + 8, hy - 26, 44, 28, paint, 5, 2.4),
        ]
    elif kind == "electric":
        out += [
            _line(f"M{hx},{hy} L{hx - 6},{hy - 30} L{hx + 12},{hy - 34}", 5),
            *_battery(hx, hy, bx, by, frame),
            _ell(rx, cy, 24, 24, dark, 2.4, ' class="hub-motor"'),
        ]
    else:
        out += [
            _line(
                f"M{hx - 4},{hy - 24} L{hx + 6},{hy} M{hx - 20},{hy - 26} L{hx + 28},{hy - 26}", 5
            ),
            _line(f"M{hx + 6},{hy + 12} L{fx - 8},{cy - 34}", 4, stroke=INK),
        ]
    return _label(out, label)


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


def kayak(
    paint: str, fill: Fill, label: str | None, style: str = "sit_on_top", seats: str = "1"
) -> list[str]:
    """A kayak from the side: a ``sit_on_top`` hull with a seat (and a footwell) for each of its
    ``seats``, or an ``inflatable`` one drawn in tubes with a valve and a seat for each."""
    count = 2 if str(seats) == "2" else 1
    dark = _shade(fill.base, 0.35)
    seat_x = (200,) if count == 1 else (150, 250)
    if style.lower() == "inflatable":
        out = [
            _path(
                "M22,236 Q40,200 120,200 L280,200 Q360,200 378,236 Q360,290 280,292 L120,292 Q40,290 22,236 Z",
                paint,
            ),
            _path(
                "M60,226 Q72,212 120,212 L280,212 Q328,212 340,226 Q330,262 280,262 L120,262 Q70,262 60,226 Z",
                _tint(fill.base, 0.5),
                2.4,
            ),
            _line(
                "M100,204 L100,290 M160,200 L160,292 M240,200 L240,292 M300,204 L300,290",
                2,
                ' stroke-opacity=".5"',
            ),
            _ell(352, 224, 7, 7, POLE, 2.4),
        ]
    else:
        out = [
            _path(
                "M16,232 Q70,196 130,206 L270,206 Q330,196 384,232 Q330,284 200,286 Q70,284 16,232 Z",
                paint,
            ),
            _line("M52,238 Q200,254 348,238", 2.4, ' stroke-opacity=".5"'),
            _line("M130,206 Q200,196 270,206", 2.4),
        ]
        for x in seat_x:
            out.append(_ell(x, 232, 36, 12, dark, 2.4))
    for x in seat_x:
        out.append(
            _path(
                f"M{x - 24},{200} Q{x - 24},{176} {x - 8},{172} L{x + 6},{172} Q{x + 18},{176} {x + 18},{200} Z",
                dark,
                2.4,
            )
        )
    out.append(_line("M70,150 L330,100", 5, stroke=POLE))
    out.append(_path("M52,158 Q40,138 64,134 L84,146 Q78,162 52,158 Z", INK, 2))
    out.append(_path("M316,100 Q330,76 350,92 L340,112 Q326,116 316,100 Z", INK, 2))
    out.append(_highlight("M70,222 Q120,208 170,210", 4, 0.5))
    return _label(out, label)


def kick_scooter(paint: str, fill: Fill, label: str | None, style: str = "folding") -> list[str]:
    """A kick scooter: ``folding`` (a hinge and a rear brake), ``stunt`` (small hard wheels, a
    wide bar) or ``commuter`` (large air-filled wheels)."""
    kind = style.lower()
    dark = _shade(fill.base, 0.35)
    r, rx, fx = {"commuter": (58, 100, 304), "stunt": (30, 116, 288)}.get(kind, (40, 112, 292))
    cy = 306 - r
    out = [
        *_wheel(rx, cy, r, 6 if kind != "commuter" else 9),
        *_wheel(fx, cy, r, 6 if kind != "commuter" else 9),
    ]
    out += [
        _rect(rx + 6, 286, fx - rx - 12, 18, paint, 8),
        _line(f"M{fx - 4},{cy} L{fx + 8},58", 8, stroke=fill.base),
        _line(f"M{fx - 28},58 L{fx + 40},58", 7),
        _ell(fx - 28, 58, 8, 8, dark, 2.4),
        _ell(fx + 40, 58, 8, 8, dark, 2.4),
    ]
    if kind == "folding":
        out += [
            _rect(fx - 6, 168, 22, 16, POLE, 4, 2.4),
            _path(f"M{rx - 20},{cy - 32} Q{rx},{cy - 52} {rx + 22},{cy - 32} Z", dark, 2.4),
        ]
    elif kind == "stunt":
        out += [
            _line(f"M{fx - 4},120 L{fx + 4},120", 12, stroke=POLE),
            _line(f"M{fx - 44},58 L{fx + 52},58", 7),
        ]
    else:
        out += [
            _line(f"M{fx + 8},58 L{fx + 24},40", 6),
            _path(f"M{rx - 34},{cy - 46} Q{rx},{cy - 70} {rx + 34},{cy - 46} Z", dark, 2.4),
        ]
    out.append(_highlight(f"M{rx + 20},292 L{fx - 30},292", 3, 0.5))
    return _label(out, label)


def skateboard(paint: str, fill: Fill, label: str | None, style: str = "street") -> list[str]:
    """A skateboard from the side: a ``street`` deck with a kicktail at each end, a ``cruiser``
    (a wide deck with one tail and big soft wheels) or a ``longboard`` (a long flat deck)."""
    kind = style.lower()
    x0, x1 = (30, 370) if kind == "longboard" else (50, 350)
    r = 14 if kind == "street" else 22
    cy = 296 - r + 4
    out = []
    if kind == "cruiser":
        deck = f"M{x0},238 L{x1 - 50},256 Q{x1 - 10},258 {x1},226 L{x1},238 Q{x1 - 10},272 {x1 - 50},272 L{x0 + 40},262 Q{x0 + 10},258 {x0},238 Z"
    elif kind == "longboard":
        deck = f"M{x0},252 Q{x0},242 {x0 + 16},246 L{x1 - 16},246 Q{x1},242 {x1},252 L{x1},262 Q{x1},270 {x1 - 16},270 L{x0 + 16},270 Q{x0},270 {x0},262 Z"
    else:
        deck = f"M{x0},226 Q{x0 + 6},250 {x0 + 40},256 L{x1 - 40},256 Q{x1 - 6},250 {x1},226 L{x1},238 Q{x1 - 6},268 {x1 - 40},272 L{x0 + 40},272 Q{x0 + 6},268 {x0},238 Z"
    out.append(_path(deck, paint))
    out.append(_line(f"M{x0 + 30},252 L{x1 - 30},252", 4, ' stroke-opacity=".6"', stroke=INK))
    for tx in (x0 + 70, x1 - 70):
        out += [
            _rect(tx - 20, 270, 40, 10, POLE, 3, 2.4),
            _ell(tx, cy + 14, r, r, "none", 4),
            _ell(tx, cy + 14, 4, 4, INK),
        ]
    out.append(_highlight(f"M{x0 + 40},246 L{x1 - 60},246", 3, 0.5))
    return _label(out, label)


SHAPES = {
    "tent": tent, "sleeping_bag": sleeping_bag, "camp_chair": camp_chair, "yoga_mat": yoga_mat,
    "dumbbell": dumbbell, "kettlebell": kettlebell, "foam_roller": foam_roller,
    "yoga_block": yoga_block, "yoga_strap": yoga_strap, "resistance_band": resistance_band,
    "lantern": lantern, "roll_mat": roll_mat, "bike_pump": bike_pump, "baseball_bat": baseball_bat,
    "baseball_glove": baseball_glove, "baseball": baseball, "batting_helmet": batting_helmet,
    "swim_goggles": swim_goggles, "swim_cap": swim_cap, "kickboard": kickboard,
    "swim_armbands": swim_armbands, "football": football, "tennis_racket": tennis_racket,
    "badminton_set": badminton_set, "picnic_blanket": picnic_blanket,
    "bicycle": bicycle, "bike_helmet": bike_helmet, "kayak": kayak, "kick_scooter": kick_scooter,
    "skateboard": skateboard,
}  # fmt: skip
register(SHAPES)
