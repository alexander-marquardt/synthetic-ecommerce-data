"""Fishing and golf shapes for the retail drawing kit (gen#959, slice 1).

The Fishing and Golf families of Sports & Outdoors: each product is drawn as what it is, so a
reel never reads as a rod and a golf ball never as a baseball. Outlines are the kit's ink, and
the record's fill (color and pattern) paints the main surface: a rod's blank, a reel's body, a
tackle box's shell, a club's head, a ball's cover and a glove's back.
Each is lit by one gradient (:data:`LIGHT`) and stands on a ground shadow, so it reads as
a solid object over half of its product area (gen#1202).

===============  =============================================  ==================================
shape            draws                                          params
===============  =============================================  ==================================
fishing_rod      a rod across the diagonal: cork grips, reel    rod_type (spinning, casting, fly)
                 seat, the blank and its line guides
fishing_reel     a reel from the side on its foot               reel_type (spinning, baitcasting,
                                                                spincast)
tackle_box       a box with its carry handle                    tackle_type (cantilever, drawer,
                                                                hip roof)
golf_club        a club across the diagonal: grip, shaft and    club_type (driver, fairway wood,
                 its head at address                            7 iron, sand wedge, putter)
golf_ball        a dimpled ball cut open to show its layers     construction (2-piece, 3-piece,
                                                                4-piece)
golf_glove       a glove from the back, with its wrist tab      material (cabretta leather,
                                                                synthetic, hybrid)
===============  =============================================  ==================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a rod's ``rod_type`` or a ball's ``construction`` draws what it states (gen#512).
A drawing never prints a length or a size: a style's SKUs share one image per colorway. Every
param is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import POLE, _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: A rod's cork handle and the dark rubber of a grip.
CORK = "#d9b27c"
GRIP = "#33363c"
#: The clear lid of a hip-roof tackle box's top tray.
CLEAR = "#dfe8ee"
#: The gradient every fishing and golf drawing is lit by.
LIGHT = "fishing-golf-light"


def _along(x0: float, y0: float, x1: float, y1: float, w0: float, w1: float, paint: str) -> list[str]:
    """A tapered piece from (``x0``, ``y0``) to (``x1``, ``y1``), ``w0`` wide at its start and
    ``w1`` at its end, in ``paint`` under the light."""
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n / 2, dx / n / 2
    pts = ((x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1), (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w0, y0 - ny * w0))
    return _shaded("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", paint, LIGHT, LW_DETAIL)


def _at(x0: float, y0: float, x1: float, y1: float, t: float) -> tuple[float, float]:
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t


#: A rod lies from its butt at the lower left to its tip at the upper right.
ROD = (46.0, 348.0, 366.0, 34.0)


def fishing_rod(paint: str, fill: Fill, label: str | None, rod_type: str = "spinning") -> list[str]:
    """A rod on the diagonal: a ``spinning`` rod's cork grips either side of its reel seat and its
    large guides under the blank, a ``casting`` rod's trigger and small guides on top, and a
    ``fly`` rod's fighting butt, reel seat behind a full-wells grip, and its snake guides."""
    kind = rod_type.lower()
    dark = _shade(fill.base, 0.35)
    guides: tuple[tuple[float, int], ...]  # each guide's place along the rod and its radius

    def seg(a: float, b: float, w0: float, w1: float, color: str) -> list[str]:
        return _along(*_at(*ROD, a), *_at(*ROD, b), w0, w1, color)

    out = [_light(LIGHT), _shadow(200, 362, 150)]
    if kind == "fly":
        out += seg(0.0, 0.04, 30, 30, CORK) + seg(0.04, 0.15, 24, 24, POLE) + seg(0.15, 0.37, 30, 26, CORK)
        start, guides = 0.38, ((0.45, 9), (0.55, 6), (0.64, 6), (0.73, 5), (0.82, 5), (0.91, 4))
    else:
        out += [_ell(*_at(*ROD, 0.004), 15, 15, dark)]
        out += seg(0.0, 0.25, 30, 30, CORK) + seg(0.25, 0.38, 24, 24, POLE) + seg(0.38, 0.47, 26, 22, CORK)
        start = 0.48
        guides = ((0.55, 8), (0.64, 7), (0.73, 6), (0.82, 5), (0.91, 4)) if kind == "casting" else ((0.55, 22), (0.65, 16), (0.75, 11), (0.84, 8), (0.92, 6))
        if kind == "casting":
            tx, ty = _at(*ROD, 0.3)
            out.append(_path(f"M{tx:.1f},{ty:.1f} Q{tx - 6:.1f},{ty + 30:.1f} {tx + 18:.1f},{ty + 34:.1f}", POLE, LW_DETAIL))
    out += seg(start - 0.01, start, 22, 18, dark)
    out += seg(start, 1.0, 14, 5, paint)
    side = -1 if kind == "casting" else 1
    for t, r in guides:
        gx, gy = _at(*ROD, t)
        cx, cy = gx + side * r * 0.7, gy + side * r * 0.7
        out.append(_line(f"M{gx:.1f},{gy:.1f} L{cx:.1f},{cy:.1f}", 2.4, stroke=POLE))
        out.append(_ell(cx, cy, r * 0.6 + 2, r * 0.6 + 2, "none", 2.4))
    out.append(_highlight(f"M{_at(*ROD, start + 0.04)[0]:.1f},{_at(*ROD, start + 0.04)[1] - 4:.1f} L{_at(*ROD, 0.95)[0]:.1f},{_at(*ROD, 0.95)[1] - 2:.1f}", 3, 0.6))
    return _label(out, label)


def fishing_reel(paint: str, fill: Fill, label: str | None, reel_type: str = "spinning") -> list[str]:
    """A reel from its side, filling the picture: a ``spinning`` reel hangs from its foot with the
    spool and bail in front, a ``baitcasting`` reel is a low oval with its paddle handle and
    star drag, and a ``spincast`` reel is a closed cone with its thumb button."""
    kind = reel_type.lower()
    dark = _shade(fill.base, 0.35)
    line = _tint(fill.base, 0.7)
    out = [_light(LIGHT), _shadow(200, 362, 150)]
    if kind == "baitcasting":
        out += [
            *_shaded("M120,350 L280,350 L270,328 L130,328 Z", POLE, LIGHT),
            *_shaded("M40,216 Q40,108 156,100 L252,100 Q364,108 364,216 Q364,326 252,332 L156,332 Q40,326 40,226 Z", paint, LIGHT),
            _path("M60,170 L112,170 L112,268 L60,268 Z", line, LW_DETAIL),
            _line(" ".join(f"M60,{y} L112,{y}" for y in range(180, 262, 12)), 1.2, ' stroke-opacity=".5"', dark),
            *_shaded("M38,196 L58,196 L58,240 L38,240 Z", POLE, LIGHT),
            _ell(248, 216, 82, 82, dark),
            *_shaded("M168,206 L328,206 L328,226 L168,226 Z", POLE, LIGHT),
            _ell(166, 216, 22, 30, GRIP),
            _ell(330, 216, 22, 30, GRIP),
            _path("M248,190 L256,206 L274,208 L260,220 L264,238 L248,228 L232,238 L236,220 L222,208 L240,206 Z", POLE, LW_DETAIL),
            _path("M150,100 Q200,82 250,100 Z", dark, LW_DETAIL),
            _highlight("M70,140 Q120,112 190,110", 8, 0.45),
        ]
    elif kind == "spincast":
        out += [
            *_shaded("M200,330 L272,330 L278,356 L194,356 Z", POLE, LIGHT),
            *_shaded("M34,180 Q34,150 62,146 L206,106 L206,348 L62,314 Q34,310 34,282 Z", paint, LIGHT),
            _ell(40, 230, 10, 26, dark, LW_DETAIL),
            *_shaded("M200,104 L298,104 Q318,104 318,124 L318,328 Q318,346 298,346 L200,346 Z", dark, LIGHT),
            *_shaded("M298,96 Q298,66 330,66 Q362,66 362,96 Q362,120 330,120 Q298,120 298,96 Z", POLE, LIGHT),
            *_shaded("M260,218 L346,218 L346,240 L260,240 Z", POLE, LIGHT),
            _ell(350, 276, 18, 30, GRIP),
            _ell(262, 229, 30, 30, POLE, LW_DETAIL),
            _line("M90,170 L90,290 M130,158 L130,302 M170,146 L170,314", 2, ' stroke-opacity=".5"', dark),
            _highlight("M60,170 L196,132", 8, 0.45),
        ]
    else:
        out += [
            *_shaded("M118,40 Q200,28 282,40 L278,58 Q200,48 122,58 Z", POLE, LIGHT),
            *_shaded("M180,52 L220,52 L232,140 L168,140 Z", paint, LIGHT),
            *_shaded("M350,236 A120,120 0 1,1 110,236 A120,120 0 1,1 350,236 Z", paint, LIGHT),
            _ell(230, 236, 58, 58, dark),
            _ell(230, 236, 12, 12, POLE, LW_DETAIL),
            *_shaded("M94,124 L134,140 L134,332 L94,348 Z", dark, LIGHT),
            *_shaded("M36,140 L98,140 L98,332 L36,332 Z", POLE, LIGHT),
            _path("M44,154 L90,154 L90,318 L44,318 Z", line, LW_DETAIL),
            _line(" ".join(f"M44,{y} L90,{y}" for y in range(166, 310, 12)), 1.2, ' stroke-opacity=".5"', dark),
            _line("M98,130 Q24,140 26,236 Q24,332 98,342", 4, stroke=POLE),
            *_shaded("M226,230 L330,150 L342,164 L238,244 Z", POLE, LIGHT),
            _ell(344, 140, 18, 26, GRIP),
            _highlight("M150,180 Q170,146 214,134", 8, 0.45),
        ]
    return _label(out, label)


def tackle_box(paint: str, fill: Fill, label: str | None, tackle_type: str = "cantilever") -> list[str]:
    """A box with its carry handle, filling the picture: a ``cantilever`` box shows the hinged
    arms of its trays, a ``drawer`` box its stacked drawers, and a ``hip roof`` box its two
    sloping lids over clear trays."""
    kind = tackle_type.lower()
    dark = _shade(fill.base, 0.35)
    lid = _tint(fill.base, 0.25)
    out = [_light(LIGHT), _shadow(200, 362, 170)]
    handle = [*_shaded("M140,112 L140,70 Q140,52 158,52 L242,52 Q260,52 260,70 L260,112 L240,112 L240,74 L160,74 L160,112 Z", dark, LIGHT)]
    if kind == "drawer":
        out += handle + [
            *_shaded("M36,104 L364,104 L364,346 Q364,358 352,358 L48,358 Q36,358 36,346 Z", paint, LIGHT),
            *_shaded("M32,100 L368,100 L368,144 L32,144 Z", lid, LIGHT),
        ]
        for y in (156, 222, 288):
            out += [_rect(56, y, 288, 56, _tint(fill.base, 0.45), 6, LW_DETAIL), _rect(176, y + 20, 48, 14, dark, 6, LW_DETAIL)]
        out.append(_highlight("M50,154 L50,340", 8, 0.4))
    elif kind == "hip roof":
        out += handle + [
            *_shaded("M36,196 L364,196 L364,346 Q364,358 352,358 L48,358 Q36,358 36,346 Z", paint, LIGHT),
            *_shaded("M28,200 L112,108 L200,108 L200,200 Z", lid, LIGHT),
            *_shaded("M200,200 L200,108 L288,108 L372,200 Z", lid, LIGHT),
            _path("M70,186 L118,130 L186,130 L186,186 Z", CLEAR, LW_DETAIL, ' fill-opacity=".8"'),
            _path("M214,186 L214,130 L282,130 L330,186 Z", CLEAR, LW_DETAIL, ' fill-opacity=".8"'),
            _line("M152,130 L152,186 M248,130 L248,186", 2, ' stroke-opacity=".5"'),
            _rect(84, 236, 44, 22, POLE, 4, LW_DETAIL),
            _rect(272, 236, 44, 22, POLE, 4, LW_DETAIL),
            _highlight("M48,212 L48,340", 8, 0.4),
        ]
    else:
        out += handle + [
            *_shaded("M36,150 L364,150 L364,346 Q364,358 352,358 L48,358 Q36,358 36,346 Z", paint, LIGHT),
            *_shaded("M30,108 L370,108 L370,156 L30,156 Z", lid, LIGHT),
            _line("M200,108 L200,156", LW_DETAIL),
            _line("M60,176 L120,320 M100,176 L60,320 M300,176 L340,320 M340,176 L280,320", 4, stroke=POLE),
            _rect(84, 146, 44, 24, POLE, 4, LW_DETAIL),
            _rect(272, 146, 44, 24, POLE, 4, LW_DETAIL),
            _line("M36,336 L364,336", LW_DETAIL),
            _highlight("M48,170 L48,326", 8, 0.4),
        ]
    return _label(out, label)


#: A club lies from its head at the lower left to its grip at the upper right.
CLUB = (150.0, 292.0, 360.0, 38.0)


def golf_club(paint: str, fill: Fill, label: str | None, club_type: str = "driver") -> list[str]:
    """A club on the diagonal, its head at address at the lower left: a ``driver``'s large round
    head, a ``fairway wood``'s shallower one, a ``7 iron``'s grooved blade, a ``sand wedge``'s
    open lofted blade with its wide sole, and a ``putter``'s mallet with its sight line."""
    kind = club_type.lower()
    dark = _shade(fill.base, 0.35)
    heads = {
        "driver": "M34,302 Q30,250 96,244 L150,248 Q184,256 186,292 Q182,346 112,352 Q38,352 34,302 Z",
        "fairway wood": "M44,314 Q42,270 100,266 L150,269 Q180,276 180,306 Q176,346 116,350 Q48,350 44,314 Z",
        "7 iron": "M46,336 L62,294 Q118,272 166,282 L176,296 L168,346 Q108,354 52,350 Z",
        "sand wedge": "M42,326 Q44,282 98,268 Q148,262 172,284 L174,346 Q110,356 50,350 Z",
        "putter": "M38,330 Q40,288 110,284 Q182,288 184,330 L184,346 L38,346 Z",
    }
    # Each head's own highlight, and a wood's own dark toe: another head's would float off it.
    glosses = {
        "driver": "M60,280 Q90,262 130,262",
        "fairway wood": "M66,298 Q86,282 130,282",
        "7 iron": "M74,298 Q112,289 150,290",
        "sand wedge": "M66,296 Q88,280 134,278",
        "putter": "M58,314 Q70,300 102,297",
    }
    toes = {
        "driver": "M150,248 Q184,256 186,292 Q182,346 112,352 Q160,320 150,248 Z",
        "fairway wood": "M150,269 Q180,276 180,306 Q176,346 116,350 Q158,324 150,269 Z",
    }
    kind = kind if kind in heads else "driver"
    head = heads[kind]
    out = [_light(LIGHT), _shadow(170, 360, 140)]
    out += _along(*_at(*CLUB, 0.0), *_at(*CLUB, 0.66), 9, 7, POLE)
    out += _along(*_at(*CLUB, 0.66), *_at(*CLUB, 1.0), 22, 24, GRIP)
    out.append(_line(" ".join(f"M{_at(*CLUB, t)[0] - 8:.1f},{_at(*CLUB, t)[1] - 6:.1f} L{_at(*CLUB, t)[0] + 8:.1f},{_at(*CLUB, t)[1] + 6:.1f}" for t in (0.72, 0.78, 0.84, 0.9, 0.96)), 1.4, ' stroke-opacity=".6"', "#9aa0a8"))
    out += _along(*_at(*CLUB, -0.06), *_at(*CLUB, 0.02), 16, 10, dark)
    out += _shaded(head, paint, LIGHT)
    if kind in ("7 iron", "sand wedge"):
        out.append(_line(" ".join(f"M{70 + i * 4},{300 + i * 9} L{158 - i * 2},{300 + i * 9}" for i in range(5)), 1.6, ' stroke-opacity=".6"', dark))
        out.append(_path("M52,350 Q110,356 168,346 L170,334 Q110,342 54,338 Z", POLE, LW_DETAIL))
    elif kind == "putter":
        out.append(_line("M110,290 L110,342", 3, stroke="#ffffff"))
    else:
        out.append(_path(toes[kind], dark, LW_DETAIL))
    out.append(_highlight(glosses[kind], 6, 0.5))
    return _label(out, label)


def _quarter(x: float, y: float, r: float) -> str:
    """The upper right quarter of a disc of radius ``r`` about (``x``, ``y``). Its curve is a cubic
    whose control points lie in the disc, so ``motifs.drawn_box`` reads the quarter's own extent:
    an arc command's box is its radius about the chord's midpoint, here half a radius too wide."""
    k = r * 0.5523
    return f"M{x:g},{y:g} L{x + r:.1f},{y:g} C{x + r:.1f},{y - k:.1f} {x + k:.1f},{y - r:.1f} {x:g},{y - r:.1f} Z"


def golf_ball(paint: str, fill: Fill, label: str | None, construction: str = "2-piece") -> list[str]:
    """A dimpled ball with a quarter cut away: a ``2-piece`` ball shows its core and cover, a
    ``3-piece`` one a mantle between, and a ``4-piece`` one two mantles."""
    layers = {"3-piece": 3, "4-piece": 4}.get(construction.lower(), 2)
    dark = _shade(fill.base, 0.3)
    out = [_light(LIGHT), *_shaded("M352,196 A152,152 0 1,1 48,196 A152,152 0 1,1 352,196 Z", paint, LIGHT)]
    out += [_ell(200 + dx, 196 + dy, 9, 9, dark, LW_DETAIL, ' fill-opacity=".3"')
            for dx in range(-120, 121, 34) for dy in range(-120, 121, 34) if dx * dx + dy * dy < 130 * 130 and not (dx > 0 and dy < 0)]  # fmt: skip
    out.append(_path(_quarter(200, 196, 152), _tint(fill.base, 0.2)))
    core = ("#e8823a", "#f2c230", "#3f6fb5", "#c8312e")
    for i in range(layers - 1):
        r = 138 - i * (90 / max(1, layers - 1))
        out.append(_path(_quarter(200, 196, r), core[i], 2))
    out.append(_highlight("M92,130 Q118,78 176,62", 8, 0.5))
    return _label(out, label)


def _finger(x0: float, x1: float, top: float, foot: float) -> str:
    mid = (x0 + x1) / 2
    return f"M{x0},{foot} L{x0},{top + 22} Q{x0},{top} {mid},{top} Q{x1},{top} {x1},{top + 22} L{x1},{foot} Z"


def golf_glove(paint: str, fill: Fill, label: str | None, material: str = "cabretta leather") -> list[str]:
    """A glove from the back with its wrist tab: ``cabretta leather`` shows perforated fingers,
    ``synthetic`` stretch panels between the knuckles, and ``hybrid`` both."""
    kind = material.lower()
    dark = _shade(fill.base, 0.35)
    fingers = ((98, 150, 62), (150, 202, 32), (202, 254, 44), (254, 302, 94))
    out = [_light(LIGHT), _shadow(200, 360, 130)]
    out += _shaded("M100,232 Q64,214 40,170 Q30,146 52,140 Q74,138 98,176 Z", paint, LIGHT)
    for x0, x1, top in fingers:
        out += _shaded(_finger(x0, x1, top, 190), paint, LIGHT)
    out += _shaded("M94,180 L306,180 Q314,250 304,300 L100,300 Q86,250 94,180 Z", paint, LIGHT)
    out += _shaded("M104,296 L296,296 L300,354 L100,354 Z", dark, LIGHT)
    out.append(_rect(116, 306, 110, 40, _tint(fill.base, 0.4), 8, LW_DETAIL))
    if kind in ("cabretta leather", "hybrid"):
        out += [_ell((x0 + x1) / 2 + dx, top + dy, 2.6, 2.6, dark, 1) for x0, x1, top in fingers for dx in (-10, 10) for dy in (40, 62, 84)]
    if kind in ("synthetic", "hybrid"):
        out += [_line(f"M{x},196 L{x + 6},286", 2, ' stroke-dasharray="5 4"', dark) for x in (150, 202, 254)]
    out.append(_highlight("M118,214 Q200,196 284,214", 6, 0.45))
    return _label(out, label)


SHAPES = {
    "fishing_rod": fishing_rod, "fishing_reel": fishing_reel, "tackle_box": tackle_box,
    "golf_club": golf_club, "golf_ball": golf_ball, "golf_glove": golf_glove,
}  # fmt: skip
register(SHAPES)
