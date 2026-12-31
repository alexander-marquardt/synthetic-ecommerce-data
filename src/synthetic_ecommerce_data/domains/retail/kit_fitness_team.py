"""Fitness, team-sport and racket-sport shapes for the retail drawing kit (gen#959, slice 2).

Each product is drawn as what it is, so a weight plate never reads as a ball and a pickleball
paddle never as a table tennis bat. Each is drawn textured (gen#1202): one light from the upper
left (``LIGHT``) over its main surfaces, a highlight, and a shadow on the ground, and it fills half
of the product area (``tests/test_fitness_fill_1202.py``), except the forms that test names with
their own floor: a folding bike, a bench, a stick and a paddle are too open, too low or too thin.
The record's fill (color and pattern) paints the main surface: a bike's frame, a plate's face, a
bench's pad, a ball's cover, a guard's shell, a stick's shaft, a paddle's face and a bat's rubber.

=================  =========================================  ===================================
shape              draws                                      params
=================  =========================================  ===================================
exercise_bike      a bike from the side on two floor feet,    bike_style (upright, recumbent,
                   its flywheel shrouded                      folding)
weight_plate       a plate face on, its edge showing, its     material (cast iron, rubber
                   rim, grip holes or steel hub               coated, urethane)
weight_bench       a bench from the side, its pad's top       bench_type (flat, adjustable,
                   showing, on its uprights and floor bar     decline)
basketball         a ball with its eight channels and its     cover (rubber, composite,
                   pebble                                     full-grain leather)
volleyball         a ball of three curved panel bands         play (indoor, beach)
shin_guard         the pair, from the front                   guard_type (slip-in, ankle, sleeve)
hockey_stick       a stick on the diagonal with its blade     hockey_type (ice, street)
pickleball_paddle  a paddle on the diagonal, edge guard and   face (graphite, fiberglass, carbon
                   wrapped grip                               fiber, wood)
table_tennis_bat   a round bat on the diagonal, its flared    blade (wood, carbon)
                   handle
=================  =========================================  ===================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a bench's ``bench_type`` or a ball's ``cover`` draws what it states (gen#512). A
drawing never prints a weight or a size: a style's SKUs share one image per colorway. Every param
is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _ellipse_d, _rr, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _tilted
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The gradient the textured drawings are lit by (gen#1202).
LIGHT = "fitness-light"
#: The dark rubber of a grip, a pad's cushion and a bike's floor bar.
GRIP = "#33363c"
#: The steel of a plate's hub and a bench's frame.
STEEL = "#b8bec6"
#: The plain wood of a bat's handle and a paddle's or a stick's grain.
WOOD = "#d9b27c"


def _bar(x1: float, y1: float, x2: float, y2: float, w: float) -> str:
    """A straight tube ``w`` wide from (x1, y1) to (x2, y2), as a filled path, so a frame paints
    its area (a stroke alone paints none, gen#1129)."""
    n = math.hypot(x2 - x1, y2 - y1) or 1.0
    ox, oy = -(y2 - y1) / n * w / 2, (x2 - x1) / n * w / 2
    return f"M{x1 + ox:.1f},{y1 + oy:.1f} L{x2 + ox:.1f},{y2 + oy:.1f} L{x2 - ox:.1f},{y2 - oy:.1f} L{x1 - ox:.1f},{y1 - oy:.1f} Z"


def _lit(d: str, paint: str) -> list[str]:
    """``d`` in ``paint`` under the drawing's light."""
    return _shaded(d, paint, LIGHT)


def exercise_bike(paint: str, fill: Fill, label: str | None, bike_style: str = "upright") -> list[str]:
    """A bike from the side on its two floor feet: an ``upright`` bike with its flywheel under a
    round shroud and a high saddle, a ``recumbent`` one with a low bucket seat and a backrest
    ahead of the shroud, or a ``folding`` one on an X frame round its flywheel."""
    kind = bike_style.lower()
    dark = _shade(fill.base, 0.35)
    out = [_light(LIGHT), _shadow(200, 352, 172), *_lit(_rr(36, 322, 132, 24, 11), GRIP), *_lit(_rr(232, 322, 136, 24, 11), GRIP)]
    if kind == "recumbent":
        out += [
            *_lit("M48,330 L356,330 L352,286 Q330,228 270,226 L150,240 Q84,246 58,288 Z", paint),
            *_lit(_disk(284, 262, 70), dark),
            _ell(284, 262, 44, 44, "none", LW_DETAIL), _ell(284, 262, 14, 14, STEEL, 2),
            *_lit(_bar(320, 236, 304, 76, 28), paint),
            *_lit(_rr(268, 34, 96, 48, 10), GRIP), _path(_rr(280, 44, 72, 28, 5), "#8fc7bd", 2),
            *_lit(_bar(300, 96, 352, 120, 14), GRIP),
            *_lit(_rr(66, 196, 156, 46, 18), GRIP),
            *_lit("M40,214 Q28,128 54,58 Q72,38 96,50 Q116,120 112,212 Z", GRIP),
            _line("M60,80 Q50,140 58,200 M84,66 Q92,140 90,206", LW_DETAIL, ' stroke-opacity=".4"', "#ffffff"),
            *_lit(_bar(84, 250, 178, 250, 16), STEEL),
            _ell(338, 194, 16, 16, STEEL, 2), _path(_bar(338, 194, 356, 166, 10), GRIP, 2),
            _highlight("M68,302 Q84,272 130,268", 5, 0.4),
        ]
    elif kind == "folding":
        out += [
            *_lit(_bar(92, 326, 290, 70, 48), paint),
            *_lit(_bar(308, 326, 132, 118, 48), paint),
            *_lit(_disk(204, 226, 84), dark),
            _ell(204, 226, 54, 54, "none", LW_DETAIL), _ell(204, 226, 14, 14, STEEL, 2),
            *_lit("M70,104 Q130,82 196,98 Q204,124 170,130 L104,130 Q66,126 70,104 Z", GRIP),
            *_lit("M66,112 Q52,60 70,36 Q86,28 98,38 Q104,74 100,112 Z", GRIP),
            *_lit(_bar(282, 72, 350, 52, 16), GRIP),
            *_lit(_rr(304, 76, 58, 38, 8), GRIP), _path(_rr(312, 82, 42, 22, 4), "#8fc7bd", 2),
            _ell(204, 290, 14, 14, STEEL, 2), _path(_bar(204, 290, 236, 312, 10), GRIP, 2),
            _highlight("M136,208 Q146,172 186,158", 5, 0.4),
        ]
    else:
        out += [
            *_lit("M86,330 L150,330 Q176,300 214,294 L268,300 L268,214 L196,206 L176,124 L128,124 Z", paint),
            *_lit(_disk(268, 222, 102), paint),
            _path(_disk(268, 222, 64), dark, 2), _ell(268, 222, 20, 20, STEEL, 2),
            _line(" ".join(f"M{268 + 80 * math.cos(a / 10):.1f},{222 + 80 * math.sin(a / 10):.1f} L{268 + 94 * math.cos(a / 10):.1f},{222 + 94 * math.sin(a / 10):.1f}" for a in range(0, 63, 5)), LW_DETAIL, ' stroke-opacity=".5"', dark),
            *_lit(_bar(152, 126, 142, 82, 20), STEEL),
            *_lit("M78,76 Q140,52 204,68 Q210,92 178,98 L116,98 Q78,94 78,76 Z", GRIP),
            *_lit(_bar(298, 132, 322, 66, 30), paint),
            *_lit(_bar(296, 82, 366, 102, 16), GRIP),
            *_lit(_rr(282, 30, 84, 48, 9), GRIP), _path(_rr(294, 40, 60, 28, 5), "#8fc7bd", 2),
            _ell(196, 272, 18, 18, STEEL, 2), _path(_bar(196, 272, 172, 316, 11), GRIP, 2),
            _path(_rr(150, 310, 44, 12, 4), GRIP, 2),
            _highlight("M100,316 L150,140", 5, 0.4),
        ]
    return _label(out, label)


def weight_plate(paint: str, fill: Fill, label: str | None, material: str = "cast iron") -> list[str]:
    """A plate face on, its edge showing to the right: a ``cast iron`` plate shows its raised rim
    over a sand-cast face, a ``rubber coated`` one three grip holes in a matte face, and a
    ``urethane`` one a glossy face round a wide steel hub insert."""
    kind = material.lower()
    dark = _shade(fill.base, 0.35)
    cx, cy, r = 192, 190, 156
    out = [_light(LIGHT), _shadow(200, 352, 150), _path(_disk(cx + 16, cy, r), dark), *_lit(_disk(cx, cy, r), paint)]
    if kind == "rubber coated":
        out += [_line(" ".join(f"M{cx + rr * math.cos(a / 7):.1f},{cy + rr * math.sin(a / 7):.1f} l.1,0" for rr in range(70, 150, 14) for a in range(0, 44, 2)), 2.6, ' stroke-opacity=".25"', dark)]
        for k in range(3):
            a = math.radians(-90 + 120 * k)
            hx, hy = cx + 100 * math.cos(a), cy + 100 * math.sin(a)
            out.append(_path(_ellipse_d(hx, hy, 30, 20) if k == 0 else _disk(hx, hy, 24), "#ffffff", 2.4))
            out[-1] = out[-1].replace("<path ", '<path class="grip-hole" ', 1)
        out.append(_ell(cx, cy, 52, 52, _tint(fill.base, 0.2), LW_DETAIL))
    elif kind == "urethane":
        out += [_ell(cx, cy, 136, 136, "none", LW_DETAIL), *_lit(_disk(cx, cy, 60), STEEL), _ell(cx, cy, 44, 44, "none", LW_DETAIL),
                _highlight(f"M{cx - 120},{cy - 50} Q{cx - 90},{cy - 120} {cx - 30},{cy - 140}", 12, 0.55)]
    else:
        out += [_path(_disk(cx, cy, 140), "none", 4), _ell(cx, cy, 128, 128, "none", LW_DETAIL),
                _line(" ".join(f"M{cx + rr * math.cos(a / 5 + rr):.1f},{cy + rr * math.sin(a / 5 + rr):.1f} l.1,0" for rr in range(64, 126, 12) for a in range(0, 32, 2)), 2, ' stroke-opacity=".3"', "#ffffff"),
                _path(_disk(cx, cy, 58), dark, 2.4)]
    out += [_ell(cx, cy, 26, 26, "#e9ecef", 2.4), _highlight(f"M{cx - 130},{cy - 40} Q{cx - 100},{cy - 120} {cx - 20},{cy - 146}", 7, 0.5)]
    return _label(out, label)


def weight_bench(paint: str, fill: Fill, label: str | None, bench_type: str = "flat") -> list[str]:
    """A bench from the side, its pad's top just showing: a ``flat`` pad on two uprights, an
    ``adjustable`` one whose back pad rises on a ladder, or a ``decline`` one that slopes down
    from its leg rollers."""
    kind = bench_type.lower()
    top = _tint(fill.base, 0.25)
    out = [_light(LIGHT), _shadow(200, 352, 172), *_lit(_rr(36, 320, 328, 22, 10), STEEL),
           _path(_rr(30, 318, 30, 26, 8), GRIP, 2), _path(_rr(340, 318, 30, 26, 8), GRIP, 2)]
    if kind == "adjustable":
        out += [
            *_lit(_bar(318, 324, 306, 236, 28), STEEL),
            *_lit(_bar(84, 324, 150, 240, 28), STEEL),
            *_lit(_bar(120, 300, 250, 210, 18), STEEL),
            _line(" ".join(f"M{140 + 22 * i},{286 - 15 * i} l10,8" for i in range(5)), 4, "", INK),
            *_lit(_rr(196, 206, 170, 44, 16), paint),
            *_lit(_rr(204, 186, 154, 24, 10), top),
            *_lit("M38,80 L84,40 L232,196 L188,236 Z", paint),
            *_lit("M84,40 L232,196 L242,186 L94,30 Z", top),
            _highlight("M86,58 L165,142", 6, 0.45),
        ]
    elif kind == "decline":
        out += [
            *_lit(_bar(72, 324, 100, 262, 28), STEEL),
            *_lit(_bar(300, 324, 300, 120, 30), STEEL),
            *_lit("M36,246 L48,226 L316,140 L328,164 L60,262 Z", paint),
            *_lit("M48,226 L60,212 L314,126 L316,140 Z", top),
            *_lit(_disk(330, 92, 30), GRIP), *_lit(_disk(330, 200, 30), GRIP),
            _path(_bar(300, 92, 360, 92, 8), STEEL, 2), _path(_bar(300, 200, 360, 200, 8), STEEL, 2),
            _highlight("M68,229 L203,186", 6, 0.45),
        ]
    else:
        out += [
            *_lit(_bar(96, 324, 112, 230, 30), STEEL),
            *_lit(_bar(304, 324, 288, 230, 30), STEEL),
            *_lit(_rr(66, 224, 268, 22, 8), STEEL),
            *_lit(_rr(36, 150, 328, 76, 24), paint),
            *_lit(_rr(48, 118, 304, 40, 16), top),
            _line("M54,192 L346,192", 2, ' stroke-dasharray="6 5" stroke-opacity=".5"', "#ffffff"),
            _highlight("M60,130 L200,130", 6, 0.45),
        ]
    return _label(out, label)


def basketball(paint: str, fill: Fill, label: str | None, cover: str = "rubber") -> list[str]:
    """A lit ball with its eight channels: a ``rubber`` ball has deep wide channels and a coarse
    pebble, a ``composite`` one medium channels and a fine pebble, and a ``full-grain leather``
    one thin channels and a soft sheen."""
    kind = cover.lower()
    cx, cy, r = 200, 190, 158
    width, step, dot = {"rubber": (8.0, 16, 3.2), "composite": (5.0, 11, 2.0)}.get(kind, (3.0, 0, 0))
    out = [_light(LIGHT, 0.4, 0.38), _shadow(200, 354, 130), *_lit(_disk(cx, cy, r), paint)]
    if step:
        pts = [(x, y) for x in range(cx - r + 10, cx + r, step) for y in range(cy - r + 10, cy + r, step) if (x - cx) ** 2 + (y - cy) ** 2 < (r - 10) ** 2]
        out.append(_line(" ".join(f"M{x},{y} l.1,0" for x, y in pts), dot, ' stroke-opacity=".35" class="pebble"', _shade(fill.base, 0.35)))
    for d in (f"M{cx - r},{cy} Q{cx},{cy + 16} {cx + r},{cy}", f"M{cx},{cy - r} L{cx},{cy + r}",
              f"M{cx - 104},{cy - 118} Q{cx - 10},{cy} {cx - 104},{cy + 118}", f"M{cx + 104},{cy - 118} Q{cx + 10},{cy} {cx + 104},{cy + 118}"):
        out.append(_line(d, width, ' class="channel"', "#1d1d1f"))
    out.append(_highlight(f"M{cx - 110},{cy - 70} Q{cx - 80},{cy - 120} {cx - 20},{cy - 138}", 12 if kind == "full-grain leather" else 7, 0.5))
    return _label(out, label)


def volleyball(paint: str, fill: Fill, label: str | None, play: str = "indoor") -> list[str]:
    """A lit ball of three curved panel bands: an ``indoor`` ball's panels are glued, so their
    seams are fine lines, and a ``beach`` ball's are stitched, so they show a seam of stitches."""
    kind = play.lower()
    dark = _shade(fill.base, 0.35)
    k = 1.2

    def p(x: float, y: float) -> str:
        return f"{200 + k * (x - 200):.1f},{190 + k * (y - 190):.1f}"

    bands = (f"M{p(200, 60)} Q{p(120, 150)} {p(160, 300)} Q{p(90, 250)} {p(76, 170)} Q{p(110, 90)} {p(200, 60)} Z",
             f"M{p(318, 140)} Q{p(230, 170)} {p(210, 318)} Q{p(300, 290)} {p(326, 210)} Z")
    out = [_light(LIGHT, 0.4, 0.38), _shadow(200, 354, 130), _path(_disk(200, 190, 156), "#ffffff")]
    out += [_path(d, paint, 2.4) for d in bands]
    out.append(f'<path d="{_disk(200, 190, 156)}" fill="url(#{LIGHT})"/>')
    seams = (f"M{p(200, 60)} Q{p(260, 140)} {p(318, 140)}", f"M{p(160, 300)} Q{p(190, 260)} {p(210, 318)}", f"M{p(76, 170)} Q{p(170, 190)} {p(240, 240)}",
             f"M{p(174, 72)} Q{p(118, 170)} {p(150, 290)}", f"M{p(312, 168)} Q{p(240, 196)} {p(226, 310)}")
    extra = ' stroke-dasharray="5 5" class="stitch"' if kind == "beach" else ' class="seam"'
    out += [_line(d, 3 if kind == "beach" else 2, extra, dark) for d in seams]
    out += [_path(_disk(200, 190, 156), "none"), _highlight("M96,110 Q130,64 190,50", 9, 0.5)]
    return _label(out, label)


def _shield(cx: float, top: float, bottom: float, w: float) -> str:
    """A shin guard's shell from the front, ``w`` wide, its top rounded and its foot tapered."""
    h = w / 2
    return (f"M{cx - h + 8:.1f},{top + 18:.1f} Q{cx:.1f},{top - 12:.1f} {cx + h - 8:.1f},{top + 18:.1f} "
            f"L{cx + h:.1f},{bottom - 70:.1f} Q{cx + h - 4:.1f},{bottom:.1f} {cx:.1f},{bottom:.1f} Q{cx - h + 4:.1f},{bottom:.1f} {cx - h:.1f},{bottom - 70:.1f} Z")


def shin_guard(paint: str, fill: Fill, label: str | None, guard_type: str = "slip-in") -> list[str]:
    """The pair it is sold as, from the front: ``slip-in`` shells alone, ``ankle`` shells over
    padded ankle cups held by a strap, or ``sleeve`` shells in a knit compression sleeve."""
    kind = guard_type.lower()
    dark = _shade(fill.base, 0.35)
    top, bottom = {"ankle": (36, 262), "sleeve": (64, 302)}.get(kind, (40, 340))
    out = [_light(LIGHT), _shadow(200, 354, 160)]
    for cx in (114, 286):
        if kind == "sleeve":
            out += [*_lit(_rr(cx - 76, 30, 152, 330, 40), _tint(fill.base, 0.55)),
                    _line(" ".join(f"M{cx - 70 + 10 * i},36 L{cx - 70 + 10 * i},354" for i in range(15)), 1, ' stroke-opacity=".18" class="knit"', dark)]
        if kind == "ankle":
            out += [*_lit(f"M{cx - 64},240 L{cx + 64},240 L{cx + 70},318 Q{cx},352 {cx - 70},318 Z", _tint(fill.base, 0.35)),
                    *_lit(_rr(cx - 78, 286, 156, 26, 8), GRIP)]
        out += [*_lit(_shield(cx, top, bottom, 160 if kind != "sleeve" else 136), paint),
                _line(" ".join(f"M{cx - 52},{top + 50 + 48 * i} Q{cx},{top + 38 + 48 * i} {cx + 52},{top + 50 + 48 * i}" for i in range(int((bottom - top - 110) / 48) + 1)), LW_DETAIL, ' stroke-opacity=".6"', dark),
                _highlight(f"M{cx - 50},{top + 30} L{cx - 56},{bottom - 80}", 7, 0.45)]
    return _label(out, label)


def hockey_stick(paint: str, fill: Fill, label: str | None, hockey_type: str = "ice") -> list[str]:
    """A stick laid on the diagonal, its taped butt at the top: an ``ice`` stick ends in a low
    curved blade wrapped in tape, and a ``street`` stick in a wide moulded plastic blade."""
    kind = hockey_type.lower()
    out = [_light(LIGHT), _shadow(220, 352, 150), *_lit(_bar(58, 44, 268, 300, 30), paint),
           *_lit(_bar(58, 44, 104, 100, 32), GRIP),
           _line(" ".join(f"M{68 + 7.6 * i:.1f},{35.7 + 9.3 * i:.1f} l-20,16.6" for i in range(1, 6)), 1.4, ' stroke-opacity=".5"', "#ffffff"),
           _line("M150,146 L200,208", 5, ' stroke-opacity=".6"', _tint(fill.base, 0.6))]
    if kind == "street":
        out += [*_lit("M248,276 L292,300 Q330,300 368,288 Q378,318 364,344 Q300,356 252,330 Z", _tint(fill.base, 0.3)),
                _line(" ".join(f"M{292 + 16 * i},304 L{290 + 16 * i},340" for i in range(5)), 2.4, ' class="rib" stroke-opacity=".5"', _shade(fill.base, 0.4))]
    else:
        out += [*_lit("M252,282 L290,304 Q330,306 366,298 Q376,318 360,334 Q300,344 256,318 Z", GRIP),
                *_lit("M290,306 Q330,308 362,302 Q368,318 356,330 Q310,338 286,326 Z", "#f4f4f2"),
                _line(" ".join(f"M{298 + 12 * i},306 L{296 + 12 * i},332" for i in range(6)), 1.2, ' class="tape" stroke-opacity=".4"', "#9aa0a6")]
    out.append(_highlight("M70,40 L250,272", 5, 0.35))
    return _label(out, label)


def _face_line(x: float, bend: float = 0) -> str:
    """A line down a paddle's face at ``x``, bowed ``bend`` to the right, its ends stopped by the
    face's rounded corners so it never reaches the edge guard."""
    left, right, top, bottom, r = 116, 284, 56, 284, 46
    d = min(x - left, right - x, r)
    rise = r * (1 - math.sqrt(d / r)) ** 2
    return f"M{x},{top + rise:.1f} Q{x + bend},{(top + bottom) / 2:g} {x},{bottom - rise:.1f}"


def pickleball_paddle(paint: str, fill: Fill, label: str | None, face: str = "graphite") -> list[str]:
    """A paddle on the diagonal, its edge guard round the face and its grip wrapped: a
    ``graphite`` face shows a fine weave, a ``carbon fiber`` one a twill, a ``fiberglass`` one a
    glossy sheen, and a ``wood`` one its grain."""
    kind = face.lower()
    dark = _shade(fill.base, 0.35)
    body = _rr(108, 46, 184, 247, 54)
    parts = [*_lit(_rr(184, 286, 33, 122, 10), GRIP),
             _line(" ".join(f"M186,{300 + 16 * i} L215,{290 + 16 * i}" for i in range(7)), 1.4, ' stroke-opacity=".45"', "#ffffff"),
             *_lit(body, paint)]
    if kind in ("graphite", "carbon fiber"):
        step = 14 if kind == "graphite" else 10
        twill = "" if kind == "graphite" else ' stroke-dasharray="6 4"'
        parts.append(_line(" ".join(_face_line(116 + step * i) for i in range(int(168 / step) + 1)), LW_DETAIL, f' stroke-opacity=".3" class="weave"{twill}', dark))
    elif kind == "wood":
        parts.append(_line(" ".join(_face_line(124 + 22 * i, 12) for i in range(8)), LW_DETAIL, ' class="grain"', WOOD))
    else:
        parts.append(_highlight("M130,90 Q200,64 272,96", 14, 0.55))
    parts += [_path(body, "none", 9).replace(f'stroke="{INK}"', f'stroke="{GRIP}"'), _highlight("M124,110 L124,240", 6, 0.4)]
    return _label([_light(LIGHT), _shadow(200, 352, 150), *_tilted(parts, 45, 200, 196)], label)


def table_tennis_bat(paint: str, fill: Fill, label: str | None, blade: str = "wood") -> list[str]:
    """A round bat on the diagonal: the rubber is the SKU's color over the blade's edge, and the
    flared handle shows a ``wood`` blade's grain or a ``carbon`` blade's dark weave layers."""
    kind = blade.lower()
    hx, hy, r = 198, 141, 126
    # the rubber's lines, each ended 4 inside the disc
    grain = [(hx + dx, 1.03 * math.sqrt(r * r - dx * dx) - 4) for dx in range(14 - r, r - 9, 12)]
    parts = [*_lit(f"M{hx - 18},250 L{hx + 18},250 L{hx + 24},392 Q{hx},400 {hx - 24},392 Z", WOOD)]
    if kind == "carbon":
        parts.append(_line(" ".join(f"M{hx - 20},{270 + 24 * i} L{hx + 20},{270 + 24 * i}" for i in range(5)), 3, ' class="ply"', GRIP))
    else:
        parts.append(_line(" ".join(f"M{hx - 10 + 7 * i},256 L{hx - 12 + 8 * i},388" for i in range(4)), LW_DETAIL, ' stroke-opacity=".5" class="ply"', _shade(WOOD, 0.4)))
    parts += [_path(_ellipse_d(hx + 6, hy + 4, r, r * 1.03), WOOD), *_lit(_ellipse_d(hx, hy, r, r * 1.03), paint),
              _line(" ".join(f"M{x},{hy - half:.1f} L{x},{hy + half:.1f}" for x, half in grain), 0.8, ' stroke-opacity=".15"', "#000000"),
              _highlight(f"M{hx - 96},{hy - 40} Q{hx - 70},{hy - 100} {hx - 10},{hy - 118}", 8, 0.5)]
    return _label([_light(LIGHT), _shadow(200, 352, 140), *_tilted(parts, 45, 198, 198)], label)


SHAPES = {
    "exercise_bike": exercise_bike,
    "weight_plate": weight_plate,
    "weight_bench": weight_bench,
    "basketball": basketball,
    "volleyball": volleyball,
    "shin_guard": shin_guard,
    "hockey_stick": hockey_stick,
    "pickleball_paddle": pickleball_paddle,
    "table_tennis_bat": table_tennis_bat,
}
register(SHAPES)
