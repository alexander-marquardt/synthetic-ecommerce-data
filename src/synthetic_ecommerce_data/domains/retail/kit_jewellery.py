"""Hoop and drop earrings, analog and digital watches and a fitness band for the kit (gen#423).

Each type is drawn as its own object, on the kit's 400 x 400 sheet, in its house style: ink
outlines, the record's fill on the product's main surface (the metal of an earring, the strap of
a watch), lit from the upper left and close up, so it fills half of the product area (gen#1198).
A statement a row makes about the product is a parameter here, so a title that says
"twisted" or "pearl" or "four buttons" is a drawing that shows it.

==============  ==================================================  ===========================
shape           draws                                               params
==============  ==================================================  ===========================
hoop_earrings   a pair of open hoops, overlapping (gen#1198)        size (small, medium, large),
                                                                    band (plain, twisted, beaded)
drop_earrings   a pair of studs, each with a hanging drop (gen#1198) drop (pearl, teardrop, bar),
                                                                    gem (a color, default pearl)
analog_watch    a round case, dial and hands on a strap             strap (leather, mesh, fabric,
                                                                    silicone), case (steel, gold,
                                                                    rose), dial (plain, chrono,
                                                                    dive; gen#1113)
digital_watch   a square case with an LCD and side buttons, close   buttons (2, 4)
                up (gen#1198)
fitness_band    a slim touch screen on a ribbed band, closed as     screen (heart, steps, clock)
                worn (gen#1198)
stud_earrings   a pair of studs, each on a post with a butterfly    stud (ball, gem, pearl, knot),
                back (gen#1113)                                     stone (a stone name, for gem)
bangle          a rigid bangle seen from above, its inside showing  style (plain, hammered,
                (gen#1113, gen#1198)
                                                                    twisted, stacked)
cufflinks       a pair of cufflinks, each a face on a swivel bar    face (round, square, knot,
                (gen#1113)                                          stone), stone (a stone name)
pendant         one large pendant on a fine chain (gen#1113)        charm (heart, star, moon, cross,
                                                                    disc, pearl, stone), stone
anklet          a fine chain laid in a round, with a clasp and an   style (chain, beaded, charm,
                extender (gen#1113)                                 double)
watch_strap     the two parts of a strap, side by side (gen#1113)   material (leather, silicone,
                                                                    fabric, mesh)
charm           one charm on a lobster clasp, or a bead threaded    motif (heart, star, moon, cross,
                on a strand (gen#1113)                              clover, paw, bead, stone), stone
brooch          a brooch over the ends of its pin (gen#1113)        motif (flower, bee, bow, leaf,
                                                                    pearl, stone), stone
jewellery_box   a jewelry box, its covering in the record's color   style (case, mirror, drawers,
                (gen#1113)                                          travel)
jewellery_set   a matching necklace and pair of earrings, and a     pieces (2, 3), motif (plain,
                bracelet in a set of three (gen#1113)               heart, pearl, stone), stone
kids_watch      a kids' watch: a time teacher dial or an LCD in a   face (teacher, digital)
                round case on a silicone strap (gen#1113)
==============  ==================================================  ===========================

Every params value is a string, as a style row's ``params`` carry it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import STONES, _chain, _gem
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_more import _circle, _ring

STEEL, GOLD_CASE, ROSE_CASE = "#cfd5da", "#d4af37", "#d8a28f"
CASES = {"steel": STEEL, "gold": GOLD_CASE, "rose": ROSE_CASE}
PEARL = "#f4efe6"
SCREEN = "#c9d6c4"
#: A hoop's outer radius by size, and the tube every size is drawn in (gen#1198): a pair fills the
#: frame side by side, a small hoop smaller and so thicker for its size.
HOOP_RADIUS = {"small": 76.0, "medium": 92.0, "large": 106.0}
HOOP_TUBE = 24.0
#: How much bigger than the old 400 x 400 dial an analog watch's face is drawn (gen#1198).
DIAL_SCALE = 1.62

Point = tuple[float, float]


def _choice(what: str, value: str, options: tuple[str, ...]) -> str:
    if value not in options:
        raise ValueError(f"unknown {what} {value!r}; {', '.join(options)}")
    return value


def _arc(cx: float, cy: float, rx: float, ry: float, a0: float, a1: float, n: int = 24) -> list[Point]:
    """The points of the ellipse (cx, cy, rx, ry) from ``a0`` to ``a1`` degrees (0 at the right, 90 at the bottom)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _poly(pts: list[Point]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _open(pts: list[Point]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _lit_part(d: str, paint: str, edge: float = LW) -> list[str]:
    """A metal or strap part ``d`` in ``paint``, lit as a bag is (:func:`bag_light.shading`)."""
    return [_path(d, paint, 0), *light.shading(d), _line(d, edge)]


def _disc(cx: float, cy: float, r: float, paint: str, rim: float = 10) -> list[str]:
    """A round face seen from the front and a little above: its edge ``rim`` deep below it, in
    shade, and the face lit from the upper left."""
    face = _poly(_arc(cx, cy, r, r, 0, 360, 48))
    return [_path(_poly(_arc(cx, cy + rim, r, r, 0, 360, 48)), _shade(paint, 0.3)), *_lit_part(face, paint),
            _highlight(_open(_arc(cx, cy, r * 0.78, r * 0.78, 195, 250, 8)), 5, 0.7)]  # fmt: skip


def _word_below(out: list[str], label: str | None) -> list[str]:
    return out + ([_word(label, 200, 340, 200, 22)] if label else [])


def hoop_earrings(paint: str, fill: Fill, label: str | None, size: str = "medium", band: str = "plain") -> list[str]:
    """A pair of hoops in the record's metal, the front one overlapping the back one, each open
    at the top where its hinged post crosses: ``size`` sets the diameter, ``band`` the wire
    (plain, twisted rope or beaded)."""
    r = HOOP_RADIUS[_choice("hoop size", size, tuple(HOOP_RADIUS))]
    _choice("hoop band", band, ("plain", "twisted", "beaded"))
    t, dx = HOOP_TUBE, r * 0.6
    out: list[str] = []
    for cx, cy in ((200 + dx, 190.0), (200 - dx, 202.0)):
        hoop = _poly(_arc(cx, cy, r, r, 280, 620, 40) + _arc(cx, cy, r - t, r - t, 620, 280, 40))
        out.append(_path(hoop, paint, 0))
        mid = r - t / 2
        if band == "beaded":
            n = int(2 * math.pi * mid / (t * 1.1))
            for k in range(n):
                a = 270 + 360 * (k + 0.5) / n
                if abs(a - 450) > 14:  # the gap at the top
                    out.append(_circle(cx + mid * math.cos(math.radians(a)), cy + mid * math.sin(math.radians(a)), t * 0.55, paint, 1.4))
        out += light.shading(hoop)
        out.append(_line(hoop, LW))
        if band == "twisted":
            marks = []
            for k in range(36):
                a = math.radians(285 + k * 9.4)
                b = a + 0.12
                marks.append(f"M{cx + (r - t) * math.cos(a):.1f},{cy + (r - t) * math.sin(a):.1f} L{cx + r * math.cos(b):.1f},{cy + r * math.sin(b):.1f}")
            out.append(_line(" ".join(marks), 1.8, ' stroke-opacity=".55"'))
        top = cy - mid
        out += [_line(f"M{cx - 14:.1f},{top + 6:.1f} L{cx + 10:.1f},{top - 2:.1f}", 6, stroke=_shade(paint, 0.35)),
                _highlight(_open(_arc(cx, cy, mid + t * 0.18, mid + t * 0.18, 150, 245, 12)), 4, 0.75)]  # fmt: skip
    return _word_below(out, label)


def drop_earrings(paint: str, fill: Fill, label: str | None, drop: str = "pearl", gem: str = PEARL) -> list[str]:
    """A pair of drop earrings, the front one overlapping the back one: a metal stud top, a bail
    and a hanging ``drop`` (pearl, teardrop or bar) of the ``gem`` color."""
    _choice("drop", drop, ("pearl", "teardrop", "bar"))
    out: list[str] = []
    for cx, dy in ((262.0, -8.0), (140.0, 0.0)):
        out += [*_disc(cx, 68 + dy, 30, paint, 6), *_lit_part(_poly(_arc(cx, 116 + dy, 13, 20, 0, 360, 24)), _shade(paint, 0.1), LW_DETAIL)]
        if drop == "pearl":
            out += [*_lit_part(_poly(_arc(cx, 234 + dy, 100, 100, 0, 360, 48)), gem), _path(_poly(_arc(cx, 140 + dy, 24, 12, 180, 360, 12)), paint, LW_DETAIL),
                    _highlight(_open(_arc(cx, 234 + dy, 74, 74, 200, 250, 8)), 7, 0.8)]  # fmt: skip
        elif drop == "teardrop":
            d = f"M{cx},{132 + dy} C{cx + 30},{170 + dy} {cx + 104},{232 + dy} {cx + 100},{278 + dy} C{cx + 96},{332 + dy} {cx + 46},{352 + dy} {cx},{352 + dy} C{cx - 46},{352 + dy} {cx - 96},{332 + dy} {cx - 100},{278 + dy} C{cx - 104},{232 + dy} {cx - 30},{170 + dy} {cx},{132 + dy} Z"
            out += [*_lit_part(d, gem), _line(f"M{cx},{150 + dy} L{cx - 56},{290 + dy} L{cx},{340 + dy} L{cx + 56},{290 + dy} Z M{cx - 56},{290 + dy} L{cx + 56},{290 + dy}", 1.2, ' stroke-opacity=".45"'),
                    _highlight(f"M{cx - 60},{280 + dy} Q{cx - 58},{236 + dy} {cx - 24},{196 + dy}", 6, 0.8)]  # fmt: skip
        else:
            out += [*_lit_part(f"M{cx - 22},{136 + dy} L{cx + 22},{136 + dy} L{cx + 22},{344 + dy} Q{cx + 22},{354 + dy} {cx + 12},{354 + dy} L{cx - 12},{354 + dy} Q{cx - 22},{354 + dy} {cx - 22},{344 + dy} Z", gem),
                    _highlight(f"M{cx - 12},{148 + dy} L{cx - 12},{340 + dy}", 4, 0.7)]  # fmt: skip
    return _word_below(out, label)


def _dial_ticks(cx: float, cy: float, r: float, color: str = INK) -> str:
    ticks = []
    for k in range(12):
        a = math.radians(k * 30)
        r0 = r - (6 if k % 3 else 12)
        ticks.append(f"M{cx + r0 * math.sin(a):.1f},{cy - r0 * math.cos(a):.1f} L{cx + r * math.sin(a):.1f},{cy - r * math.cos(a):.1f}")
    return _line(" ".join(ticks), 1.8, "", color)


#: An analog watch's dial (gen#1113): plain, a chronograph's three sub-dials and pushers, or a
#: dive watch's turning bezel with its minute marks.
DIALS = ("plain", "chrono", "dive")


def _silicone_strap(paint: str, metal: str) -> list[str]:
    """A plain silicone strap's adjustment holes and its keeper."""
    return [
        *[_circle(200, y, 4.5, INK, 1) for y in (300, 316, 332)],
        *_lit_part("M120,340 L280,340 L279,356 L121,356 Z", _shade(paint, 0.12), LW_DETAIL),
    ]


def _dial(kind: str, metal: str) -> list[str]:
    """The face inside an analog case: the dial, its ticks and the extras of a ``chrono`` or a ``dive`` dial."""
    if kind == "dive":
        bezel = _path("M130,200 A70,70 0 1 0 270,200 A70,70 0 1 0 130,200 Z M144,200 A56,56 0 1 1 256,200 A56,56 0 1 1 144,200 Z", "#2d2d33", LW, ' fill-rule="evenodd"')
        marks = " ".join(f"M{200 + 58 * math.sin(math.radians(k)):.1f},{200 - 58 * math.cos(math.radians(k)):.1f} L{200 + 66 * math.sin(math.radians(k)):.1f},{200 - 66 * math.cos(math.radians(k)):.1f}" for k in range(30, 360, 30))
        return [
            _circle(200, 200, 70, metal), bezel, _line(marks, 2.2, "", "#ffffff"),
            _path("M200,134 L192,146 L208,146 Z", "#ffffff", 1.2),
            _circle(200, 200, 52, "#1f2a38", LW_DETAIL), _dial_ticks(200, 200, 46, "#ffffff"),
        ]
    out = [_circle(200, 200, 70, metal), _circle(200, 200, 58, "#fbf8f2", LW_DETAIL), _dial_ticks(200, 200, 52)]
    if kind == "chrono":
        out += [_circle(x, y, 12, "#ece6da", 1.4) for x, y in ((200, 170), (174, 212), (226, 212))]
        out += [_line(f"M{x},{y} L{x},{y - 9}", 1.4) for x, y in ((200, 170), (174, 212), (226, 212))]
        out += [_path("M258,146 L272,138 L278,150 L264,158 Z", metal, LW_DETAIL), _path("M258,254 L272,262 L278,250 L264,242 Z", metal, LW_DETAIL)]
    return out


def analog_watch(paint: str, fill: Fill, label: str | None, strap: str = "leather", case: str = "steel", dial: str = "plain") -> list[str]:
    """An analog wristwatch close up: a round case in ``case`` metal with its crown, a ``dial``
    (plain, chrono or dive) with hands under glass, and a ``leather`` (stitched, with a buckle),
    ``mesh``, ``fabric`` (striped) or ``silicone`` (with holes) strap in the record's fill."""
    _choice("strap", strap, ("leather", "mesh", "fabric", "silicone"))
    _choice("dial", dial, DIALS)
    metal = CASES[_choice("case", case, tuple(CASES))]
    upper, lower = "M125,30 L275,30 L283,150 L117,150 Z", "M117,244 L283,244 L275,358 L125,358 Z"
    out = [*_lit_part(upper, paint), *_lit_part(lower, paint)]
    if strap == "leather":
        out += [
            _line("M136,38 L142,112 M264,38 L258,112 M136,292 L142,350 M264,292 L258,350", 1.6, ' stroke-dasharray="6 4" stroke-opacity=".7"'),
            *_lit_part("M120,316 L280,316 L279,338 L121,338 Z", _shade(paint, 0.15), LW_DETAIL),
            *_lit_part("M194,304 L206,304 L206,350 L194,350 Z", metal, LW_DETAIL),
            *[_circle(200, y, 3.6, INK, 1) for y in (290, 352)],
        ]
    elif strap == "mesh":
        rows = " ".join(f"M{125 - (y - 30) * 0.066:.1f},{y} L{275 + (y - 30) * 0.066:.1f},{y}" for y in range(38, 98, 7))
        rows += " " + " ".join(f"M{117 + (y - 244) * 0.07:.1f},{y} L{283 - (y - 244) * 0.07:.1f},{y}" for y in range(300, 356, 7))
        out += [_line(rows, 1.0, ' stroke-opacity=".45"'), *_lit_part("M120,322 L280,322 L279,346 L121,346 Z", metal, LW_DETAIL)]
    elif strap == "silicone":
        out += _silicone_strap(paint, metal)
    else:
        stripe = _shade(fill.accent or fill.base, 0.1)
        out += [
            _line("M166,32 L164,104 M234,32 L236,104 M164,300 L166,356 M236,300 L234,356", 9, ' stroke-opacity=".8"', stripe),
            *_lit_part("M120,322 L280,322 L279,346 L121,346 Z", metal, LW_DETAIL),
            _line("M120,334 L280,334", 1.4),
        ]
    lugs = "M112,94 L140,80 L144,114 L116,120 Z M288,94 L260,80 L256,114 L284,120 Z M112,298 L140,312 L144,278 L116,272 Z M288,298 L260,312 L256,278 L284,272 Z"
    out += [*_lit_part(lugs, _shade(metal, 0.12), LW_DETAIL), *_lit_part("M322,180 L342,182 L342,210 L322,212 Z", metal, LW_DETAIL),
            _line("M328,184 L328,208 M334,184 L334,208", 1.2, ' stroke-opacity=".6"')]  # fmt: skip
    if dial == "chrono":
        out += [*_lit_part("M306,122 L322,106 L332,118 L316,134 Z", metal, LW_DETAIL), *_lit_part("M306,270 L322,286 L332,274 L316,258 Z", metal, LW_DETAIL)]
    k = DIAL_SCALE
    out += [
        *_lit_part(_poly(_arc(200, 196, 126, 126, 0, 360, 48)), metal),
        f'<g transform="matrix({k} 0 0 {k} {200 - 200 * k:.1f} {196 - 200 * k:.1f})">',
        *_dial(dial, metal),
        _line("M200,200 L200,164 M200,200 L226,212", 3.4, "", "#ffffff" if dial == "dive" else INK),
        _line("M200,200 L174,226", 1.2, "", "#c8312e"),
        _circle(200, 200, 4, INK, 1),
        "</g>",
        _lit("M104,196 A96,96 0 0 1 200,100 Q146,122 124,196 Z", 0.3),
        _highlight("M118,160 Q134,118 176,102", 6, 0.6),
    ]
    return out


def digital_watch(paint: str, fill: Fill, label: str | None, buttons: str = "2") -> list[str]:
    """A digital sports watch close up: a rounded square case holding an LCD that reads the time,
    ``buttons`` (2 or 4) on its sides, a silicone strap with adjustment holes in the record's fill."""
    n = int(_choice("buttons", buttons, ("2", "4")))
    case = _shade(fill.base, 0.35)
    out = [*_lit_part("M136,30 L264,30 L268,110 L132,110 Z", paint), *_lit_part("M132,290 L268,290 L264,358 L136,358 Z", paint),
           *[_circle(200, y, 4.5, INK, 1) for y in (334, 348)]]  # fmt: skip
    sides = [(74, y) for y in ((120, 272) if n == 4 else (196,))] + [(312, y) for y in ((120, 272) if n == 4 else (120,))]
    out += [p for x, y in sides for p in _lit_part(f"M{x},{y - 18} L{x + 14},{y - 18} L{x + 14},{y + 18} L{x},{y + 18} Z", _shade(case, 0.1), LW_DETAIL)]
    shell = "M122,72 L278,72 Q314,72 314,108 L314,284 Q314,320 278,320 L122,320 Q86,320 86,284 L86,108 Q86,72 122,72 Z"
    out += [
        *_lit_part(shell, case),
        _path("M132,92 L268,92 Q294,92 294,118 L294,274 Q294,300 268,300 L132,300 Q106,300 106,274 L106,118 Q106,92 132,92 Z", _shade(case, 0.25), LW_DETAIL),
        _path("M126,118 L274,118 L274,254 L126,254 Z", SCREEN, LW_DETAIL),
        '<g transform="matrix(1.9 0 0 1.9 -180 -196.4)">',
        _line("M164,178 L174,178 L174,200 L164,200 L164,214 L174,214 M182,178 L192,178 L192,214 L182,214 Z M206,178 L216,178 L216,214 L206,214 Z M224,178 L234,178 L234,214 L224,214 Z", 3, "", "#33403a"),
        _circle(200, 190, 2.4, "#33403a", 0.5),
        "</g>",
        _word("MON 14", 200, 234, 110, 20, "#33403a"),
        _lit("M126,118 L190,118 L140,254 L126,254 Z", 0.22),
    ]
    return out


def _loop(cx: float, cy: float, rx: float, ry: float, depth: float, wall: float, paint: str) -> list[str]:
    """A closed band seen from above and in front (a bangle, a fitness band's strap): its top rim
    the ellipse (cx, cy, rx, ry), ``depth`` deep and ``wall`` thick. The far wall's inside shows
    through the opening in shade, and where the opening is clear the paper shows."""
    rix, riy = rx - wall, ry - wall * ry / rx
    h = depth / 2
    a = math.degrees(math.asin(min(h / riy, 1.0)))
    back = _poly([(cx - rx, cy + h), *_arc(cx, cy, rx, ry, 180, 360), (cx + rx, cy + h), *_arc(cx, cy + depth, rix, riy, 360 - a, 180 + a)])
    front = _poly([(cx - rx, cy + h), *_arc(cx, cy, rix, riy, 180 - a, a), (cx + rx, cy + h), *_arc(cx, cy + depth, rx, ry, 0, 180)])
    inside = _poly([*_arc(cx, cy, rix, riy, 180 - a, 360 + a), *_arc(cx, cy + depth, rix, riy, 360 - a, 180 + a)])
    outline = _poly([*_arc(cx, cy, rx, ry, 180, 360), *_arc(cx, cy + depth, rx, ry, 0, 180)])
    return [
        _path(back, paint, 0), *light.shading(back), _path(inside, _shade(paint, 0.3), 0), _dim(inside, 0.12),
        _path(front, paint, 0), *light.shading(front),
        _line(outline, LW), _line(inside, LW_DETAIL), _line(_open(_arc(cx, cy, rix, riy, a, 180 - a)), LW_DETAIL),
        _highlight(_open(_arc(cx, cy, rx - wall / 2, ry - wall / 2, 190, 250, 10)), 4, 0.7),
        _highlight(_open(_arc(cx, cy + depth * 0.5, rx - 6, ry, 115, 160, 10)), 6, 0.55),
    ]  # fmt: skip


def fitness_band(paint: str, fill: Fill, label: str | None, screen: str = "heart") -> list[str]:
    """A fitness band closed as worn, seen from above and in front: a ribbed silicone band in the
    record's fill, and on its front a slim pill-shaped touch screen showing a ``heart`` rate,
    ``steps`` or the ``clock``."""
    _choice("screen", screen, ("heart", "steps", "clock"))
    out = _loop(200, 120, 166, 90, 96, 14, paint)
    out.append(_line(" ".join(f"M{200 + 166 * math.cos(math.radians(a)):.1f},{120 + 90 * math.sin(math.radians(a)) + 10:.1f} L{200 + 166 * math.cos(math.radians(a)):.1f},{120 + 90 * math.sin(math.radians(a)) + 86:.1f}" for a in range(10, 171, 8) if abs(a - 90) > 30), 1.2, ' stroke-opacity=".35"'))
    out += [
        *_lit_part("M200,150 Q260,150 260,206 L260,302 Q260,358 200,358 Q140,358 140,302 L140,206 Q140,150 200,150 Z", "#2f2f35"),
        _path("M200,166 Q246,166 246,210 L246,298 Q246,342 200,342 Q154,342 154,298 L154,210 Q154,166 200,166 Z", "#10151c", LW_DETAIL),
        '<g transform="matrix(1.25 0 0 1.25 -50 -2)">',
    ]
    if screen == "heart":
        out += [
            _path("M200,196 C180,176 186,160 200,172 C214,160 220,176 200,196 Z", "#e0474c", 1.2),
            _line("M180,222 L190,222 L194,212 L200,230 L206,216 L210,222 L220,222", 2, "", "#7fe0a0"),
            _word("72", 200, 248, 30, 16, "#ffffff"),
        ]
    elif screen == "steps":
        out += [
            _path("M190,160 C182,160 182,176 190,176 C198,176 198,160 190,160 Z M210,184 C202,184 202,200 210,200 C218,200 218,184 210,184 Z", "#7fe0a0", 1.0),
            _word("8,412", 200, 226, 44, 14, "#ffffff"),
            _line("M180,246 L220,246", 3, "", "#7fe0a0"),
        ]
    else:
        out += [_word("10:42", 200, 196, 44, 22, "#ffffff"), _word("MON", 200, 228, 30, 11, "#9fb3c8"), _line("M182,246 L218,246", 2, "", "#9fb3c8")]
    out += ["</g>", _lit("M154,210 Q154,166 200,166 Q170,180 166,250 L154,250 Z", 0.25), _highlight("M150,200 Q154,164 192,158", 4, 0.55)]
    return out


def stud_earrings(paint: str, fill: Fill, label: str | None, stud: str = "ball", stone: str = "") -> list[str]:
    """A pair of studs seen from the front, each with its post and butterfly back below: a polished metal ``ball``, a ``gem`` of the ``stone`` in a metal bezel, a ``pearl`` in a metal cup, or a ``knot`` of metal (gen#1113)."""
    _choice("stud", stud, ("ball", "gem", "pearl", "knot"))
    out: list[str] = []
    for cx in (116.0, 284.0):
        back = f"M{cx - 66},286 Q{cx - 66},256 {cx - 30},262 L{cx + 30},262 Q{cx + 66},256 {cx + 66},286 Q{cx + 66},316 {cx + 30},310 L{cx - 30},310 Q{cx - 66},316 {cx - 66},286 Z"
        out += [*_lit_part(f"M{cx - 7},214 L{cx + 7},214 L{cx + 7},266 L{cx - 7},266 Z", _shade(paint, 0.1), LW_DETAIL), *_lit_part(back, paint),
                _path(f"M{cx - 14},286 a14,10 0 1 0 28,0 a14,10 0 1 0 -28,0 Z", _shade(paint, 0.3), LW_DETAIL)]  # fmt: skip
        if stud == "pearl":
            out += [*_disc(cx, 196, 34, paint, 6), *_disc(cx, 136, 84, PEARL, 8)]
        elif stud == "gem":
            out += [*_disc(cx, 140, 84, paint), *_gem(cx, 140, 60, stone or "cubic zirconia")]
        else:
            out += _disc(cx, 140, 84, paint)
            if stud == "knot":
                out += [_line(f"M{cx - 66},{140 + 18 * k} Q{cx},{96 + 18 * k} {cx + 66},{140 + 18 * k}", 3, ' stroke-opacity=".55"') for k in (-2, -1, 0, 1, 2)]
    return _word_below(out, label)


def bangle(paint: str, fill: Fill, label: str | None, style: str = "plain") -> list[str]:
    """A rigid bangle in the record's metal seen from above and in front, its inside showing
    through the opening: ``plain`` polish, ``hammered`` dimples, a ``twisted`` rope, or a
    ``stacked`` set of three (each a ``class="band"``) (gen#1113)."""
    _choice("bangle style", style, ("plain", "hammered", "twisted", "stacked"))
    if style == "stacked":
        out = [f'<g class="band">{"".join(_loop(200, cy, 166, 92, 44, 12, paint))}</g>' for cy in (130.0, 176.0, 222.0)]
        return _word_below(out, label)
    cx, cy, rx, ry, depth = 200.0, 128.0, 166.0, 94.0, 104.0
    out = _loop(cx, cy, rx, ry, depth, 16, paint)
    if style == "hammered":
        for k in range(16):
            a = math.radians(14 + k * 9.6)
            for f in (0.28, 0.7):
                out.append(f'<ellipse cx="{cx + (rx - 4) * math.cos(a):.1f}" cy="{cy + depth * f + ry * math.sin(a):.1f}" rx="{9 * abs(math.sin(a)) + 3:.1f}" ry="7" fill="{_shade(paint, 0.15)}" stroke="none"/>')
    elif style == "twisted":
        marks = []
        for k in range(30):
            a = math.radians(6 + k * 5.6)
            x = cx + rx * math.cos(a)
            marks.append(f"M{x:.1f},{cy + ry * math.sin(a) + 4:.1f} L{x - 14 * math.sin(a):.1f},{cy + depth + ry * math.sin(a) - 4:.1f}")
        out.append(_line(" ".join(marks), 2, ' stroke-opacity=".5"'))
    return _word_below(out, label)


def cufflinks(paint: str, fill: Fill, label: str | None, face: str = "round", stone: str = "") -> list[str]:
    """A pair of cufflinks, each a ``face`` (a ``round`` or ``square`` plate, a ``knot`` of metal, or a ``stone`` inlay of the ``stone`` named) on a post with a swivel bar (gen#1113)."""
    _choice("cufflink face", face, ("round", "square", "knot", "stone"))
    out: list[str] = []
    for cx in (116.0, 284.0):
        bar = f"M{cx - 78},272 L{cx + 78},272 Q{cx + 82},294 {cx + 78},316 L{cx - 78},316 Q{cx - 82},294 {cx - 78},272 Z"
        out += [*_lit_part(f"M{cx - 12},212 L{cx + 12},212 L{cx + 12},280 L{cx - 12},280 Z", _shade(paint, 0.12), LW_DETAIL), *_lit_part(bar, paint),
                _circle(cx, 294, 7, _shade(paint, 0.3), 1.2)]  # fmt: skip
        if face == "square":
            sq = f"M{cx - 66},52 L{cx + 66},52 Q{cx + 82},52 {cx + 82},68 L{cx + 82},200 Q{cx + 82},216 {cx + 66},216 L{cx - 66},216 Q{cx - 82},216 {cx - 82},200 L{cx - 82},68 Q{cx - 82},52 {cx - 66},52 Z"
            out += [_path(sq.replace(",216", ",226").replace(",200", ",210"), _shade(paint, 0.3)), *_lit_part(sq, paint),
                    _path(f"M{cx - 62},72 L{cx + 62},72 L{cx + 62},196 L{cx - 62},196 Z", "none", 1.4, ' stroke-opacity=".5"'),
                    _highlight(f"M{cx - 66},180 L{cx - 66},70 L{cx - 20},70", 5, 0.6)]  # fmt: skip
        else:
            out += _disc(cx, 134, 84, paint)
            if face == "knot":
                out += [_line(f"M{cx - 66},{134 + 18 * k} Q{cx},{90 + 18 * k} {cx + 66},{134 + 18 * k}", 3, ' stroke-opacity=".55"') for k in (-2, -1, 0, 1, 2)]
            elif face == "stone":
                out += [*_lit_part(_poly(_arc(cx, 134, 62, 62, 0, 360, 40)), STONES.get(stone.lower(), "#2c2c32") if stone else "#2c2c32", LW_DETAIL),
                        _highlight(_open(_arc(cx, 134, 46, 46, 200, 250, 8)), 5, 0.6)]  # fmt: skip
            else:
                out.append(_circle(cx, 134, 66, "none", 1.4))
    return _word_below(out, label)


def _star(cx: float, cy: float, r: float) -> str:
    pts = []
    for k in range(10):
        a, q = math.radians(k * 36), r if k % 2 == 0 else r * 0.45
        pts.append(f"{cx + q * math.sin(a):.1f},{cy - q * math.cos(a):.1f}")
    return "M" + " L".join(pts) + " Z"


#: The outline of each metal charm, about 150 units across, hung at (200, 130).
CHARMS = {
    "heart": "M200,188 C170,140 106,152 110,214 C114,266 168,300 200,334 C232,300 286,266 290,214 C294,152 230,140 200,188 Z",
    "star": _star(200, 240, 104),
    "moon": "M226,150 A92,92 0 1 0 284,286 A76,76 0 1 1 226,150 Z",
    "cross": "M180,146 H220 V206 H276 V246 H220 V346 H180 V246 H124 V206 H180 Z",
}


def pendant(paint: str, fill: Fill, label: str | None, charm: str = "heart", stone: str = "") -> list[str]:
    """One large pendant on a fine chain, in the record's metal: a ``charm`` (heart, star, moon, cross or a plain disc), a round pearl, or a faceted ``stone`` of the stone named in a round setting (gen#1113)."""
    _choice("pendant charm", charm, (*CHARMS, "disc", "pearl", "stone"))
    out = [*_chain("M70,28 Q110,92 200,124 Q290,92 330,28", paint, 6), *_ring(200, 134, 13, paint, 5)]
    if charm in CHARMS:
        out += [_path(CHARMS[charm], paint)]
    elif charm == "disc":
        out += [_circle(200, 242, 94, paint), _circle(200, 242, 80, "none", 1.4)]
    elif charm == "pearl":
        out += [_path("M178,142 Q200,128 222,142 L232,172 Q200,160 168,172 Z", paint), _circle(200, 246, 88, PEARL)]
    else:
        out += _stone_setting(200, 242, 98, paint, stone, "pendant")
    out.append(_highlight("M150,232 Q152,200 178,186", 6, 0.5))
    if label:
        out.append(_word(label, 200, 382, 200, 22))
    return out


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """A closed ellipse as two half arcs: ``motifs.drawn_box`` measures an arc about the middle of its chord, so one full turn from the top would be measured a radius too high."""
    top, bottom = f"{cx},{cy - ry}", f"{cx},{cy + ry}"
    return f"M{top} A{rx},{ry} 0 0 1 {bottom} A{rx},{ry} 0 0 1 {top} Z"


def anklet(paint: str, fill: Fill, label: str | None, style: str = "chain") -> list[str]:
    """An anklet laid in a round, closed by a lobster clasp with an extender: a plain ``chain``, a ``beaded`` one, a chain with small ``charm`` discs, or a ``double`` chain (gen#1113)."""
    _choice("anklet style", style, ("chain", "beaded", "charm", "double"))
    cx, cy, rx, ry = 200.0, 206.0, 158.0, 138.0
    out = list(_chain(_oval(cx, cy, rx, ry), paint, 9 if style == "chain" else 6))
    if style == "double":
        out += _chain(_oval(cx, cy - 14, rx - 30, ry - 22), paint, 5)
    steps = {"beaded": range(0, 360, 12), "charm": range(60, 301, 40)}.get(style, ())
    for deg in steps:
        t = math.radians(deg)
        x, y = cx + rx * math.sin(t), cy - ry * math.cos(t)
        if style == "beaded":
            out.append(_circle(x, y, 12, paint, 2))
        else:
            out += [_line(f"M{x:.1f},{y:.1f} L{x:.1f},{y + 20:.1f}", 3), _circle(x, y + 34, 17, paint, 2.2)]
    out += [_circle(cx, cy - ry, 14, paint), _circle(cx + 4, cy - ry - 2, 5, "#ffffff", 1.4)]
    out += [_circle(cx + 26 + 17 * k, cy - ry - 8, 6, paint, 1.8) for k in range(3)]
    if label:
        out.append(_word(label, 200, 212, 160, 22))
    return out


def watch_strap(paint: str, fill: Fill, label: str | None, material: str = "leather") -> list[str]:
    """A two part watch strap laid flat, the short part with its buckle beside the long part with its holes: ``leather`` is stitched, ``silicone`` is ribbed, ``fabric`` is woven with a center stripe and ``mesh`` is a fine metal weave with a slide clasp (gen#1113)."""
    _choice("strap material", material, ("leather", "silicone", "fabric", "mesh"))
    short = "M72,70 L168,70 L160,300 L80,300 Z"
    long = "M232,30 L328,30 L318,330 Q318,372 280,372 Q242,372 242,330 Z"
    out = [_path(d, paint) for d in (short, long)]
    for x0, y in ((66, 300), (226, 30)):  # the spring bar end of each part
        out.append(f'<rect x="{x0}" y="{y - 9}" width="108" height="18" rx="9" fill="{_shade(paint, -0.18)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>')
    if material == "leather":
        for d in ("M84,82 L90,286 M156,82 L150,286", "M246,46 L254,328 Q256,358 280,358 Q304,358 306,328 L314,46"):
            out.append(_line(d, 2, ' stroke-dasharray="8 6" stroke-opacity=".7"'))
    elif material == "silicone":
        out += [_line(f"M{82 + k * 0.3:.1f},{100 + 18 * k} H{158 - k * 0.3:.1f}", 3, ' stroke-opacity=".4"') for k in range(10)]
        out += [_line(f"M{242 + k * 0.3:.1f},{60 + 18 * k} H{318 - k * 0.3:.1f}", 3, ' stroke-opacity=".4"') for k in range(7)]
    elif material == "fabric":
        stripe = _shade(paint, 0.45)
        out += [_path("M108,70 L132,70 L131,290 L109,290 Z", stripe, 1.2), _path("M268,40 L292,40 L290,370 L270,370 Z", stripe, 1.2)]
        out += [_line(f"M{76 + k * 0.4:.1f},{84 + 10 * k} H{164 - k * 0.4:.1f}", 1, ' stroke-opacity=".35"') for k in range(20)]
        out += [_line(f"M{236 + k * 0.4:.1f},{46 + 10 * k} H{324 - k * 0.4:.1f}", 1, ' stroke-opacity=".35"') for k in range(29)]
    else:
        for x, x1, y, rows, taper in ((76, 164, 80, 22, 0.35), (238, 322, 48, 30, 0.3)):
            for k in range(rows):  # each wave is as wide as the part is there
                step = (x1 - x - 2 * taper * k) / 10
                wave = f"l{step:.2f},-5 l{step:.2f},5 " * 5
                out.append(_line(f"M{x + taper * k:.1f},{y + 10 * k} {wave.strip()}", 1.2, ' stroke-opacity=".5"'))
    if material == "mesh":
        out.append(f'<rect x="62" y="38" width="116" height="44" rx="8" fill="{STEEL}" stroke="{INK}" stroke-width="{LW}"/>')
    else:  # a pin buckle, and the holes of the long part
        out += [f'<rect x="60" y="28" width="120" height="50" rx="12" fill="none" stroke="{INK}" stroke-width="15"/>',
                f'<rect x="60" y="28" width="120" height="50" rx="12" fill="none" stroke="{STEEL}" stroke-width="9"/>',
                _line("M120,78 L120,26", 7), _line("M120,78 L120,28", 3, stroke=STEEL)]
        out += [_circle(280, 206 + 28 * k, 6, "#ffffff", 2) for k in range(5)]
    if label:
        out.append(_word(label, 120, 340, 140, 20))
    return out


def _stone_setting(cx: float, cy: float, r: float, paint: str, stone: str, what: str) -> list[str]:
    """A faceted ``stone`` in a round metal setting; a stone the kit has no color for is refused."""
    if stone.lower() not in STONES:
        raise ValueError(f"unknown {what} stone {stone!r}; {', '.join(STONES)}")
    return [_circle(cx, cy, r, paint), _circle(cx, cy, r - 14, _shade(paint, -0.12), 1.4), *_gem(cx, cy - 2, r - 26, stone)]


#: What a charm draws: a pendant's outlines, two of its own, a threaded bead or a set stone.
CHARM_MOTIFS = (*CHARMS, "clover", "paw", "bead", "stone")


def charm(paint: str, fill: Fill, label: str | None, motif: str = "heart", stone: str = "") -> list[str]:
    """One charm in the record's metal, hung from a lobster clasp that clips onto a charm bracelet: a ``motif`` outline (heart, star, moon, cross, a four leaf clover, a paw print) or a faceted ``stone`` of the stone named; a ``bead`` is threaded on a strand instead (gen#1113)."""
    _choice("charm motif", motif, CHARM_MOTIFS)
    if motif == "bead":
        out = [*_chain("M16,240 L384,240", paint, 6)]
        out += [_path("M146,160 Q200,144 254,160 Q296,240 254,320 Q200,336 146,320 Q104,240 146,160 Z", paint)]
        out += [_line("M130,200 Q200,186 270,200", 2.4), _line("M130,280 Q200,294 270,280", 2.4)]
        out.append(_highlight("M140,236 Q142,196 168,176", 6, 0.5))
    else:
        clasp = "M186,52 Q200,30 214,52 L220,110 Q200,130 180,110 Z"
        out = [_path(clasp, paint), _line("M192,62 Q186,86 192,108", 3), *_ring(200, 134, 13, paint, 5)]
        if motif in CHARMS:
            out.append(_path(CHARMS[motif], paint))
        elif motif == "clover":
            out.append(_line("M200,250 Q226,306 262,346", 9))
            out.append(_line("M200,250 Q226,306 262,346", 5, stroke=paint))
            out += [_circle(200 + dx, 250 + dy, 44, paint) for dx, dy in ((0, -48), (48, 0), (0, 48), (-48, 0))]
            out.append(_circle(200, 250, 12, _shade(paint, 0.15), 1.4))
        elif motif == "paw":
            out.append(_path(_oval(200, 286, 64, 52), paint))
            out += [_circle(x, y, 26, paint) for x, y in ((128, 214), (172, 176), (228, 176), (272, 214))]
        else:
            out += _stone_setting(200, 244, 96, paint, stone, "charm")
        out.append(_highlight("M150,232 Q152,200 178,186", 6, 0.5))
    if label:
        out.append(_word(label, 200, 382, 200, 22))
    return out


BROOCH_MOTIFS = ("flower", "bee", "bow", "leaf", "pearl", "stone")


def brooch(paint: str, fill: Fill, label: str | None, motif: str = "flower", stone: str = "") -> list[str]:
    """A brooch in the record's metal, the ends of its pin (a hinge and a safety catch) showing at each side: a ``flower``, a ``bee``, a ``bow``, a ``leaf``, a ``pearl`` cluster, or a faceted ``stone`` of the stone named in an oval setting with a beaded edge (gen#1113)."""
    _choice("brooch motif", motif, BROOCH_MOTIFS)
    out = [_line("M44,200 L356,200", 9), _line("M44,200 L356,200", 4, stroke=STEEL), _circle(44, 200, 12, STEEL, 2)]
    out.append(f'<rect x="338" y="184" width="30" height="32" rx="6" fill="{STEEL}" stroke="{INK}" stroke-width="2"/>')
    if motif == "flower":
        out += [_circle(200 + 66 * math.sin(math.radians(k * 60)), 200 - 66 * math.cos(math.radians(k * 60)), 50, paint) for k in range(6)]
        out += [_circle(200, 200, 38, _shade(paint, 0.15)), _circle(200, 200, 20, _shade(paint, -0.15), 1.4)]
    elif motif == "bee":
        wing = _mix(paint, "#ffffff", 0.55)
        out += [_path(_oval(138, 150, 66, 40), wing), _path(_oval(262, 150, 66, 40), wing)]
        out += [_path(_oval(200, 236, 52, 96), paint), *(_line(f"M{154 + 4 * k},{206 + 34 * k} H{246 - 4 * k}", 7) for k in range(3))]
        out += [_circle(200, 122, 32, paint), _line("M188,94 Q176,58 150,50", 4), _line("M212,94 Q224,58 250,50", 4)]
    elif motif == "bow":
        out += [_path("M200,196 C144,104 52,118 62,196 C52,276 144,290 200,196 Z", paint)]
        out += [_path("M200,196 C256,104 348,118 338,196 C348,276 256,290 200,196 Z", paint)]
        out += [_path("M186,212 L140,350 L168,336 L188,362 L206,220 Z", paint), _path("M214,212 L260,350 L232,336 L212,362 L194,220 Z", paint)]
        out.append(f'<rect x="176" y="168" width="48" height="58" rx="12" fill="{_shade(paint, 0.12)}" stroke="{INK}" stroke-width="{LW}"/>')
    elif motif == "leaf":
        out += [_path("M76,330 Q84,108 330,76 Q318,322 76,330 Z", paint), _line("M76,330 Q196,220 330,76", 4)]
        out += [_line(f"M{x},{y} L{x + dx},{y - dy}", 2.4) for x, y, dx, dy in ((150, 260, -6, 70), (200, 208, -4, 74), (246, 152, -2, 62), (150, 262, 64, -4), (200, 210, 64, -2))]
    elif motif == "pearl":
        out.append(_circle(200, 200, 128, paint))
        out += [_circle(200 + 80 * math.sin(math.radians(k * 60)), 200 - 80 * math.cos(math.radians(k * 60)), 38, PEARL) for k in range(6)]
        out += [_circle(200, 200, 42, PEARL), _highlight("M184,186 Q188,174 200,170", 4, 0.8)]
    else:
        out += [_path(_oval(200, 200, 112, 146), paint), _path(_oval(200, 200, 96, 128), _shade(paint, -0.12), 1.4)]
        out += [_circle(200 + 104 * math.sin(math.radians(k)), 200 - 137 * math.cos(math.radians(k)), 7, paint, 1.4) for k in range(0, 360, 20)]
        if stone.lower() not in STONES:
            raise ValueError(f"unknown brooch stone {stone!r}; {', '.join(STONES)}")
        out += _gem(200, 196, 78, stone)
    if label:
        out.append(_word(label, 200, 384, 200, 22))
    return out


LINING = "#efe6d8"
MIRROR = "#dce8ee"


def _box(x: float, y: float, w: float, h: float, fill: str, rx: float = 8, width: float = LW) -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}" stroke="{INK}" stroke-width="{width:g}"/>'


def jewellery_box(paint: str, fill: Fill, label: str | None, style: str = "case") -> list[str]:
    """A jewelry box, its covering in the record's color: a closed ``case`` with a clasp, a ``mirror`` lid open over ring rolls and compartments, a chest of two ``drawers`` with knobs under a lid, or a zipped ``travel`` case (gen#1113)."""
    _choice("jewellery box style", style, ("case", "mirror", "drawers", "travel"))
    stitch = ' stroke-dasharray="7 6" stroke-opacity=".55"'
    if style == "case":
        out = [_box(56, 170, 288, 170, paint), _box(48, 110, 304, 74, paint, 12), _line("M66,128 H334", 2, stitch)]
        out += [_line("M74,190 H326 V322 H74 Z", 2, stitch), _box(184, 160, 32, 44, STEEL, 4, 2)]
    elif style == "mirror":
        out = [_box(64, 24, 272, 166, paint), _box(86, 44, 228, 126, MIRROR, 4, 2)]
        out += [_highlight("M118,150 L176,64", 8, 0.7), _highlight("M156,150 L208,74", 5, 0.6)]
        out += [_path("M64,190 L336,190 L360,226 L40,226 Z", LINING, 2), _box(40, 226, 320, 128, paint)]
        out += [_line(f"M{x},196 L{x - 4 * k},222", 2) for k, x in enumerate((130, 200, 270), -1)]
        out += [_line(f"M{60 + 30 * k},208 Q{75 + 30 * k},200 {90 + 30 * k},208", 2) for k in range(2)]
        out += [_line("M60,246 H340", 2, stitch), _box(186, 214, 28, 28, STEEL, 4, 2)]
    elif style == "drawers":
        out = [_box(64, 120, 272, 228, paint), _box(52, 88, 296, 48, paint, 10), _line("M66,104 H334", 2, stitch)]
        for y in (156, 252):
            out += [_box(86, y, 228, 78, _shade(paint, 0.08), 6), _circle(200, y + 39, 11, STEEL, 2)]
        out += [_box(84, 344, 32, 16, _shade(paint, 0.3), 4, 2), _box(284, 344, 32, 16, _shade(paint, 0.3), 4, 2)]
    else:
        out = [_box(50, 116, 300, 196, paint, 64), _line("M72,214 Q72,138 132,138 H268 Q328,138 328,214 Q328,290 268,290 H132 Q72,290 72,214 Z", 3, stitch)]
        out += [_line("M60,214 Q60,128 132,128 H268 Q340,128 340,214", 4), _box(300, 112, 22, 38, STEEL, 5, 2), _circle(311, 160, 10, "none", 2.4)]
    if label:
        out.append(_word(label, 200, 380, 220, 22))
    return out


#: What a jewellery set's pieces show (gen#1113): a polished disc, a heart, a pearl or a set stone.
SET_MOTIFS = ("plain", "heart", "pearl", "stone")


def _heart(cx: float, cy: float, r: float) -> str:
    return (f"M{cx},{cy - r * 0.35} C{cx - r * 0.5},{cy - r * 1.1} {cx - r * 1.3},{cy - r * 0.6} {cx - r},{cy + r * 0.05} "
            f"C{cx - r * 0.75},{cy + r * 0.55} {cx - r * 0.2},{cy + r * 0.8} {cx},{cy + r} "
            f"C{cx + r * 0.2},{cy + r * 0.8} {cx + r * 0.75},{cy + r * 0.55} {cx + r},{cy + r * 0.05} "
            f"C{cx + r * 1.3},{cy - r * 0.6} {cx + r * 0.5},{cy - r * 1.1} {cx},{cy - r * 0.35} Z")  # fmt: skip


def _set_piece(cx: float, cy: float, r: float, paint: str, motif: str, stone: str) -> list[str]:
    if motif == "heart":
        return [_path(_heart(cx, cy, r), paint)]
    if motif == "pearl":
        return [_circle(cx, cy - r * 0.9, r * 0.35, paint, LW_DETAIL), _circle(cx, cy, r * 0.85, PEARL)]
    if motif == "stone":
        return [_circle(cx, cy, r, paint), _circle(cx, cy, r * 0.8, _shade(paint, -0.12), 1.4), *_gem(cx, cy - r * 0.05, r * 0.62, stone)]
    return [_circle(cx, cy, r, paint), _circle(cx, cy, r * 0.75, "none", 1.4)]


def jewellery_set(paint: str, fill: Fill, label: str | None, pieces: str = "2", motif: str = "plain", stone: str = "") -> list[str]:
    """A matching set in the record's metal: a pendant necklace and a pair of drop earrings, and with ``pieces`` 3 a chain bracelet; each piece shows the set's ``motif``, a stone motif the ``stone`` named (gen#1113)."""
    n = _choice("pieces", pieces, ("2", "3"))
    _choice("jewellery set motif", motif, SET_MOTIFS)
    if motif == "stone" and stone.lower() not in STONES:
        raise ValueError(f"unknown jewellery set stone {stone!r}; {', '.join(STONES)}")
    out = [*_chain("M60,28 Q100,112 200,140 Q300,112 340,28", paint, 5), *_ring(200, 150, 9, paint, 4)]
    out += _set_piece(200, 196, 38, paint, motif, stone)
    for x in (92, 308):
        out += [_line(f"M{x - 10},{220} Q{x - 14},{196} {x},{194} Q{x + 12},{198} {x + 6},{214}", 3.4, "", paint), *_ring(x, 238, 6, paint, 3)]
        out += _set_piece(x, 270, 24, paint, motif, stone)
    if n == "3":
        out += [*_chain(_oval(200, 318, 74, 24), paint, 4.5), *_set_piece(200, 342, 16, paint, motif, stone)]
    out.append(_highlight("M176,184 Q178,170 190,164", 4, 0.5))
    if label:
        out.append(_word(label, 200, 388, 200, 20))
    return out


def kids_watch(paint: str, fill: Fill, label: str | None, face: str = "teacher") -> list[str]:
    """A kids' watch on a silicone strap in the record's fill: a ``teacher`` dial (the hours and the minutes printed, a red hour hand, a blue minute hand) or a ``digital`` LCD, in a round plastic case (gen#1113)."""
    _choice("face", face, ("teacher", "digital"))
    case = _mix(paint, "#ffffff", 0.45)
    out = [
        _path("M168,40 L232,40 L236,150 L164,150 Z", paint),
        _path("M164,250 L236,250 L232,360 L168,360 Z", paint),
        *[_circle(200, y, 3, INK, 1) for y in (274, 288, 302, 316, 330)],
        _path("M178,340 L222,340 L222,352 L178,352 Z", _shade(paint, 0.2), LW_DETAIL),
        _circle(200, 200, 78, case),
        _path("M276,188 L290,188 L290,212 L276,212 Z", case, LW_DETAIL),
    ]
    if face == "teacher":
        out += [_circle(200, 200, 64, "#fbf8f2", LW_DETAIL), _dial_ticks(200, 200, 60)]
        for k in range(1, 13):
            ang = math.radians(k * 30)
            out.append(_word(str(k), 200 + 44 * math.sin(ang), 205 - 44 * math.cos(ang), 16, 13))
        out += [_line("M200,200 L200,160", 3, "", "#3f6fb5"), _line("M200,200 L222,212", 4.4, "", "#c8312e"), _circle(200, 200, 4, INK, 1)]
    else:
        out += [
            f'<rect x="146" y="166" width="108" height="68" rx="10" fill="{SCREEN}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
            _word("10:09", 200, 208, 90, 30, "#33403a"),
            _circle(158, 266, 6, case, LW_DETAIL), _circle(242, 266, 6, case, LW_DETAIL),
        ]
    out.append(_highlight("M140,170 Q152,140 182,128", 5, 0.5))
    if label:
        out.append(_word(label, 200, 388, 200, 20))
    return out


register({"jewellery_set": jewellery_set, "kids_watch": kids_watch, "charm": charm, "brooch": brooch, "jewellery_box": jewellery_box, "pendant": pendant, "anklet": anklet, "watch_strap": watch_strap,"hoop_earrings": hoop_earrings, "drop_earrings": drop_earrings, "analog_watch": analog_watch, "digital_watch": digital_watch, "fitness_band": fitness_band, "stud_earrings": stud_earrings, "bangle": bangle, "cufflinks": cufflinks})
