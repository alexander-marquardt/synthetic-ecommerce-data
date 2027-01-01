"""Camping and fitness shapes for the retail drawing kit (gen#265).

The swim cap, kickboard, swim armbands and picnic blanket are drawn in :mod:`kit_swim_picnic`.

Each type of :mod:`sports_rows` has its own flat drawing in the kit's house style: outlines in
the kit's ink, the record's fill (color and pattern) on the product's main surface.

The sleeping bag, badminton set, yoga block, foam roller, batting helmet, football, tent, bike
helmet, baseball glove and swimming goggles are drawn textured (gen#1202, slice 6), in
:mod:`kit_sports_lit`: lit from the upper left, with a highlight and a ground shadow. Eight fill
half of the product area; a badminton set for two and the goggles hold a named floor
(docs/retail-prototype/helmets-camp-fill-1202.md).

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
football        a ball, classic or modern panels            panels
tennis_racket   a lit racket on the diagonal, open or       strings
                dense strings
badminton_set   two or four rackets over a shuttlecock      players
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
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _ellipse_d, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports_lit import (
    BUMP_COLUMNS as BUMP_COLUMNS,
)
from synthetic_ecommerce_data.domains.retail.kit_sports_lit import (
    BUMP_ROWS as BUMP_ROWS,
)
from synthetic_ecommerce_data.domains.retail.kit_sports_lit import (
    FABRIC_DARK,
    LIGHT,
    PAPER2,
    POLE,
    _label,
    _luminance,
    _rect,
    badminton_set,
    baseball_glove,
    batting_helmet,
    bike_helmet,
    foam_roller,
    football,
    sleeping_bag,
    swim_goggles,
    tent,
    yoga_block,
)
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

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



def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path's ``d``, so it takes the light (``_shaded``)."""
    return f"M{cx - rx:.1f},{cy:.1f} A{rx:g},{ry:g} 0 1 0 {cx + rx:.1f},{cy:.1f} A{rx:g},{ry:g} 0 1 0 {cx - rx:.1f},{cy:.1f} Z"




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


# --------------------------------------------------------------------------
# Second increment (gen#368): blocks, straps, bands, lanterns, roll mats, pumps, baseball,
# swimming, team and racket sports.
# --------------------------------------------------------------------------

GLOW = "#fff2b8"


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
    "swim_goggles": swim_goggles, "football": football, "tennis_racket": tennis_racket,
    "badminton_set": badminton_set,
    "bicycle": bicycle, "bike_helmet": bike_helmet, "kayak": kayak, "kick_scooter": kick_scooter,
    "skateboard": skateboard,
}  # fmt: skip
register(SHAPES)
