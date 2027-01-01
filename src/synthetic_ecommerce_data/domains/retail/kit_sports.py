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
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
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


def _hex_head(cx: float, cy: float, r: float, paint: str) -> str:
    pts = [(cx - r, cy - r * 0.5), (cx, cy - r), (cx + r, cy - r * 0.5), (cx + r, cy + r * 0.5), (cx, cy + r), (cx - r, cy + r * 0.5)]
    return _path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", paint)


def dumbbell(paint: str, fill: Fill, label: str | None, style: str = "hex") -> list[str]:
    """A dumbbell: a steel bar between two heads, ``hex`` (six-sided) or ``round`` (neoprene)."""
    bar = [_line("M120,200 L280,200", 16, stroke=INK), _line("M120,200 L280,200", 10, stroke=POLE)]
    if style.lower() == "round":
        heads = [_ell(100, 200, 52, 64, paint), _ell(300, 200, 52, 64, paint), _highlight("M70,166 Q80,148 104,142", 4, 0.5), _highlight("M270,166 Q280,148 304,142", 4, 0.5)]
    else:
        heads = [_hex_head(100, 200, 64, paint), _hex_head(300, 200, 64, paint), _highlight("M64,176 L90,150", 4, 0.5), _highlight("M264,176 L290,150", 4, 0.5)]
    return _label([*bar, *heads], label)


def kettlebell(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A kettlebell: a round cast body under a flat-topped handle."""
    out = [
        _path("M142,150 Q142,100 200,100 Q258,100 258,150 L258,176 L240,176 L240,150 Q240,120 200,120 Q160,120 160,150 L160,176 L142,176 Z", _shade(fill.base, 0.35)),
        _path("M200,164 Q300,164 300,246 Q300,330 200,330 Q100,330 100,246 Q100,164 200,164 Z", paint),
        _ell(200, 322, 44, 8, _shade(fill.base, 0.3), 2),
        _highlight("M126,228 Q130,196 160,184", 5, 0.5),
    ]
    return _label(out, label)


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
    """A camping roll mat: ``rolled`` up with two straps, or ``folded`` into a concertina stack."""
    dark = _shade(fill.base, 0.3)
    if form.lower() == "folded":
        out = []
        for i in range(5):
            y = 300 - i * 46
            out.append(_path(f"M70,{y} L330,{y} L330,{y - 36} L70,{y - 36} Z", paint if i % 2 == 0 else dark, 2.4))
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
        return _label([
            _rect(100, 184, 210, 34, paint, 10),
            _rect(300, 180, 40, 42, dark, 8),
            _rect(60, 160, 26, 82, POLE, 7),
            _line("M86,201 L100,201", 10),
            _line("M340,200 Q386,250 340,300", 7, stroke=INK),
            _highlight("M116,194 L290,194", 4, 0.5),
        ], label)
    return _label([
        _rect(100, 318, 200, 24, POLE, 7),
        _rect(184, 140, 32, 180, paint, 8),
        _rect(140, 112, 120, 22, dark, 8),
        _line("M200,134 L200,150", 8),
        _ell(262, 250, 26, 26, PAPER2),
        _line("M262,250 L274,232", 3),
        _line("M216,300 Q300,330 330,300", 6, stroke=INK),
        _highlight("M192,160 L192,300", 4, 0.5),
    ], label)


def _tilted(parts: list[str], angle: float, cx: float = 200, cy: float = 200) -> list[str]:
    return [f'<g transform="rotate({angle:g} {cx:g} {cy:g})">', *parts, "</g>"]


def baseball_bat(paint: str, fill: Fill, label: str | None, material: str = "wood") -> list[str]:
    """A baseball bat on the slant: ``wood`` shows grain, ``alloy`` a grip tape and a flared end."""
    dark = _shade(fill.base, 0.35)
    barrel = "M168,192 Q250,182 304,174 Q344,174 344,200 Q344,226 304,226 Q250,218 168,208 Z"
    parts = [_ell(54, 200, 10, 16, dark, 2.4), _path("M62,192 L170,192 L170,208 L62,208 Z", paint), _path(barrel, paint)]
    if material.lower() == "alloy":
        parts += [_path("M64,193 L130,193 L130,207 L64,207 Z", dark, 2), _line("M310,176 L310,224", 3, ' stroke-opacity=".6"')]
    else:
        parts += [_line("M180,200 L330,200 M72,200 L170,200", 1.6, ' stroke-opacity=".35"'), _highlight("M190,190 L320,186", 4, 0.45)]
    return _label([*_tilted(parts, -32)], label)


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


def _wheel(cx: float, cy: float, r: float, tire: float) -> list[str]:
    return [
        _ell(cx, cy, r, r, "none", tire, ' class="tire"'),
        _line(f"M{cx - r + 6:g},{cy:g} L{cx + r - 6:g},{cy:g} M{cx:g},{cy - r + 6:g} L{cx:g},{cy + r - 6:g}", 1.2, ' stroke-opacity=".35"'),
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
        "kids": (54, 6, 82, 318, 292, 210, 208),
        "electric": (62, 5, 90, 310, 274, 168, 164),
    }.get(kind, (64, 4, 92, 308, 275, 168, 168))
    cy = by
    bx, sx, hx = 198, 168, 262
    out = [_stabilizer(rx, cy, r, tire, dark)] if kind == "kids" else []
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
        _path(f"M{sx - 28},{sy - 24} Q{sx - 6},{sy - 36} {sx + 20},{sy - 26} L{sx + 18},{sy - 18} L{sx - 28},{sy - 17} Z", INK),
        _line(f"M{bx - 16},{by + 8} L{bx + 16},{by - 8}", 5),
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
    """A kayak from the side: a ``sit_on_top`` hull with a seat (and a footwell) for each of its
    ``seats``, or an ``inflatable`` one drawn in tubes with a valve and a seat for each."""
    count = 2 if str(seats) == "2" else 1
    dark = _shade(fill.base, 0.35)
    seat_x = (200,) if count == 1 else (150, 250)
    if style.lower() == "inflatable":
        out = [
            _path("M22,236 Q40,200 120,200 L280,200 Q360,200 378,236 Q360,290 280,292 L120,292 Q40,290 22,236 Z", paint),
            _path("M60,226 Q72,212 120,212 L280,212 Q328,212 340,226 Q330,262 280,262 L120,262 Q70,262 60,226 Z", _tint(fill.base, 0.5), 2.4),
            _line("M100,204 L100,290 M160,200 L160,292 M240,200 L240,292 M300,204 L300,290", 2, ' stroke-opacity=".5"'),
            _ell(352, 224, 7, 7, POLE, 2.4),
        ]
    else:
        out = [
            _path("M16,232 Q70,196 130,206 L270,206 Q330,196 384,232 Q330,284 200,286 Q70,284 16,232 Z", paint),
            _line("M52,238 Q200,254 348,238", 2.4, ' stroke-opacity=".5"'),
            _line("M130,206 Q200,196 270,206", 2.4),
        ]
        for x in seat_x:
            out.append(_ell(x, 232, 36, 12, dark, 2.4))
    for x in seat_x:
        out.append(_path(f"M{x - 24},{200} Q{x - 24},{176} {x - 8},{172} L{x + 6},{172} Q{x + 18},{176} {x + 18},{200} Z", dark, 2.4))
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
    out = [*_wheel(rx, cy, r, 6 if kind != "commuter" else 9), *_wheel(fx, cy, r, 6 if kind != "commuter" else 9)]
    out += [
        _rect(rx + 6, 286, fx - rx - 12, 18, paint, 8),
        _line(f"M{fx - 4},{cy} L{fx + 8},58", 8, stroke=fill.base),
        _line(f"M{fx - 28},58 L{fx + 40},58", 7),
        _ell(fx - 28, 58, 8, 8, dark, 2.4),
        _ell(fx + 40, 58, 8, 8, dark, 2.4),
    ]
    if kind == "folding":
        out += [_rect(fx - 6, 168, 22, 16, POLE, 4, 2.4), _path(f"M{rx - 20},{cy - 32} Q{rx},{cy - 52} {rx + 22},{cy - 32} Z", dark, 2.4)]
    elif kind == "stunt":
        out += [_line(f"M{fx - 4},120 L{fx + 4},120", 12, stroke=POLE), _line(f"M{fx - 44},58 L{fx + 52},58", 7)]
    else:
        out += [_line(f"M{fx + 8},58 L{fx + 24},40", 6), _path(f"M{rx - 34},{cy - 46} Q{rx},{cy - 70} {rx + 34},{cy - 46} Z", dark, 2.4)]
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
        out += [_rect(tx - 20, 270, 40, 10, POLE, 3, 2.4), _ell(tx, cy + 14, r, r, "none", 4), _ell(tx, cy + 14, 4, 4, INK)]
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
