"""Camping and fitness shapes for the retail drawing kit (gen#265).

Each type of :mod:`sports_rows` has its own flat drawing in the kit's house style: outlines in
the kit's ink, the record's fill (color and pattern) on the product's main surface.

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

The bicycle, skateboard, baseball bat, kick scooter, dumbbell, kayak, yoga strap, kettlebell,
bike pump and roll mat are drawn textured too (gen#1202, slice 5): lit from the upper left, with a
highlight and a ground shadow. The dumbbell, kettlebell, yoga strap and roll mat fill half of the
product area; the six thin ones hold a named floor
(docs/retail-prototype/wheels-weights-fill-1202.md).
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
#: A tire's rubber, and a skateboard's urethane wheels (gen#1202).
TIRE, WHEEL = "#2b2e33", "#ece4cc"
#: A bicycle's frame tube, and the battery's two colors and the frame luminance it turns dark at:
#: either side of it the block is at least 3:1 against the frame.
TUBE = 8
BATTERY_DARK, BATTERY_LIGHT = "#1f2329", "#f5c842"
BATTERY_TURN = 0.16
#: The frame luminance past which the paint is as light as a brand's sheet, so the tubes take an
#: ink outline under it (gen#746). A colored frame stays bare: at the smallest size on a 120 px
#: thumbnail the outline is as wide as the paint, and a red frame would read as dark.
FRAME_PALE = 0.7


def _ell(cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = "") -> str:
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"{extra}/>'


def _rect(x: float, y: float, w: float, h: float, fill: str, r: float = 6, width: float = LW) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _label(out: list[str], label: str | None) -> list[str]:
    if label:
        out += _panel(264, 350, 100, 28, label, 16)
    return out


def tent(paint: str, fill: Fill, label: str | None, style: str = "dome") -> list[str]:
    """A tent: ``dome`` (a half-round shell on crossed poles) or ``tunnel`` (a long arch)."""
    dark = _shade(fill.base, 0.35)
    out = [_line("M30,312 L370,312", 4)]
    if style.lower() == "tunnel":
        out += [
            _path("M40,312 L40,248 Q40,170 120,170 L280,170 Q360,170 360,248 L360,312 Z", paint),
            _path("M150,312 L150,230 Q150,196 200,196 Q250,196 250,230 L250,312 Z", dark, 2.4),
            _line("M120,170 Q120,240 120,312 M280,170 Q280,240 280,312", 2.4, ' stroke-opacity=".55"'),
            _line("M40,312 L16,334 M360,312 L384,334", 2.4),
            _highlight("M64,214 Q74,186 112,180", 4, 0.5),
        ]
    else:
        out += [
            _path("M50,312 Q50,128 200,128 Q350,128 350,312 Z", paint),
            _line("M200,128 L200,312", 2.4, ' stroke-opacity=".5"'),
            _line("M96,312 Q112,176 200,128 M304,312 Q288,176 200,128", 2.4, stroke=POLE),
            _path("M158,312 Q158,222 200,206 Q242,222 242,312 Z", dark, 2.4),
            _line("M200,206 L200,312", 2, ' stroke-opacity=".6"'),
            _line("M50,312 L26,334 M350,312 L374,334", 2.4),
            _highlight("M84,236 Q96,176 144,148", 4, 0.5),
        ]
    return _label(out, label)


def sleeping_bag(paint: str, fill: Fill, label: str | None, style: str = "mummy") -> list[str]:
    """A sleeping bag: a tapered ``mummy`` with a hood, or a ``rectangular`` bag; both have a zip."""
    lining = _tint(fill.base, 0.55)
    if style.lower() == "rectangular":
        out = [
            _path("M96,86 L304,86 Q320,86 320,102 L320,318 Q320,334 304,334 L96,334 Q80,334 80,318 L80,102 Q80,86 96,86 Z", paint),
            _path("M96,86 L304,86 Q320,86 320,102 L320,132 L80,132 L80,102 Q80,86 96,86 Z", lining, 2.4),
            _line("M200,132 L200,334", 2.4, ' stroke-dasharray="6 5"'),
            _line("M120,176 L280,176 M120,230 L280,230 M120,284 L280,284", 1.6, ' stroke-opacity=".4"'),
        ]
    else:
        out = [
            _path("M200,60 Q262,60 270,118 Q292,180 280,250 Q272,326 238,344 L162,344 Q128,326 120,250 Q108,180 130,118 Q138,60 200,60 Z", paint),
            _path("M200,60 Q262,60 270,118 Q236,138 200,138 Q164,138 130,118 Q138,60 200,60 Z", lining, 2.4),
            _line("M200,138 L200,344", 2.4, ' stroke-dasharray="6 5"'),
            _line("M150,190 L250,190 M146,246 L254,246 M156,300 L244,300", 1.6, ' stroke-opacity=".4"'),
        ]
    return _label(out, label)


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
            _line("M150,150 Q146,225 150,300 M236,150 Q232,225 236,300", 5, ' stroke-opacity=".8"', dark),
        ]
    else:
        out = [
            _path("M96,136 L336,136 L304,314 L40,314 Z", paint),
            _path("M40,314 L304,314 L304,330 L40,330 Z", dark, 2.4),
            _line("M110,176 L318,176 M96,226 L312,226 M80,276 L306,276", 1.6, ' stroke-opacity=".3"'),
            _highlight("M120,152 L300,152", 4, 0.5),
        ]
    return _label(out, label)


def _hull(pts: list[tuple[float, float]]) -> str:
    """The convex hull of ``pts`` as a closed path's ``d``: a solid seen from an angle, its face
    and its far face joined by their outer edges (gen#1202)."""
    pts = sorted(set(pts))

    def half(seq: list[tuple[float, float]]) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return _poly(half(pts) + half(pts[::-1]))


def _poly(pts: list[tuple[float, float]]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _face(cx: float, cy: float, r: float, sides: int, turn: float = 0.0) -> list[tuple[float, float]]:
    """The corners of a regular ``sides``-gon of radius ``r`` (a hex head's face, or a round
    one's outline at 32 sides)."""
    return [(cx + r * math.cos(turn + 2 * math.pi * k / sides), cy + r * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)]


def _ring(cx: float, cy: float, outer: float, inner: float) -> str:
    """A ring as path data: the inner disk is drawn the other way, so it stays unpainted."""
    return f"{_disk(cx, cy, outer)} {_disk(cx, cy, inner, 1)}"


def dumbbell(paint: str, fill: Fill, label: str | None, style: str = "hex") -> list[str]:
    """A dumbbell seen from its near end: two heads, ``hex`` (six-sided, rubber coated) or
    ``round`` (neoprene), on a knurled chrome handle; each head shows its face and its depth."""
    side = _shade(fill.base, 0.3)
    sides, turn = (32, 0.0) if style.lower() == "round" else (6, math.pi / 6)
    # the near head's outer face, the far head's inner face, and a head's depth, along the handle
    (nx, ny, nr), (fx, fy, fr), (dx, dy) = (118, 254, 104), (255, 147, 96), (36, -29)
    near, far = _face(nx, ny, nr, sides, turn), _face(fx, fy, fr, sides, turn)
    out = [
        _light(LIGHT),
        _shadow(200, 354, 168),
        *_shaded(_hull(far + [(x + dx, y + dy) for x, y in far]), side, LIGHT),
        *_shaded(_poly(far), paint, LIGHT),
        _line(f"M{nx},{ny} L{fx},{fy}", 40, stroke=INK),
        _line(f"M{nx},{ny} L{fx},{fy}", 34, stroke=POLE),
        _line(" ".join(f"M{nx + t * (fx - nx) - 6:.1f},{ny + t * (fy - ny) - 8:.1f} l12,15" for t in (0.5, 0.56, 0.62, 0.68, 0.74)), 1.4, ' class="knurl" stroke-opacity=".5"'),
        _highlight(f"M{nx - 7},{ny - 9} L{fx - 7},{fy - 9}", 6, 0.55),
        *_shaded(_hull(near + [(x + dx, y + dy) for x, y in near]), side, LIGHT),
        *_shaded(_poly(near), paint, LIGHT),
        _ell(nx, ny, nr * 0.32, nr * 0.32, _tint(fill.base, 0.15), 2.4),
        _ell(nx, ny, 10, 10, POLE, 2.4),
    ]
    if sides == 6:
        out.append(_line(_poly(_face(nx, ny, nr * 0.82, 6, turn)), 1.6, ' class="bevel" stroke-opacity=".35"'))
    out.append(_highlight(f"M{nx - nr * 0.8:.0f},{ny - 20} Q{nx - nr * 0.7:.0f},{ny - nr * 0.7:.0f} {nx - 10},{ny - nr * 0.85:.0f}", 7, 0.45))
    return _label(out, label)


def kettlebell(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A kettlebell: a round cast body on a flat base, under a thick handle that flares into
    its shoulders, its coat lit from the upper left."""
    dark = _shade(fill.base, 0.35)
    handle = "M96,190 Q70,96 112,52 Q200,8 288,52 Q330,96 304,190 L262,186 Q280,112 258,90 Q200,58 142,90 Q120,112 138,186 Z"
    return _label([
        _light(LIGHT),
        _shadow(200, 360, 128),
        *_shaded(handle, dark, LIGHT),
        _highlight("M106,150 Q96,96 140,66", 6, 0.45),
        *_shaded(_disk(200, 234, 132), paint, LIGHT),
        _path("M112,334 Q200,372 288,334 L278,352 Q200,380 122,352 Z", dark, 2.4),
        _line("M118,190 Q200,160 282,190", 2, ' stroke-opacity=".35"'),
        _highlight("M100,232 Q104,160 168,124", 9, 0.45),
    ], label)


def foam_roller(paint: str, fill: Fill, label: str | None, texture: str = "smooth") -> list[str]:
    """A foam roller: a cylinder lying on its side, ``smooth`` or a ``grid`` of raised bumps
    (:data:`BUMP_COLUMNS` x :data:`BUMP_ROWS`, one ``class="bump"`` group each)."""
    out = [
        _path("M96,120 L304,120 L304,280 L96,280 Z", paint),
        _ell(304, 200, 40, 80, _tint(fill.base, 0.2)),
        _ell(304, 200, 14, 28, "none", 2),
        _ell(96, 200, 40, 80, paint),
    ]
    if texture.lower() == "grid":
        for col in range(BUMP_COLUMNS):
            for row in range(BUMP_ROWS):
                x, y = 130 + col * 50, 150 + row * 50
                out.append(f'<g class="bump">{_ell(x, y, 11, 11, _shade(fill.base, 0.2), 1.6)}</g>')
    else:
        out += [_highlight("M110,138 L290,138", 5, 0.5)]
    return _label(out, label)


# --------------------------------------------------------------------------
# Second increment (gen#368): blocks, straps, bands, lanterns, roll mats, pumps, baseball,
# swimming, team and racket sports.
# --------------------------------------------------------------------------

PAPER2 = "#f4f4ee"
GLOW = "#fff2b8"


def yoga_block(paint: str, fill: Fill, label: str | None, material: str = "foam") -> list[str]:
    """A yoga block: a slab seen from a corner; ``cork`` is flecked, ``foam`` has a gloss line."""
    out = [
        _path("M70,196 L120,152 L350,152 L300,196 Z", _tint(fill.base, 0.3)),
        _path("M300,196 L350,152 L350,262 L300,310 Z", _shade(fill.base, 0.3)),
        _rect(70, 196, 230, 114, paint, 8),
    ]
    if material.lower() == "cork":
        out += [_ell(x, y, 5, 3, "#8a5a32", 1) for x, y in ((110, 230), (170, 262), (220, 224), (260, 276), (140, 288), (250, 242))]
    else:
        out.append(_highlight("M88,214 L282,214", 5, 0.5))
    return _label(out, label)


def yoga_strap(paint: str, fill: Fill, label: str | None, buckle: str = "ring") -> list[str]:
    """A yoga strap rolled up, as it is sold: a coil of woven webbing seen from its face, its
    width shown at the side, and a tail ending in a ``ring`` (two D-rings) or a ``clip`` buckle."""
    dark = _shade(fill.base, 0.3)
    cx, cy, r = 162, 190, 124
    out = [
        _light(LIGHT),
        _shadow(206, 352, 166),
        *_shaded(f"M{cx},{cy - r} L{cx + 52},{cy - r + 8} A{r},{r} 0 0 1 {cx + 52},{cy + r + 8} L{cx},{cy + r} Z", dark, LIGHT),
        *_shaded(f"M{cx + 40},{cy + r - 8} Q{cx + 120},{cy + r + 20} 316,{cy + 112} L330,{cy + 158} Q{cx + 110},{cy + r + 70} {cx + 20},{cy + r + 26} Z", paint, LIGHT),
        _line(f"M{cx + 60},{cy + r + 18} Q{cx + 120},{cy + r + 38} 320,{cy + 134}", 1.4, ' class="weave" stroke-dasharray="4 4" stroke-opacity=".45"'),
        *_shaded(_disk(cx, cy, r), paint, LIGHT),
        _line(" ".join(_disk(cx, cy, rr) for rr in range(26, r, 14)), 1.6, ' class="turn" stroke-opacity=".45"', dark),
        _ell(cx, cy, 16, 16, PAPER2, 2.4),
        _highlight(f"M{cx - 104},{cy - 20} Q{cx - 96},{cy - 86} {cx - 30},{cy - 110}", 7, 0.45),
    ]
    if buckle.lower() == "clip":
        out += [
            *_shaded("M312,300 L372,288 L382,338 L322,350 Z", FABRIC_DARK, LIGHT),
            _path("M346,294 L354,344", INK, 2.4, ' class="clip"'),
        ]
    else:
        out += [
            _path("M318,286 Q372,268 382,312 Q392,356 340,360 Z", "none", 7, ' class="d-ring"', POLE),
            _path("M334,282 Q388,264 396,310 Q400,352 354,356 Z", "none", 7, ' class="d-ring"', POLE),
        ]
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
        out = [_ell(200, 200, 150, 84, paint), _ell(200, 200, 112, 52, PAPER2), _highlight("M96,160 Q150,124 220,122", 5, 0.5)]
    return _label(out, label)


def lantern(paint: str, fill: Fill, label: str | None, style: str = "led") -> list[str]:
    """A camping lantern: an ``led`` glass body with a base and cap, or a ``collapsible`` concertina."""
    dark = _shade(fill.base, 0.35)
    out = [_line("M150,128 Q200,40 250,128", 9, stroke=INK)]
    if style.lower() == "collapsible":
        for i in range(4):
            y = 310 - i * 44
            out.append(_path(f"M{140 - i * 4},{y} L{260 + i * 4},{y} L{250 + i * 4},{y - 44} L{150 - i * 4},{y - 44} Z", paint if i % 2 == 0 else dark, 2.4))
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
    """A camping foam mat: ``rolled`` up, seen from its spiral end, with two straps, or
    ``folded`` into a concertina stack whose top shows its egg-crate dimples."""
    dark = _shade(fill.base, 0.3)
    if form.lower() == "folded":
        out = [_light(LIGHT), _shadow(196, 356, 170)]
        for i in range(6):
            y = 330 - i * 40
            out += _shaded(f"M40,{y} L300,{y} L360,{y - 32} L360,{y - 72} L300,{y - 40} L40,{y - 40} Z", paint if i % 2 == 0 else dark, LIGHT)
        out += [
            *_shaded("M40,90 L300,90 L360,58 L100,58 Z", _tint(fill.base, 0.15), LIGHT),
            _line(" ".join(f"M{x},{y} l8,0" for y in (68, 78) for x in range(90, 320, 22)), 3, ' class="dimple" stroke-opacity=".35"', dark),
            _highlight("M52,104 L288,104", 5, 0.45),
        ]
        return _label(out, label)
    body = "M100,72 L312,72 A62,128 0 0 1 312,328 L100,328 Z"
    turns = " ".join(_ellipse_d(100 + k, 200, 62 * k / 6, 128 * k / 6) for k in range(2, 6))
    return _label([
        _light(LIGHT),
        _shadow(206, 352, 170),
        *_shaded(body, paint, LIGHT),
        _line(" ".join(f"M106,{y} L312,{y}" for y in range(96, 316, 22)), 1.4, ' class="ridge" stroke-opacity=".3"', dark),
        _path("M170,70 L194,70 L194,330 L170,330 Z", FABRIC_DARK, 2.4, ' class="strap"'),
        _path("M256,70 L280,70 L280,330 L256,330 Z", FABRIC_DARK, 2.4, ' class="strap"'),
        *_shaded(_ellipse_d(100, 200, 62, 128), _tint(fill.base, 0.2), LIGHT),
        _line(turns, 2.4, ' class="turn"', dark),
        _ell(100, 200, 8, 16, dark, 2),
        _highlight("M120,90 L300,90", 7, 0.45),
    ], label)


def bike_pump(paint: str, fill: Fill, label: str | None, style: str = "floor") -> list[str]:
    """A bike pump: a ``floor`` pump (a barrel on a two-footed base, a gauge, a T handle and a
    hose) or a ``hand`` pump laid on the diagonal (a barrel, a head and a folding handle)."""
    dark = _shade(fill.base, 0.35)
    if style.lower() == "hand":
        return _label([
            _light(LIGHT),
            _shadow(200, 356, 160),
            *_tilted([
                *_shaded("M44,176 L96,176 L96,224 L44,224 Z", FABRIC_DARK, LIGHT),
                *_shaded("M96,168 Q96,160 104,160 L300,160 L300,240 L104,240 Q96,240 96,232 Z", paint, LIGHT),
                *_shaded("M300,154 L346,154 Q362,154 362,170 L362,230 Q362,246 346,246 L300,246 Z", dark, LIGHT),
                _rect(362, 186, 22, 28, POLE, 4, 2.4),
                _line("M120,182 L290,182", 1.4, ' stroke-opacity=".3"'),
                _highlight("M110,172 L292,172", 6, 0.5),
            ], -34),
        ], label)
    return _label([
        _light(LIGHT),
        _shadow(200, 352, 160),
        _line("M240,300 Q330,320 324,200 Q318,120 270,100", 9, stroke=INK),
        *_shaded("M48,326 Q48,312 64,312 L336,312 Q352,312 352,326 L352,344 L48,344 Z", FABRIC_DARK, LIGHT),
        *_shaded("M154,96 L246,96 L246,318 L154,318 Z", paint, LIGHT),
        _rect(188, 52, 24, 48, POLE, 4, 2.4),
        *_shaded("M56,40 Q56,28 70,28 L330,28 Q344,28 344,40 L344,58 Q344,70 330,70 L70,70 Q56,70 56,58 Z", FABRIC_DARK, LIGHT),
        *_shaded(_disk(200, 250, 56), dark, LIGHT),
        _ell(200, 250, 42, 42, PAPER2, 2.4, ' class="gauge"'),
        _line("M200,250 L224,222", 3),
        _highlight("M170,110 L170,206", 8, 0.5),
    ], label)


def _tilted(parts: list[str], angle: float, cx: float = 200, cy: float = 200) -> list[str]:
    return [f'<g transform="rotate({angle:g} {cx:g} {cy:g})">', *parts, "</g>"]


def baseball_bat(paint: str, fill: Fill, label: str | None, material: str = "wood") -> list[str]:
    """A baseball bat on the slant, at twice its true thickness: a knob, a thin handle tapering
    into the barrel; ``wood`` shows its grain, ``alloy`` a wrapped grip and an end cap."""
    dark = _shade(fill.base, 0.35)
    bat = "M40,186 L150,188 Q214,174 252,168 L360,168 Q390,168 390,200 Q390,232 360,232 L252,232 Q214,226 150,212 L40,214 Z"
    parts = [*_shaded(bat, paint, LIGHT), *_shaded(_ellipse_d(32, 200, 12, 26), dark, LIGHT)]
    if material.lower() == "alloy":
        parts += [
            _path("M44,187 L140,188 L140,212 L44,213 Z", FABRIC_DARK, 2, ' class="grip"'),
            _line(" ".join(f"M{x},213 L{x + 12},187" for x in range(48, 136, 12)), 1.4, ' stroke-opacity=".5"', "#ffffff"),
            _line("M362,170 Q374,200 362,230", 3, ' class="end-cap" stroke-opacity=".6"'),
        ]
    else:
        parts.append(_line("M160,204 Q260,196 380,202 M200,192 Q280,184 372,184 M230,216 Q300,214 370,218", 1.4, ' class="grain" stroke-opacity=".35"', dark))
    parts.append(_highlight("M160,194 Q214,182 256,178 L356,178", 6, 0.5))
    return _label([_light(LIGHT), _shadow(200, 330, 150), *_tilted(parts, -32)], label)


def baseball_glove(paint: str, fill: Fill, label: str | None, position: str = "infield") -> list[str]:
    """A baseball glove: four fingers, a thumb and a web; the ``outfield`` glove has a deeper web."""
    dark = _shade(fill.base, 0.35)
    out = [
        _path("M118,336 Q84,250 100,196 L108,112 Q112,92 134,98 L148,172 L162,72 Q168,52 188,58 L192,170 L216,68 Q224,50 242,58 L244,172 L270,102 Q282,86 296,98 Q294,190 304,244 Q314,304 272,340 Z", paint),
        _path("M112,252 Q60,232 48,192 Q54,172 80,192 Z", dark, 2.4),
        _line("M150,200 Q200,250 262,196", 3, ' stroke-dasharray="6 4"', dark),
        _line("M130,310 Q200,336 262,310", 2.4, ' stroke-dasharray="5 4"', dark),
    ]
    if position.lower() == "outfield":
        out += [_path("M150,172 L192,172 L244,172 L222,236 L170,236 Z", dark, 2.4), _line("M170,236 L192,172 M222,236 L192,172", 2)]
    else:
        out.append(_path("M168,172 L220,172 L206,212 L182,212 Z", dark, 2.4))
    return _label(out, label)


def baseball(paint: str, fill: Fill, label: str | None, cover: str = "leather") -> list[str]:
    """A baseball: a ball with two curved seams; a ``synthetic`` cover adds a band round it."""
    stitch = "#c8312e"
    out = [
        _ell(200, 200, 112, 112, paint),
        _line("M138,108 Q184,200 138,292", 3, stroke=stitch),
        _line("M262,108 Q216,200 262,292", 3, stroke=stitch),
        _line("M138,108 Q184,200 138,292", 9, ' stroke-dasharray="2 12" stroke-opacity=".9"', stitch),
        _line("M262,108 Q216,200 262,292", 9, ' stroke-dasharray="2 12" stroke-opacity=".9"', stitch),
        _highlight("M120,160 Q132,130 168,114", 5, 0.5),
    ]
    if cover.lower() == "synthetic":
        out.append(_line("M90,204 Q200,226 310,204", 8, ' stroke-opacity=".55"', _shade(fill.base, 0.4)))
    return _label(out, label)


def batting_helmet(paint: str, fill: Fill, label: str | None, flaps: str = "single") -> list[str]:
    """A batting helmet: a dome with a bill and an ear flap on one side or on ``double`` sides."""
    dark = _shade(fill.base, 0.35)
    out = [
        _path("M70,260 Q70,100 200,100 Q330,100 330,260 L330,282 L70,282 Z", paint),
        _path("M72,252 Q24,262 20,288 L150,288 L150,270 Z", dark, 2.6),
        _path("M236,206 Q338,196 338,262 Q338,322 272,322 Q240,296 236,262 Z", dark),
        _ell(210, 150, 6, 6, INK, 1), _ell(236, 134, 6, 6, INK, 1), _ell(176, 136, 6, 6, INK, 1),
        _highlight("M96,196 Q104,146 160,120", 5, 0.5),
    ]
    if flaps.lower() == "double":
        out.append(_path("M164,206 Q62,196 62,262 Q62,322 128,322 Q160,296 164,262 Z", dark))
    return _label(out, label)


def swim_goggles(paint: str, fill: Fill, label: str | None, lens: str = "clear") -> list[str]:
    """Swimming goggles: two lenses on a nose bridge and a strap; ``mirrored`` lenses are dark."""
    glass = "#4b5d78" if lens.lower() == "mirrored" else "#cfe8f5"
    out = [
        _line("M24,190 Q200,120 376,190", 14, stroke=INK),
        _line("M24,190 Q200,120 376,190", 9, stroke=paint),
        _ell(128, 214, 62, 46, paint),
        _ell(272, 214, 62, 46, paint),
        _ell(128, 214, 46, 32, glass, 2.4),
        _ell(272, 214, 46, 32, glass, 2.4),
        _line("M188,212 L212,212", 8),
        _highlight("M100,200 Q112,188 136,186", 4, 0.6),
        _highlight("M244,200 Q256,188 280,186", 4, 0.6),
    ]
    return _label(out, label)


def swim_cap(paint: str, fill: Fill, label: str | None, material: str = "silicone") -> list[str]:
    """A swim cap: a dome; ``lycra`` shows panel seams, ``silicone`` a smooth gloss."""
    out = [_path("M64,282 Q64,92 200,92 Q336,92 336,282 Q200,318 64,282 Z", paint)]
    if material.lower() == "lycra":
        out += [_line("M200,92 L200,300 M138,100 Q118,200 146,296 M262,100 Q282,200 254,296", 2, ' stroke-opacity=".55"')]
    else:
        out += [_highlight("M104,200 Q108,130 160,110", 6, 0.55), _line("M70,276 Q200,308 330,276", 3, ' stroke-opacity=".5"')]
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
        out += [_line(f"M{cx - 56},{y} Q{cx},{y + 14} {cx + 56},{y}", 2.4, ' stroke-opacity=".6"') for y in cuts]
    return _label(out, label)


def football(paint: str, fill: Fill, label: str | None, panels: str = "classic") -> list[str]:
    """A football: ``classic`` black pentagon panels, or ``modern`` swirling thermal panels."""
    dark = _shade(fill.base, 0.55)
    out = [_ell(200, 200, 120, 120, paint)]
    if panels.lower() == "modern":
        out.append(_path("M200,142 L252,172 L252,228 L200,258 L148,228 L148,172 Z", _tint(fill.base, 0.35), 2.4))
        out += [_line(f"M{a},{b} L{c},{d}", 2.4, ' stroke-opacity=".7"') for a, b, c, d in ((200, 142, 200, 84), (252, 172, 304, 142), (252, 228, 304, 258), (200, 258, 200, 316), (148, 228, 96, 258), (148, 172, 96, 142))]
    else:
        out += [_path("M200,150 L246,184 L228,236 L172,236 L154,184 Z", dark, 2.4)]
        out += [_line(f"M{a},{b} L{c},{d}", 2.4, ' stroke-opacity=".7"') for a, b, c, d in ((200, 150, 200, 88), (246, 184, 304, 164), (228, 236, 266, 292), (172, 236, 134, 292), (154, 184, 96, 164))]
    out.append(_highlight("M112,150 Q126,118 166,100", 5, 0.5))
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
        out.append(_line(f"M{200 + dx:.1f},{150 - hy:.1f} L{200 + dx:.1f},{150 + hy:.1f}", 1.4, ' stroke-opacity=".6"'))
        out.append(_line(f"M{200 - hx:.1f},{150 + dy:.1f} L{200 + hx:.1f},{150 + dy:.1f}", 1.4, ' stroke-opacity=".6"'))
    out += [_path("M172,250 L200,300 L228,250 Z", paint), _rect(186, 296, 28, 76, dark, 8)]
    return _label(out, label)


def badminton_set(paint: str, fill: Fill, label: str | None, players: str = "2") -> list[str]:
    """A badminton set: two or four rackets fanned out over a shuttlecock."""
    angles = (-34, -11, 11, 34) if players == "4" else (-20, 20)
    out = []
    for a in angles:
        out += _tilted([_ell(200, 130, 40, 54, paint), _ell(200, 130, 28, 40, PAPER2, 2), _line("M200,90 L200,170 M172,130 L228,130", 1.2, ' stroke-opacity=".5"'), _line("M200,184 L200,300", 6), _rect(192, 296, 16, 40, _shade(fill.base, 0.35), 5)], a, 200, 336)
    out += [_path("M176,356 L224,356 L212,334 L188,334 Z", PAPER2, 2), _ell(200, 366, 14, 8, INK, 2)]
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


def _solid_wheel(cx: float, cy: float, r: float) -> list[str]:
    """A scooter's solid urethane wheel: lit, round a metal core."""
    return [*_shaded(_disk(cx, cy, r), TIRE, LIGHT), _ell(cx, cy, r * 0.55, r * 0.55, POLE, 2, ' class="core"'), _ell(cx, cy, 5, 5, INK)]


def _bar(x0: float, y0: float, x1: float, y1: float, half: float) -> str:
    """A straight bar from ``(x0, y0)`` to ``(x1, y1)``, ``2 * half`` thick, as a filled path."""
    length = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / length * half, (x1 - x0) / length * half
    return _poly([(x0 + px, y0 + py), (x1 + px, y1 + py), (x1 - px, y1 - py), (x0 - px, y0 - py)])


def _wheel(cx: float, cy: float, r: float, tire: float) -> list[str]:
    """A spoked wheel: a lit rubber tire (``class="tire"``) of width ``tire`` round a metal rim,
    the spokes and the hub."""
    d = _ring(cx, cy, r + tire / 2, r - tire / 2)
    inner = r - tire / 2
    return [
        _path(d, TIRE, 1.6, ' class="tire"'),
        f'<path d="{d}" fill="url(#{LIGHT})"/>',
        _path(_ring(cx, cy, inner, inner - 5), POLE, 1.2, ' class="rim"'),
        _line(" ".join(f"M{cx:g},{cy:g} L{cx + (inner - 5) * math.cos(k * math.pi / 8):.1f},{cy + (inner - 5) * math.sin(k * math.pi / 8):.1f}" for k in range(16)), 1, ' stroke-opacity=".45"'),
        _ell(cx, cy, 6, 6, POLE, 2),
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
    return (
        '<g opacity=".6">'
        f"{_line(f'M{rx},{cy} L{x},{y}', 4)}"
        f"{wheel}"
        f"{_ell(x, y, 3, 3, INK)}"
        "</g>"
    )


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
        "kids": (54, 9, 82, 318, 292, 210, 208),
        "electric": (62, 9, 90, 310, 274, 168, 164),
    }.get(kind, (64, 6, 92, 308, 275, 168, 168))
    cy = by
    bx, sx, hx = 198, 168, 262
    out = [_light(LIGHT), _shadow(200, cy + r + tire / 2 + 2, 176)]
    out += [_stabilizer(rx, cy, r, tire, dark)] if kind == "kids" else []
    out += [*_wheel(rx, cy, r, tire), *_wheel(fx, cy, r, tire)]
    if kind == "mountain":  # the tread: short dashes round each tire's outer edge
        out += [_ell(x, cy, r + tire / 2 + 1, r + tire / 2 + 1, "none", 6, ' class="tread" stroke-dasharray="5 9"') for x in (rx, fx)]
    frame = fill.base
    tubes = [
        (f"M{bx},{by} L{sx},{sy} L{rx},{cy} L{bx},{by}", TUBE, "", frame),
        (f"M{sx},{sy} L{hx},{hy}", TUBE, ' class="top-tube"', frame),
        (f"M{hx},{hy} L{bx},{by}", TUBE * 2.5 if kind == "electric" else TUBE, ' class="down-tube"', frame),
        (f"M{hx},{hy} L{fx},{cy}", 7 if kind != "mountain" else 11, "", POLE if kind == "mountain" else frame),
    ]
    # Every outline goes down before any paint, so a tube's joint with the next stays open.
    if _luminance(frame) >= FRAME_PALE:
        out += [_line(d, width + 2 * LW, ' class="tube-outline"') for d, width, _, _ in tubes]
    out += [_line(d, width, extra, stroke=color) for d, width, extra, color in tubes]
    out += [
        _line(f"M{sx},{sy} L{sx - 6},{sy - 22}", 5),
        *_shaded(f"M{sx - 28},{sy - 24} Q{sx - 6},{sy - 36} {sx + 20},{sy - 26} L{sx + 18},{sy - 18} L{sx - 28},{sy - 17} Z", FABRIC_DARK, LIGHT),
        _line(f"M{bx - 16},{by + 8} L{bx + 16},{by - 8}", 5),
        _path(_ring(bx, by, 24, 13), POLE, 2, ' class="chainring"'),
        _ell(bx, by, 11, 11, dark),
    ]
    if kind == "road":
        out += [_line(f"M{hx},{hy} L{hx + 4},{hy - 22}", 5), _line(f"M{hx + 4},{hy - 22} Q{hx + 34},{hy - 30} {hx + 30},{hy + 6}", 5)]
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
        out += [_line(f"M{hx - 4},{hy - 24} L{hx + 6},{hy} M{hx - 20},{hy - 26} L{hx + 28},{hy - 26}", 5), _line(f"M{hx + 6},{hy + 12} L{fx - 8},{cy - 34}", 4, stroke=INK)]
    return _label(out, label)


def bike_helmet(paint: str, fill: Fill, label: str | None, style: str = "road") -> list[str]:
    """A bike helmet: ``road`` (a sleek shell with long vents), ``mountain`` (a peak at the front)
    or ``kids`` (a rounder shell with a dial at the back)."""
    kind = style.lower()
    dark = _shade(fill.base, 0.4)
    if kind == "kids":
        shell = "M70,262 Q58,120 200,104 Q342,120 330,262 Q330,284 306,284 L94,284 Q70,284 70,262 Z"
    elif kind == "mountain":
        shell = "M64,262 Q70,116 200,104 Q324,112 336,240 L336,262 Q336,284 312,284 L88,284 Q64,284 64,262 Z"
    else:
        shell = "M52,276 Q58,128 186,108 Q310,102 352,222 L360,268 Q360,284 336,284 L76,284 Q52,284 52,276 Z"
    out = [_path(shell, paint)]
    vent = [(110, 154), (170, 140), (230, 140), (290, 154)] if kind != "kids" else [(130, 150), (200, 138), (270, 150)]
    for x, y in vent:
        out.append(_path(f"M{x - 16},{y + 40} Q{x},{y - 6} {x + 16},{y + 40} Z" if kind != "road" else f"M{x - 22},{y + 46} Q{x},{y} {x + 22},{y + 46} Z", dark, 2))
    out.append(_path("M64,262 L336,262 L336,284 Q336,292 322,292 L78,292 Q64,292 64,284 Z", dark, 2.4))
    out.append(_line("M150,292 Q150,330 190,346 M250,292 Q250,330 210,346", 5))
    out.append(_rect(186, 338, 28, 18, POLE, 4, 2.4))
    if kind == "mountain":
        out.append(_path("M300,214 L384,236 Q392,250 372,254 L296,246 Z", dark))
    if kind == "kids":
        out.append(_ell(84, 238, 14, 14, dark, 2.4))
    out.append(_highlight("M96,196 Q112,150 160,128", 5, 0.5))
    return _label(out, label)


def kayak(paint: str, fill: Fill, label: str | None, style: str = "sit_on_top", seats: str = "1") -> list[str]:
    """A kayak on the slant, seen from above its side, a paddle across it: a ``sit_on_top``
    hull with a molded seat (and a footwell) for each of its ``seats``, or an ``inflatable``
    one, two side tubes round a floor, with a valve and a seat for each."""
    count = 2 if str(seats) == "2" else 1
    dark = _shade(fill.base, 0.35)
    seat_x = (200,) if count == 1 else (140, 262)
    deck = "M14,214 Q90,140 200,134 Q312,134 386,186 Q312,236 200,242 Q100,240 14,214 Z"
    side = "M14,214 Q100,240 200,242 Q312,236 386,186 Q350,266 200,282 Q70,280 14,214 Z"
    out = [*_shaded(side, dark, LIGHT)]
    if style.lower() == "inflatable":
        out += [
            *_shaded(deck, paint, LIGHT),
            *_shaded("M64,206 Q120,164 200,160 Q290,160 340,190 Q290,218 200,222 Q120,222 64,206 Z", _tint(fill.base, 0.45), LIGHT),
            _line("M100,226 L106,174 M160,236 L164,162 M240,234 L244,160 M300,222 L306,170", 1.6, ' class="tube-seam" stroke-opacity=".45"'),
            _ell(360, 182, 7, 7, POLE, 2.4, ' class="valve"'),
        ]
    else:
        out += [*_shaded(deck, paint, LIGHT), _line("M40,222 Q200,262 376,198", 2.4, ' stroke-opacity=".4"')]
        for x in seat_x:
            out.append(_ell(x + 44, 196, 26, 10, dark, 2, ' class="footwell"'))
    for x in seat_x:
        out += [_ell(x, 190, 36, 16, dark, 2.4), _path(f"M{x - 34},{186} Q{x - 40},{150} {x - 22},{146} L{x - 6},{146} Q{x + 4},{150} {x + 2},{184} Z", FABRIC_DARK, 2.4, ' class="seat"')]
    out += [
        _path(_bar(110, 268, 300, 128, 4), POLE, 2),
        *_shaded("M84,300 Q78,272 100,262 L122,262 Q134,284 116,300 Q98,312 84,300 Z", FABRIC_DARK, LIGHT),
        *_shaded("M290,130 Q282,104 306,96 L326,98 Q336,120 318,134 Q300,144 290,130 Z", FABRIC_DARK, LIGHT),
        _highlight("M60,200 Q120,160 190,154", 6, 0.5),
    ]
    # turned and enlarged about the hull's middle, so the hull spans the picture's width
    slant = '<g transform="translate(200 206) rotate(-24) scale(1.12) translate(-200 -208)">'
    return _label([_light(LIGHT), _shadow(200, 348, 180), slant, *out, "</g>"], label)


def kick_scooter(paint: str, fill: Fill, label: str | None, style: str = "folding") -> list[str]:
    """A kick scooter: ``folding`` (a hinge and a rear brake), ``stunt`` (small hard wheels, a
    wide bar) or ``commuter`` (large air-filled wheels), its deck gripped and lit."""
    kind = style.lower()
    dark = _shade(fill.base, 0.35)
    r, rx, fx = {"commuter": (58, 100, 304), "stunt": (30, 116, 288)}.get(kind, (40, 112, 292))
    cy = 306 - r
    wheels = [*_wheel(rx, cy, r, 14), *_wheel(fx, cy, r, 14)] if kind == "commuter" else [*_solid_wheel(rx, cy, r), *_solid_wheel(fx, cy, r)]
    out = [
        _light(LIGHT),
        _shadow(200, 312, 170),
        *_shaded(_bar(fx - 4, cy, fx + 8, 58, 9), fill.base, LIGHT),
        *wheels,
        *_shaded(f"M{rx + 2},284 L{fx - 2},284 Q{fx + 6},284 {fx + 6},292 L{fx + 6},300 Q{fx + 6},308 {fx - 2},308 L{rx + 2},308 Q{rx - 6},308 {rx - 6},300 L{rx - 6},292 Q{rx - 6},284 {rx + 2},284 Z", paint, LIGHT),
        _path(f"M{rx + 8},280 L{fx - 8},280 L{fx - 8},288 L{rx + 8},288 Z", FABRIC_DARK, 1.6, ' class="grip"'),
        _path(_bar(fx - 30, 58, fx + 42, 58, 4), POLE, 2),
        *_shaded(_bar(fx - 46, 58, fx - 22, 58, 9), FABRIC_DARK, LIGHT),
        *_shaded(_bar(fx + 34, 58, fx + 58, 58, 9), FABRIC_DARK, LIGHT),
        _highlight(f"M{rx + 6},{292} L{fx - 10},{292}", 4, 0.5),
    ]
    if kind == "folding":
        out += [_rect(fx - 6, 168, 22, 16, POLE, 4, 2.4), *_shaded(f"M{rx - 20},{cy - 32} Q{rx},{cy - 54} {rx + 24},{cy - 32} L{rx + 20},{cy - 26} Q{rx},{cy - 42} {rx - 16},{cy - 26} Z", dark, LIGHT)]
    elif kind == "stunt":
        out += [_rect(fx - 10, 112, 28, 16, POLE, 4, 2.4), _path(_bar(fx - 52, 58, fx + 64, 58, 4), POLE, 2)]
    else:
        out += [_line(f"M{fx + 8},58 L{fx + 24},40", 6), *_shaded(f"M{rx - 34},{cy - 46} Q{rx},{cy - 72} {rx + 34},{cy - 46} L{rx + 30},{cy - 40} Q{rx},{cy - 60} {rx - 30},{cy - 40} Z", dark, LIGHT)]
    return _label(out, label)


def skateboard(paint: str, fill: Fill, label: str | None, style: str = "street") -> list[str]:
    """A skateboard seen from below on the slant, its graphic side up: a ``street`` deck (a
    kicktail at each end, small hard wheels), a ``cruiser`` (a short wide deck, one tail and big
    soft wheels) or a ``longboard`` (a long pintail deck); each on two trucks and four wheels."""
    kind = style.lower()
    dark = _shade(fill.base, 0.35)
    half = {"cruiser": 64, "longboard": 56}.get(kind, 54)
    x0, x1 = {"cruiser": (60, 340), "longboard": (14, 386)}.get(kind, (30, 370))
    y0, y1 = 200 - half, 200 + half
    if kind == "longboard":
        deck = f"M{x0},200 Q{x0 + 70},{y0} 200,{y0} Q{x1 - 70},{y0} {x1},200 Q{x1 - 70},{y1} 200,{y1} Q{x0 + 70},{y1} {x0},200 Z"
    elif kind == "cruiser":
        deck = f"M{x0 + 40},{y0} L{x1 - 60},{y0} Q{x1},{y0} {x1},200 Q{x1},{y1} {x1 - 60},{y1} L{x0 + 40},{y1} Q{x0},{y1 - 20} {x0},200 Q{x0},{y0 + 20} {x0 + 40},{y0} Z"
    else:
        deck = f"M{x0 + half},{y0} L{x1 - half},{y0} A{half},{half} 0 0 1 {x1 - half},{y1} L{x0 + half},{y1} A{half},{half} 0 0 1 {x0 + half},{y0} Z"
    wheel_w, wheel_h = (34, 26) if kind != "street" else (26, 20)
    parts = [*_shaded(deck, paint, LIGHT)]
    for tx in (x0 + (x1 - x0) * 0.22, x1 - (x1 - x0) * 0.22):
        parts += [
            *_shaded(f"M{tx - wheel_w / 2},{y0 - wheel_h - 4} L{tx + wheel_w / 2},{y0 - wheel_h - 4} L{tx + wheel_w / 2},{y0 + 8} L{tx - wheel_w / 2},{y0 + 8} Z", WHEEL, LIGHT),
            *_shaded(f"M{tx - wheel_w / 2},{y1 - 8} L{tx + wheel_w / 2},{y1 - 8} L{tx + wheel_w / 2},{y1 + wheel_h + 4} L{tx - wheel_w / 2},{y1 + wheel_h + 4} Z", WHEEL, LIGHT),
            _path(_bar(tx, y0 + 4, tx, y1 - 4, 7), POLE, 2, ' class="truck"'),
            _rect(tx - 22, 186, 44, 28, POLE, 4, 2),
        ]
    parts += [
        _path(_ellipse_d(200, 200, (x1 - x0) * 0.16, half * 0.5), _tint(fill.base, 0.35), 1.6, ' class="graphic"'),
        _line(f"M{x0 + half},{y0 + 10} L{x1 - half},{y0 + 10}", 1.4, ' stroke-opacity=".35"', dark),
        _highlight(f"M{x0 + half},{y0 + 18} L{x1 - half - 40},{y0 + 18}", 6, 0.5),
    ]
    return _label([_light(LIGHT), _shadow(200, 352, 160), *_tilted(parts, -30)], label)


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
