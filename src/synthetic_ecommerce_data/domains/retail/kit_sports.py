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
camp_chair      a folding chair from the front, lit, with   arms
                or without arms and a cup holder
yoga_mat        a mat laid flat, its far end curled, or     state
                rolled up and strapped
dumbbell        a bar with hexagonal or rounded heads       style
kettlebell      a round body under a flat-topped handle     (none)
foam_roller     a cylinder, smooth or with a grid of        texture
                raised bumps (one ``class="bump"`` each)
yoga_block      a slab, foam (gloss) or cork (flecks)       material
yoga_strap      a coil and a tail, D-rings or a clip        buckle
resistance_band a woven loop standing as a ring, or a       form
                coiled tube with two foam handles
lantern         a lit LED globe or a pulled-up pleated      style
                diffuser, under a cap and a wire bail
roll_mat        a rolled mat or a folded stack              form
bike_pump       a floor pump with a gauge or a hand pump    style
baseball_bat    a bat, wood (grain) or alloy (grip tape)    material
baseball_glove  a glove, infield or deeper outfield web     position
baseball        a lit ball, red-stitched leather or a       cover
                molded synthetic seam
batting_helmet  a helmet with one ear flap or two           flaps
swim_goggles    two lenses and a strap, clear or mirrored   lens
swim_cap        a lit dome, glossy silicone or panelled     material
                matte lycra
kickboard       a foam float, its side showing, plain or    grips
                with hand cut-outs
swim_armbands   a pair from the front, two or three         chambers
                welded chambers each
football        a ball, classic or modern panels            panels
tennis_racket   a lit racket on the diagonal, open or       strings
                dense strings
badminton_set   two or four rackets over a shuttlecock      players
picnic_blanket  a checked blanket folded and strapped,      backing
                plain or a waterproof backing
bicycle         a road, mountain, kids or electric bike     style
bike_helmet     a road, mountain or kids shell              style
kayak           a sit-on-top hull or inflatable tubes,      style, seats
                one seat or two
kick_scooter    a folding, stunt or commuter scooter        style
skateboard      a street deck, a cruiser or a longboard     style
==============  ==========================================  =====================

The camping chair, yoga mat, resistance band, lantern, baseball, swim cap, kickboard, armbands,
tennis racket and picnic blanket are drawn textured (gen#1202): one light from the upper left
(``LIGHT``), a highlight, and a shadow on the ground; each fills half of the product area.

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
    LW_DETAIL,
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


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path's ``d``, so it takes the light (``_shaded``)."""
    return f"M{cx - rx:.1f},{cy:.1f} A{rx:g},{ry:g} 0 1 0 {cx + rx:.1f},{cy:.1f} A{rx:g},{ry:g} 0 1 0 {cx - rx:.1f},{cy:.1f} Z"


def _board(dx: float = 0, dy: float = 0) -> str:
    """A kickboard's face, its nose rounded, moved by (dx, dy)."""
    pts = ((60, 350), (60, 124), (60, 36), (148, 36), (252, 36), (340, 36), (340, 124), (340, 350), (340, 358), (330, 358), (70, 358), (60, 358), (60, 350))
    x = [f"{px + dx:g},{py + dy:g}" for px, py in pts]
    return f"M{x[0]} L{x[1]} Q{x[2]} {x[3]} L{x[4]} Q{x[5]} {x[6]} L{x[7]} Q{x[8]} {x[9]} L{x[10]} Q{x[11]} {x[12]} Z"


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
    """A folding camping chair from the front: a ripstop back and seat with piped edges on
    crossed legs; ``yes`` adds armrests and a mesh cup holder."""
    dark = _shade(fill.base, 0.3)
    pole = [
        _line("M80,214 L56,352 M320,214 L344,352 M92,352 L308,232 M308,352 L92,232", 11, stroke=INK),
        _line("M80,214 L56,352 M320,214 L344,352 M92,352 L308,232 M308,352 L92,232", 7, stroke=POLE),
    ]
    out = [
        _light(LIGHT),
        _shadow(200, 354, 170),
        *pole,
        *_shaded("M70,44 Q200,22 330,44 L320,214 Q200,230 80,214 Z", paint, LIGHT),
        _line(" ".join(f"M{x},{40 if x in (130, 270) else 34} L{x + (-2 if x < 200 else 2)},{214}" for x in range(100, 320, 30)), 1, ' stroke-opacity=".18"'),
        _line(" ".join(f"M{76 + y / 40:.0f},{y} L{324 - y / 40:.0f},{y}" for y in range(70, 212, 30)), 1, ' stroke-opacity=".18"'),
        _line("M70,44 Q200,22 330,44", 6, ' stroke-opacity=".7"', dark),
        *_shaded("M76,208 Q200,234 324,208 L346,272 Q200,300 54,272 Z", dark, LIGHT),
        _line("M60,268 Q200,294 340,268", 3, ' stroke-opacity=".5"', _shade(fill.base, 0.5)),
        _highlight("M92,62 L86,196", 10, 0.4),
    ]
    if arms.lower() == "yes":
        out += [
            _line("M60,190 L72,262 M340,190 L328,262", 9, stroke=INK),
            _line("M60,190 L72,262 M340,190 L328,262", 5, stroke=POLE),
            _rect(30, 172, 76, 22, dark, 8),
            _rect(294, 172, 76, 22, dark, 8),
            _path("M32,172 L36,138 L76,138 L80,172 Z", FABRIC_DARK, 2.4),
            _line("M40,146 L72,146 M38,158 L76,158 M48,140 L46,170 M64,140 L66,170", 1.2, ' stroke-opacity=".5"', "#ffffff"),
            _ell(56, 138, 20, 6, FABRIC_DARK, 2.4),
        ]
    return _label(out, label)


def yoga_mat(paint: str, fill: Fill, label: str | None, state: str = "flat") -> list[str]:
    """A yoga mat: laid ``flat`` in perspective, its far end still curled, with its grip texture
    and alignment line; or ``rolled`` up, seen from its spiral end, a carry strap round it."""
    dark = _shade(fill.base, 0.3)
    edge = _shade(fill.base, 0.45)
    if state.lower() == "rolled":
        # the roll's front end (F, radius 120) and its back end (B, radius 98), up and to the right
        (fx, fy, fr), (bx, by, br) = (152, 236, 120), (272, 128, 98)
        nx, ny = 0.651, 0.759  # the normal to the roll's axis, pointing down and to the right
        body = (
            f"M{fx - fr * nx:.1f},{fy - fr * ny:.1f} L{bx - br * nx:.1f},{by - br * ny:.1f} "
            f"A{br},{br} 0 0 1 {bx + br * nx:.1f},{by + br * ny:.1f} L{fx + fr * nx:.1f},{fy + fr * ny:.1f} Z"
        )
        turns = [(fx + (12 + 21 * t) * math.cos(t * 2 * math.pi + 2.4), fy + (12 + 21 * t) * math.sin(t * 2 * math.pi + 2.4)) for t in [i / 24 for i in range(115)]]
        spiral = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in turns)
        mx, my = (fx + bx) / 2, (fy + by) / 2
        return _label([
            _light(LIGHT),
            _shadow(214, 352, 150),
            *_shaded(body, paint, LIGHT),
            _line(" ".join(f"M{fx + k * nx:.1f},{fy + k * ny:.1f} L{bx + k * br / fr * nx:.1f},{by + k * br / fr * ny:.1f}" for k in range(-80, 100, 24)), 1.4, ' stroke-opacity=".25"'),
            _line(f"M{mx - 103 * nx:.1f},{my - 103 * ny:.1f} Q{mx + 40:.1f},{my - 20:.1f} {mx + 103 * nx:.1f},{my + 103 * ny:.1f}", 14, stroke=INK),
            _line(f"M{mx - 103 * nx:.1f},{my - 103 * ny:.1f} Q{mx + 40:.1f},{my - 20:.1f} {mx + 103 * nx:.1f},{my + 103 * ny:.1f}", 9, stroke=FABRIC_DARK),
            _ell(fx, fy, fr, fr, _tint(fill.base, 0.2)),
            _line(spiral, 2.4, "", edge),
            _ell(fx, fy, 10, 10, dark, 2),
            _highlight(f"M{fx - 96 * nx + 30:.1f},{fy - 96 * ny - 26:.1f} L{bx - 78 * nx:.1f},{by - 78 * ny:.1f}", 9, 0.45),
        ], label)
    # laid flat: the near edge wide at the foot, the far edge narrower, its end still curled
    top = "M30,328 L370,328 L312,82 L88,82 Z"
    rows = []
    for y in range(100, 326, 15):
        k = (328 - y) / 246 * 58
        rows.append(f"M{30 + k + 6:.1f},{y} L{370 - k - 6:.1f},{y}")
    return _label([
        _light(LIGHT),
        _shadow(200, 346, 176),
        _path("M30,328 L370,328 L370,342 L30,342 Z", edge, 2.4),
        *_shaded(top, paint, LIGHT),
        # the grip texture, in rows of fine dots
        _line(" ".join(rows), 2.2, ' stroke-dasharray="1.5 6" stroke-opacity=".3"', dark),
        _line("M200,90 L200,322 M120,205 L280,205", 1.6, ' stroke-opacity=".45"', _tint(fill.base, 0.6)),
        # the far end, still curled: a short roll across the mat
        *_shaded("M88,86 L88,54 Q88,38 104,38 L298,38 Q314,38 314,54 L314,86 Z", paint, LIGHT),
        _ell(306, 62, 12, 24, edge, 2.4),
        _line("M306,46 Q296,62 306,78 Q314,62 306,54", 1.6),
        _highlight("M100,96 L298,96", 6, 0.5),
        _highlight("M104,46 L290,46", 5, 0.45),
    ], label)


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
    """A resistance band: a ``loop``, a wide woven band standing as a ring, seen from above so the
    inside of its back and the ground within show; or a ``tube`` coiled, its two foam handles on
    their webbing laid in the middle of the coil."""
    dark = _shade(fill.base, 0.4)
    if form.lower() == "tube":
        loops = []
        for k, (r, dx, dy) in enumerate(((164, 0, 0), (152, 10, -6), (140, -8, 6), (128, 6, 8), (118, -4, -4))):
            d = _oval(200 + dx, 168 + dy, r, r * 0.82)
            loops += [_line(d, 30, "", INK), _line(d, 24, "", paint)]
            if k == 0:
                loops.append(f'<path d="{_oval(200, 168, 178, 147)}" fill="url(#{LIGHT})"/>')
        out = [_light(LIGHT), _shadow(200, 330, 176), *loops]
        for a in (-24, 24):
            out += _tilted([
                _path("M200,140 L200,190", "none", 7, "", FABRIC_DARK),
                _path("M184,190 L216,190 L210,206 L190,206 Z", FABRIC_DARK, 2.4),
                _path("M178,206 L222,206 L222,300 Q222,316 206,316 L194,316 Q178,316 178,300 Z", FABRIC_DARK, LW, ' class="handle"'),
                _line(" ".join(f"M182,{y} L218,{y}" for y in range(220, 312, 12)), 1.2, ' stroke-opacity=".35"', "#ffffff"),
                _highlight("M186,214 L186,306", 4, 0.35),
            ], a, 200, 180)
        out += [_highlight("M58,150 Q80,74 180,40", 7, 0.5)]
        return _label(out, label)
    # the ring: its outer rim (rx 168, ry 90), the opening (rx 154, ry 78), the band 96 deep; the
    # ground inside is where the opening and the back wall's foot, 96 lower, overlap
    cx, cy, h = 200, 120, 96
    gx = 154 * (1 - (h / 2 / 78) ** 2) ** 0.5
    ring = (
        f"M32,{cy} A168,90 0 0 1 368,{cy} L368,{cy + h} A168,90 0 0 1 32,{cy + h} Z "
        f"M{cx - gx:.1f},{cy + h / 2:g} A154,78 0 0 0 {cx + gx:.1f},{cy + h / 2:g} A154,78 0 0 0 {cx - gx:.1f},{cy + h / 2:g} Z"
    )
    # the opening's short ends are quadratics: `motifs.drawn_box` bounds a short arc far too wide
    qy = cy + h / 2 / (1 + gx / 154)
    back = f"M46,{cy} A154,78 0 0 1 354,{cy} Q354,{qy:.1f} {cx + gx:.1f},{cy + h / 2:g} A154,78 0 0 0 {cx - gx:.1f},{cy + h / 2:g} Q46,{qy:.1f} 46,{cy} Z"
    ribs = []
    for x in range(48, 360, 14):
        s = (1 - ((x - cx) / 168) ** 2) ** 0.5
        ribs.append(f"M{x},{cy + 90 * s + 6:.1f} L{x},{cy + h + 90 * s - 6:.1f}")
    return _label([
        _light(LIGHT),
        _shadow(200, 322, 176),
        *_shaded(ring, paint, LIGHT),
        _path(back, dark, 2.4),
        _line(f"M54,{cy - 6} A148,72 0 0 1 346,{cy - 6}", 6, ' stroke-dasharray="3 5" stroke-opacity=".35"', "#ffffff"),
        _line(" ".join(ribs), 1.2, ' stroke-opacity=".22"'),
        _line(f"M32,{cy + 20} A168,90 0 0 0 368,{cy + 20} M32,{cy + h - 16} A168,90 0 0 0 368,{cy + h - 16}", 2, ' stroke-opacity=".45"', dark),
        _highlight(f"M58,{cy + 30} L58,{cy + 100}", 10, 0.45),
    ], label)


def lantern(paint: str, fill: Fill, label: str | None, style: str = "led") -> list[str]:
    """A camping lantern on its base under a cap and a wire bail: an ``led`` frosted globe round a
    light column, or a ``collapsible`` one's pleated silicone diffuser, pulled up and lit."""
    dark = _shade(fill.base, 0.35)
    out = [
        _light(LIGHT),
        _shadow(200, 356, 150),
        _line("M136,80 Q200,2 264,80", 10, stroke=INK),
        _line("M136,80 Q200,2 264,80", 5, stroke=POLE),
    ]
    if style.lower() == "collapsible":
        left = " ".join(f"L{80 if i % 2 == 0 else 98},{112 + i * 178 / 6:.1f}" for i in range(7))
        right = " ".join(f"L{320 if i % 2 == 0 else 302},{290 - i * 178 / 6:.1f}" for i in range(7))
        out += [
            *_shaded(f"M80,112 {left} {right} Z", GLOW, LIGHT),
            _line(" ".join(f"M{80 if i % 2 == 0 else 98},{112 + i * 178 / 6:.1f} L{320 if i % 2 == 0 else 302},{112 + i * 178 / 6:.1f}" for i in range(1, 6)), 2, ' stroke-opacity=".45"', _shade(GLOW, 0.4)),
        ]
    else:
        out += [
            *_shaded("M80,112 L320,112 Q334,200 320,290 L80,290 Q66,200 80,112 Z", GLOW, LIGHT),
            _line("M124,116 Q114,200 124,286 M162,116 Q158,200 162,286 M238,116 Q242,200 238,286 M276,116 Q286,200 276,286", 1.6, ' stroke-opacity=".25"'),
            _rect(184, 124, 32, 154, "#ffffff", 10, LW_DETAIL),
        ]
    out += [
        *_shaded("M96,114 Q100,64 200,60 Q300,64 304,114 Z", paint, LIGHT),
        _rect(150, 52, 100, 14, dark, 6, 2.4),
        *_shaded("M78,290 L322,290 L314,348 Q312,356 302,356 L98,356 Q88,356 86,348 Z", paint, LIGHT),
        _line("M80,300 L320,300", 2.4, ' stroke-opacity=".4"', dark),
        _ell(200, 326, 16, 16, dark, 2.4),
        _highlight("M98,128 Q88,200 98,276", 9, 0.55),
        _highlight("M120,94 Q150,74 196,70", 5, 0.5),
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
    """A baseball: two curved seams, a ``leather`` cover's in red stitches, a ``synthetic``
    cover's molded and raised over a pebbled skin."""
    cx, cy, r = 200, 196, 150
    stitch = "#c8312e"
    seams = ((117, 73, 179, 196, 117, 319), (283, 73, 221, 196, 283, 319))
    out = [_light(LIGHT, 0.4), _shadow(200, 352, 132), *_shaded(_oval(cx, cy, r, r), paint, LIGHT)]
    for x0, y0, qx, qy, x1, y1 in seams:
        d = f"M{x0},{y0} Q{qx},{qy} {x1},{y1}"
        if cover.lower() == "synthetic":
            out += [_line(d, 9, ' stroke-opacity=".9"', _shade(fill.base, 0.25)), _line(d, 4, "", stitch)]
            continue
        out.append(_line(d, 2.4, ' stroke-opacity=".6"', _shade(fill.base, 0.3)))
        marks = []
        for i in range(1, 16):
            t = i / 16
            px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * qx + t * t * x1
            py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * qy + t * t * y1
            tx, ty = 2 * (1 - t) * (qx - x0) + 2 * t * (x1 - qx), 2 * (1 - t) * (qy - y0) + 2 * t * (y1 - qy)
            n = (tx * tx + ty * ty) ** 0.5
            ux, uy = tx / n, ty / n
            marks.append(f"M{px - 9 * uy - 4 * ux:.1f},{py + 9 * ux - 4 * uy:.1f} L{px:.1f},{py:.1f} L{px + 9 * uy - 4 * ux:.1f},{py - 9 * ux - 4 * uy:.1f}")
        out.append(_line(" ".join(marks), 3, "", stitch))
    if cover.lower() == "synthetic":
        out.append(_line(" ".join(f"M{x},{y} l.1,0" for x in range(96, 310, 22) for y in range(96, 300, 22) if (x - cx) ** 2 + (y - cy) ** 2 < 128 ** 2), 3.4, ' stroke-opacity=".18"'))
    out.append(_highlight("M96,170 Q108,110 166,82", 10, 0.55))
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
    """A swim cap, a dome over a rolled rim: ``silicone`` glossy with soft wrinkles at the rim,
    ``lycra`` matte with its stitched panel seams."""
    dark = _shade(fill.base, 0.35)
    out = [
        _light(LIGHT),
        _shadow(200, 352, 166),
        *_shaded("M40,300 Q200,338 360,300 L362,318 Q200,358 38,318 Z", dark, LIGHT),
        *_shaded("M40,300 Q34,50 200,44 Q366,50 360,300 Q200,338 40,300 Z", paint, LIGHT),
        _line("M40,300 Q200,338 360,300", 2.4, ' stroke-opacity=".5"', dark),
    ]
    if material.lower() == "lycra":
        out += [
            _line("M200,46 L200,326 M136,58 Q92,180 118,318 M264,58 Q308,180 282,318", 2.4, ' stroke-opacity=".7"', dark),
            _line("M206,52 L206,324 M142,62 Q100,180 125,318 M258,62 Q300,180 275,318", 1.4, ' stroke-dasharray="4 4" stroke-opacity=".6"', _tint(fill.base, 0.5)),
            _highlight("M74,230 Q70,120 150,72", 16, 0.18),
        ]
    else:
        out += [
            _line("M90,298 Q104,286 118,300 M168,306 Q182,294 196,308 M250,304 Q264,292 278,306", 2, ' stroke-opacity=".45"', dark),
            _highlight("M78,224 Q74,120 160,74", 12, 0.6),
            _highlight("M300,120 Q316,150 320,190", 6, 0.35),
        ]
    return _label(out, label)


def kickboard(paint: str, fill: Fill, label: str | None, grips: str = "none") -> list[str]:
    """A foam kickboard: a rounded nose, its thickness showing along one side, two contrasting
    stripes at the tail; ``cutouts`` adds a hand slot each side of the nose."""
    out = [
        _light(LIGHT),
        _shadow(206, 360, 160),
        _path(_board(12, -6), _shade(fill.base, 0.35)),
        *_shaded(_board(), paint, LIGHT),
        _path("M60,272 Q200,246 340,272 L340,294 Q200,268 60,294 Z", _tint(fill.base, 0.6), LW_DETAIL),
        _path("M60,306 Q200,280 340,306 L340,316 Q200,290 60,316 Z", _tint(fill.base, 0.6), LW_DETAIL),
        _highlight("M82,130 L82,330", 10, 0.45),
        _highlight("M120,52 Q148,46 200,46", 6, 0.5),
    ]
    if grips.lower() == "cutouts":
        # a slot each side of the nose, cut through: its far wall shows in shade
        for cx in (112, 288):
            out += [
                _ell(cx, 118, 17, 44, PAPER2, 2.4, ' class="hand-hole"'),
                _path(f"M{cx - 15},{108} Q{cx - 14},{78} {cx},{76} Q{cx + 14},{78} {cx + 15},{108} Q{cx},{92} {cx - 15},{108} Z", _shade(fill.base, 0.4), 0),
            ]
    return _label(out, label)


def swim_armbands(paint: str, fill: Fill, label: str | None, chambers: str = "two") -> list[str]:
    """A pair of inflatable armbands from the front, the arm hole showing the inner wall, each
    split by welded seams into ``two`` or ``three`` chambers, one valve to a chamber."""
    rx, ry, hx, hy = 92, 140, 30, 58
    cuts = 1 if chambers.lower() == "two" else 2
    out = [_light(LIGHT), _shadow(200, 350, 176)]
    for cx in (272, 128):  # the back one first
        cy = 204
        out += [*_shaded(_oval(cx, cy, rx, ry), paint, LIGHT), _ell(cx, cy, hx, hy, _shade(fill.base, 0.45))]
        seams = []
        for k in range(1, cuts + 1):
            y = cy - ry + 2 * ry * k / (cuts + 1)
            w = rx * (1 - ((y - cy) / ry) ** 2) ** 0.5
            h = hx * max(0.0, 1 - ((y - cy) / hy) ** 2) ** 0.5
            seams.append(f"M{cx - w:.1f},{y:.1f} L{cx - h:.1f},{y:.1f} M{cx + h:.1f},{y:.1f} L{cx + w:.1f},{y:.1f}")
            out.append(_ell(cx + 52, y - 2 * ry / (cuts + 1) / 2, 8, 8, _tint(fill.base, 0.5), 2))
        out += [_path(seam, "none", 4, ' class="chamber-seam" stroke-opacity=".7"', _shade(fill.base, 0.5)) for seam in seams]
        out.append(_ell(cx + 52, cy + ry - 2 * ry / (cuts + 1) / 2, 8, 8, _tint(fill.base, 0.5), 2))
        out.append(_highlight(f"M{cx - 70},{cy - 30} Q{cx - 64},{cy - 104} {cx - 22},{cy - 126}", 9, 0.5))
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
    """A tennis racket across the diagonal, head up: its frame, an open throat and a wrapped grip;
    the string bed is ``open`` (fewer, wider-spaced strings) or ``dense``."""
    mains, crosses = (11, 11) if strings.lower() == "dense" else (8, 8)
    dark = _shade(fill.base, 0.35)
    cx, cy, rx, ry, ix, iy = 200, 132, 122, 136, 106, 120
    bed = []
    for k in range(mains):
        f = (k + 0.5) / mains * 2 - 1
        h = iy * (1 - f * f) ** 0.5
        bed.append(_line(f"M{cx + ix * f:.1f},{cy - h:.1f} L{cx + ix * f:.1f},{cy + h:.1f}", 1.6, ' class="string" stroke-opacity=".75"'))
    for k in range(crosses):
        f = (k + 0.5) / crosses * 2 - 1
        w = ix * (1 - f * f) ** 0.5
        bed.append(_line(f"M{cx - w:.1f},{cy + iy * f:.1f} L{cx + w:.1f},{cy + iy * f:.1f}", 1.6, ' class="string" stroke-opacity=".75"'))
    racket = [
        *_shaded("M122,232 Q146,284 178,312 L222,312 Q254,284 278,232 L250,248 Q232,282 212,296 L188,296 Q168,282 150,248 Z", paint, LIGHT),
        *_shaded(_oval(cx, cy, rx, ry), paint, LIGHT),
        _path(_oval(cx, cy, ix, iy), "#eef1ec", 2.4),
        *bed,
        _path("M178,308 L222,308 L224,394 Q224,406 212,406 L188,406 Q176,406 176,394 Z", dark),
        _line(" ".join(f"M177,{y} L223,{y - 10}" for y in range(320, 398, 12)), 1.6, ' stroke-opacity=".5"'),
        _rect(173, 392, 54, 16, _shade(fill.base, 0.55), 5),
        _highlight(f"M{cx - 114},{cy + 10} Q{cx - 112},{cy - 108} {cx - 24},{cy - 125}", 6, 0.55),
    ]
    return _label([_light(LIGHT), _shadow(200, 352, 156), *_tilted(racket, 45, 200, 200)], label)


def badminton_set(paint: str, fill: Fill, label: str | None, players: str = "2") -> list[str]:
    """A badminton set: two or four rackets fanned out over a shuttlecock."""
    angles = (-34, -11, 11, 34) if players == "4" else (-20, 20)
    out = []
    for a in angles:
        out += _tilted([_ell(200, 130, 40, 54, paint), _ell(200, 130, 28, 40, PAPER2, 2), _line("M200,90 L200,170 M172,130 L228,130", 1.2, ' stroke-opacity=".5"'), _line("M200,184 L200,300", 6), _rect(192, 296, 16, 40, _shade(fill.base, 0.35), 5)], a, 200, 336)
    out += [_path("M176,356 L224,356 L212,334 L188,334 Z", PAPER2, 2), _ell(200, 366, 14, 8, INK, 2)]
    return _label(out, label)


def picnic_blanket(paint: str, fill: Fill, label: str | None, backing: str = "plain") -> list[str]:
    """A picnic blanket as it is sold: folded into a block of rounded layers, checked, two straps
    round it and a carry handle on top; a ``waterproof`` one's glossy backing shows under each
    layer."""
    dark = _shade(fill.base, 0.3)
    under = "#8fb4c4" if backing.lower() == "waterproof" else _shade(fill.base, 0.15)
    check = _shade(fill.base, 0.6)
    out = [
        _light(LIGHT),
        _shadow(200, 352, 176),
        *_shaded("M40,104 L330,104 L366,68 L76,68 Z", _tint(fill.base, 0.12), LIGHT),
        *_shaded("M330,104 L366,68 L366,312 L330,348 Z", dark, LIGHT),
    ]
    # the folded layers seen at the front and at the side, each with its underside
    for i in range(5):
        y = 104 + i * 48.8
        out += [
            _path(f"M330,{y + 41:.1f} L366,{y + 5:.1f} L366,{y + 12:.1f} L330,{y + 48:.1f} Z", under, LW_DETAIL),
            *_shaded(f"M40,{y:.1f} L330,{y:.1f} Q342,{y + 24:.1f} 330,{y + 48:.1f} L40,{y + 48:.1f} Q28,{y + 24:.1f} 40,{y:.1f} Z", paint, LIGHT),
            _path(f"M40,{y + 41:.1f} L330,{y + 41:.1f} Q336,{y + 45:.1f} 330,{y + 48:.1f} L40,{y + 48:.1f} Q34,{y + 45:.1f} 40,{y + 41:.1f} Z", under, LW_DETAIL),
        ]
        if fill.pattern == "solid":
            out.append(_line(" ".join(f"M{x},{y + 2:.1f} L{x},{y + 40:.1f}" for x in range(70, 330, 52)), 18, ' stroke-opacity=".22"', check))
            out.append(_line(f"M44,{y + 20:.1f} L326,{y + 20:.1f}", 14, ' stroke-opacity=".18"', check))
    if fill.pattern == "solid":
        out.append(_line(" ".join(f"M{x},102 L{x + 34},70" for x in range(70, 330, 52)), 14, ' stroke-opacity=".18"', check))
    for x in (108, 262):
        out += [
            _path(f"M{x},104 L{x + 26},104 L{x + 26},348 L{x},348 Z", FABRIC_DARK, 2.4),
            _path(f"M{x},104 L{x + 26},104 L{x + 62},68 L{x + 36},68 Z", FABRIC_DARK, 2.4),
            _rect(x - 4, 196, 34, 26, POLE, 4, 2.4),
        ]
    out += [
        _line("M150,84 Q150,18 216,18 Q282,18 282,84", 16, stroke=INK),
        _line("M150,84 Q150,18 216,18 Q282,18 282,84", 11, stroke=FABRIC_DARK),
        _highlight("M54,116 L54,136 M54,166 L54,186 M54,214 L54,234 M54,264 L54,284", 8, 0.45),
        _highlight("M90,78 L300,78", 5, 0.45),
    ]
    if backing.lower() == "waterproof":
        out.append(_highlight("M150,350 L300,350", 3, 0.6))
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
