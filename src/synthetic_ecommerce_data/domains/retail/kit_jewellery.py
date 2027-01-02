"""Hoop and drop earrings, analog and digital watches and a fitness band for the kit (gen#423).

Each type is drawn as its own object, on the kit's 400 x 400 sheet, in its house style: ink
outlines, the record's fill on the product's main surface (the metal of an earring, the strap of
a watch). A statement a row makes about the product is a parameter here, so a title that says
"twisted" or "pearl" or "four buttons" is a drawing that shows it.

==============  ==================================================  ===========================
shape           draws                                               params
==============  ==================================================  ===========================
hoop_earrings   a pair of hoops hung from ear wires                 size (small, medium, large),
                                                                    band (plain, twisted, beaded)
drop_earrings   a pair of posts, each with a hanging drop           drop (pearl, teardrop, bar),
                                                                    gem (a color, default pearl)
analog_watch    a round case, dial and hands on a strap             strap (leather, mesh, fabric,
                                                                    silicone), case (steel, gold,
                                                                    rose), dial (plain, chrono,
                                                                    dive; gen#1113)
digital_watch   a square case with an LCD and side buttons          buttons (2, 4)
fitness_band    a slim touch screen on a ribbed silicone band       screen (heart, steps, clock)
stud_earrings   a pair of studs, each on a post with a butterfly    stud (ball, gem, pearl, knot),
                back (gen#1113)                                     stone (a stone name, for gem)
bangle          a rigid round bangle seen at an angle (gen#1113)    style (plain, hammered,
                                                                    twisted, stacked)
cufflinks       a pair of cufflinks, each a face on a swivel bar    face (round, square, knot,
                (gen#1113)                                          stone), stone (a stone name)
pendant         one large pendant on a fine chain (gen#1113)        charm (heart, star, moon, cross,
                                                                    disc, pearl, stone), stone
anklet          a fine chain laid in a round, with a clasp and an   style (chain, beaded, charm,
                extender (gen#1113)                                 double)
watch_strap     a strap buckled into a round (gen#1113)             material (leather, silicone,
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

The pendant, anklet, charm, brooch and jewelry set are drawn by :mod:`kit_fine_jewellery`, the watch
strap and kids' watch by :mod:`kit_watch_straps` (gen#1418); this module registers them.

Every params value is a string, as a style row's ``params`` carry it.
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
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import STONES, _annulus, _gem
from synthetic_ecommerce_data.domains.retail.kit_fine_jewellery import (
    anklet,
    brooch,
    charm,
    jewellery_set,
    pendant,
)
from synthetic_ecommerce_data.domains.retail.kit_more import _circle, _ring
from synthetic_ecommerce_data.domains.retail.kit_watch_straps import kids_watch, watch_strap

STEEL, GOLD_CASE, ROSE_CASE = "#cfd5da", "#d4af37", "#d8a28f"
CASES = {"steel": STEEL, "gold": GOLD_CASE, "rose": ROSE_CASE}
PEARL = "#f4efe6"
SCREEN = "#c9d6c4"
HOOP_RADIUS = {"small": 30.0, "medium": 44.0, "large": 58.0}


def _choice(what: str, value: str, options: tuple[str, ...]) -> str:
    if value not in options:
        raise ValueError(f"unknown {what} {value!r}; {', '.join(options)}")
    return value


def hoop_earrings(paint: str, fill: Fill, label: str | None, size: str = "medium", band: str = "plain") -> list[str]:
    """A pair of hoops in the record's metal: ``size`` sets the diameter, ``band`` the wire (plain, twisted rope or beaded)."""
    r = HOOP_RADIUS[_choice("hoop size", size, tuple(HOOP_RADIUS))]
    _choice("hoop band", band, ("plain", "twisted", "beaded"))
    out: list[str] = []
    for cx in (118, 282):
        cy = 150 + r
        out += [_line(f"M{cx},{cy - r - 22:.1f} L{cx},{cy - r:.1f}", 4), _circle(cx, cy - r - 24, 5, paint, 1.6)]
        if band == "beaded":
            out += _ring(cx, cy, r, paint, 4)
            for k in range(14):
                a = math.radians(k * 360 / 14)
                out.append(_circle(cx + r * math.sin(a), cy - r * math.cos(a), 5, paint, 1.4))
        else:
            out += _ring(cx, cy, r, paint, 11 if band == "twisted" else 9)
            if band == "twisted":
                for k in range(22):
                    a = math.radians(k * 360 / 22)
                    d = f"M{cx + (r - 6) * math.sin(a):.1f},{cy - (r - 6) * math.cos(a):.1f} L{cx + (r + 6) * math.sin(a + 0.25):.1f},{cy - (r + 6) * math.cos(a + 0.25):.1f}"
                    out.append(_line(d, 1.4, ' stroke-opacity=".55"'))
        out.append(_highlight(f"M{cx - r * 0.7:.1f},{cy - r * 0.5:.1f} Q{cx - r * 0.55:.1f},{cy - r * 0.85:.1f} {cx - r * 0.1:.1f},{cy - r * 1.02:.1f}", 3, 0.6))
    if label:
        out.append(_word(label, 200, 330, 200, 22))
    return out


def drop_earrings(paint: str, fill: Fill, label: str | None, drop: str = "pearl", gem: str = PEARL) -> list[str]:
    """A pair of drop earrings: a metal post and cap, a short chain and a hanging ``drop`` (pearl, teardrop or bar) of the ``gem`` color."""
    _choice("drop", drop, ("pearl", "teardrop", "bar"))
    out: list[str] = []
    for cx in (130, 270):
        out += [
            _circle(cx, 70, 12, paint),
            _line(f"M{cx},82 L{cx},150", 3),
            *[_circle(cx, y, 4, paint, 1.2) for y in (96, 112, 128)],
            _circle(cx, 150, 8, paint, 2),
        ]
        if drop == "pearl":
            out += [_circle(cx, 200, 38, gem), _highlight(f"M{cx - 22},188 Q{cx - 18},172 {cx - 4},166", 5, 0.8)]
        elif drop == "teardrop":
            out += [
                _path(f"M{cx},158 Q{cx + 46},228 {cx},268 Q{cx - 46},228 {cx},158 Z", gem),
                _path(f"M{cx},158 Q{cx + 46},228 {cx},268 Q{cx - 46},228 {cx},158 Z", "none", LW_DETAIL, stroke=_shade(paint, 0.2)),
                _line(f"M{cx},170 L{cx},256 M{cx - 16},210 L{cx + 16},210", 1.0, ' stroke-opacity=".4"'),
                _highlight(f"M{cx - 14},206 Q{cx - 12},192 {cx - 4},184", 4, 0.8),
            ]
        else:
            out += [
                f'<rect x="{cx - 9}" y="158" width="18" height="108" rx="6" fill="{paint}" stroke="{INK}" stroke-width="{LW}"/>',
                _line(f"M{cx - 4},168 L{cx - 4},254", 3, ' stroke-opacity=".5"', "#ffffff"),
            ]
    if label:
        out.append(_word(label, 200, 330, 200, 22))
    return out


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
    """A plain silicone strap's adjustment holes, its keeper and its buckle."""
    return [
        *[_circle(200, y, 3, INK, 1) for y in (276, 290, 304, 318, 332)],
        _path("M176,344 L224,344 L224,358 L176,358 Z", _shade(metal, 0.1), LW_DETAIL),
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
    """An analog wristwatch: a round case in ``case`` metal, a ``dial`` (plain, chrono or dive) with hands and a ``leather`` (stitched, with a buckle), ``mesh``, ``fabric`` (striped) or ``silicone`` (with holes) strap in the record's fill."""
    _choice("strap", strap, ("leather", "mesh", "fabric", "silicone"))
    _choice("dial", dial, DIALS)
    metal = CASES[_choice("case", case, tuple(CASES))]
    upper, lower = "M170,30 L230,30 L238,150 L162,150 Z", "M162,250 L238,250 L230,370 L170,370 Z"
    out = [_path(upper, paint), _path(lower, paint)]
    if strap == "leather":
        out += [
            _line("M178,38 L184,146 M222,38 L216,146 M178,262 L184,362 M222,262 L216,362", 1.2, ' stroke-dasharray="4 3"'),
            _path("M176,318 L224,318 L224,338 L176,338 Z", "none", LW_DETAIL),
            _path("M196,312 L204,312 L204,344 L196,344 Z", metal, LW_DETAIL),
            *[_circle(200, y, 2.6, INK, 1) for y in (290, 300, 354)],
        ]
    elif strap == "mesh":
        rows = " ".join(f"M{166 + (y - 30) * 0.06:.1f},{y} L{234 - (y - 30) * 0.06:.1f},{y}" for y in range(36, 150, 6))
        rows += " " + " ".join(f"M{162 + (y - 250) * 0.06:.1f},{y} L{238 - (y - 250) * 0.06:.1f},{y}" for y in range(256, 370, 6))
        out += [_line(rows, 0.8, ' stroke-opacity=".45"'), _path("M174,330 L226,330 L225,348 L175,348 Z", metal, LW_DETAIL)]
    elif strap == "silicone":
        out += _silicone_strap(paint, metal)
    else:
        stripe = _shade(fill.accent or fill.base, 0.1)
        out += [
            _line("M188,34 L190,150 M212,34 L210,150 M188,250 L190,366 M212,250 L210,366", 5, "", stripe),
            _path("M172,322 L228,322 L228,340 L172,340 Z", metal, LW_DETAIL),
            _line("M172,331 L228,331", 1.2),
        ]
    out += [
        _path("M262,188 L280,188 L280,212 L262,212 Z", metal, LW_DETAIL),
        *_dial(dial, metal),
        _line("M200,200 L200,164 M200,200 L226,212", 3.4, "", "#ffffff" if dial == "dive" else INK),
        _line("M200,200 L174,226", 1.2, "", "#c8312e"),
        _circle(200, 200, 4, INK, 1),
        _highlight("M148,166 Q160,142 186,134", 5, 0.5),
    ]
    return out


def digital_watch(paint: str, fill: Fill, label: str | None, buttons: str = "2") -> list[str]:
    """A digital sports watch: a square case holding an LCD that reads the time, ``buttons`` (2 or 4) on its sides, a silicone strap with adjustment holes in the record's fill."""
    n = int(_choice("buttons", buttons, ("2", "4")))
    case = _shade(fill.base, 0.35)
    out = [
        _path("M168,30 L232,30 L236,150 L164,150 Z", paint),
        _path("M164,250 L236,250 L232,370 L168,370 Z", paint),
        *[_circle(200, y, 3, INK, 1) for y in (276, 290, 304, 318, 332)],
        _path("M176,330 L224,330 L224,346 L176,346 Z", _shade(paint, 0.2), LW_DETAIL),
        f'<rect x="140" y="130" width="120" height="140" rx="20" fill="{case}" stroke="{INK}" stroke-width="{LW}"/>',
        f'<rect x="154" y="148" width="92" height="76" rx="8" fill="{SCREEN}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _line("M164,178 L174,178 L174,200 L164,200 L164,214 L174,214 M182,178 L192,178 L192,214 L182,214 Z M206,178 L216,178 L216,214 L206,214 Z M224,178 L234,178 L234,214 L224,214 Z", 3, "", "#33403a"),
        _circle(200, 190, 2.4, "#33403a", 0.5),
        _word("MON 14", 200, 238, 80, 14),
    ]
    for y in (160, 240)[:1] if n == 2 else (160, 240):
        out += [f'<rect x="132" y="{y - 12}" width="10" height="24" rx="3" fill="{case}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>']
    for y in (160, 240) if n == 4 else (200,):
        out += [f'<rect x="258" y="{y - 12}" width="10" height="24" rx="3" fill="{case}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>']
    out.append(_highlight("M152,142 Q170,136 200,136", 4, 0.45))
    return out


def fitness_band(paint: str, fill: Fill, label: str | None, screen: str = "heart") -> list[str]:
    """A smart-style fitness band: a slim pill-shaped touch screen showing a ``heart`` rate, ``steps`` or the ``clock``, set in a ribbed silicone band in the record's fill."""
    _choice("screen", screen, ("heart", "steps", "clock"))
    out = [
        _path("M184,24 L216,24 L218,128 L182,128 Z", paint),
        _path("M182,272 L218,272 L216,376 L184,376 Z", paint),
        _line(" ".join(f"M{184 + (y - 24) * 0.02:.1f},{y} L{216 - (y - 24) * 0.02:.1f},{y}" for y in range(34, 126, 9)), 1.2, ' stroke-opacity=".4"'),
        _line(" ".join(f"M{182 + (y - 272) * 0.02:.1f},{y} L{218 - (y - 272) * 0.02:.1f},{y}" for y in range(282, 374, 9)), 1.2, ' stroke-opacity=".4"'),
        _path("M172,330 L228,330 L228,346 L172,346 Z", _shade(paint, 0.2), LW_DETAIL),
        f'<rect x="164" y="118" width="72" height="164" rx="26" fill="#2f2f35" stroke="{INK}" stroke-width="{LW}"/>',
        f'<rect x="174" y="132" width="52" height="136" rx="18" fill="#10151c" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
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
    out.append(_highlight("M176,142 Q178,136 190,134", 3, 0.4))
    return out


def stud_earrings(paint: str, fill: Fill, label: str | None, stud: str = "ball", stone: str = "") -> list[str]:
    """A pair of studs seen from the front, each with its post and butterfly back below: a polished metal ``ball``, a ``gem`` of the ``stone`` in a metal bezel, a ``pearl`` in a metal cup, or a ``knot`` of metal (gen#1113)."""
    _choice("stud", stud, ("ball", "gem", "pearl", "knot"))
    out: list[str] = []
    for cx in (130, 270):
        out += [
            _line(f"M{cx},150 L{cx},252", 5),
            f'<rect x="{cx - 22}" y="232" width="44" height="18" rx="7" fill="{paint}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        ]
        if stud == "ball":
            out += [_circle(cx, 150, 40, paint), _highlight(f"M{cx - 24},138 Q{cx - 18},118 {cx - 2},112", 6, 0.75)]
        elif stud == "pearl":
            out += [_circle(cx, 156, 14, paint, 1.6), _circle(cx, 148, 40, PEARL), _highlight(f"M{cx - 24},136 Q{cx - 18},116 {cx - 2},110", 6, 0.8)]
        elif stud == "gem":
            out += [_circle(cx, 150, 44, paint), *_gem(cx, 150, 30, stone or "cubic zirconia")]
        else:
            out += [_circle(cx, 150, 40, paint)]
            out += [_line(f"M{cx - 30},{150 + 8 * k} Q{cx},{126 + 8 * k} {cx + 30},{150 + 8 * k}", 2.4, ' stroke-opacity=".6"') for k in (-2, 0, 2)]
    if label:
        out.append(_word(label, 200, 330, 200, 22))
    return out


def bangle(paint: str, fill: Fill, label: str | None, style: str = "plain") -> list[str]:
    """A rigid bangle in the record's metal, tilted so its round shows as an ellipse: ``plain`` polish, ``hammered`` dimples, a ``twisted`` rope, or a ``stacked`` set of three (each a ``class="band"``) (gen#1113)."""
    _choice("bangle style", style, ("plain", "hammered", "twisted", "stacked"))
    out: list[str] = []
    if style == "stacked":
        for y in (168, 200, 232):
            out.append(f'<g class="band">{_annulus(200, y, 130, 116, paint, 0.42)}{_highlight(f"M96,{y + 8} Q120,{y + 38} 180,{y + 52}", 3, 0.5)}</g>')
        return out + ([_word(label, 200, 340, 200, 22)] if label else [])
    out += [_annulus(200, 200, 140, 116, paint, 0.5), _highlight("M84,214 Q108,262 182,276", 5, 0.55)]
    if style == "hammered":
        for k in range(12):
            a = math.radians(k * 30 + 15)
            out.append(f'<ellipse cx="{200 + 128 * math.cos(a):.1f}" cy="{200 + 64 * math.sin(a):.1f}" rx="6" ry="4" fill="{_shade(paint, 0.15)}" stroke="none"/>')
    elif style == "twisted":
        for k in range(24):
            a = math.radians(k * 15)
            x0, y0 = 200 + 118 * math.cos(a), 200 + 59 * math.sin(a)
            x1, y1 = 200 + 138 * math.cos(a + 0.12), 200 + 69 * math.sin(a + 0.12)
            out.append(_line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 1.4, ' stroke-opacity=".55"'))
    if label:
        out.append(_word(label, 200, 340, 200, 22))
    return out


def cufflinks(paint: str, fill: Fill, label: str | None, face: str = "round", stone: str = "") -> list[str]:
    """A pair of cufflinks, each a ``face`` (a ``round`` or ``square`` plate, a ``knot`` of metal, or a ``stone`` inlay of the ``stone`` named) on a post with a swivel bar (gen#1113)."""
    _choice("cufflink face", face, ("round", "square", "knot", "stone"))
    out: list[str] = []
    for cx in (124, 276):
        out += [
            _line(f"M{cx},180 L{cx},256", 7),
            _line(f"M{cx},180 L{cx},256", 3.5, stroke=paint),
            f'<rect x="{cx - 34}" y="250" width="68" height="16" rx="8" fill="{paint}" stroke="{INK}" stroke-width="{LW}"/>',
        ]
        if face == "square":
            out += [f'<rect x="{cx - 50}" y="96" width="100" height="100" rx="10" fill="{paint}" stroke="{INK}" stroke-width="{LW}"/>',
                    f'<rect x="{cx - 38}" y="108" width="76" height="76" rx="6" fill="none" stroke="{INK}" stroke-width="1.2" stroke-opacity=".5"/>']
        elif face == "knot":
            out += [_circle(cx, 146, 48, paint)]
            out += [_line(f"M{cx - 40},{146 + 10 * k} Q{cx},{116 + 10 * k} {cx + 40},{146 + 10 * k}", 2.6, ' stroke-opacity=".6"') for k in (-2, 0, 2)]
        elif face == "stone":
            out += [_circle(cx, 146, 52, paint), _circle(cx, 146, 38, STONES.get(stone.lower(), "#2c2c32") if stone else "#2c2c32", 1.6)]
        else:
            out += [_circle(cx, 146, 52, paint), _circle(cx, 146, 40, "none", 1.2)]
        out.append(_highlight(f"M{cx - 32},126 Q{cx - 24},104 {cx - 4},98", 5, 0.6))
    if label:
        out.append(_word(label, 200, 330, 200, 22))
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


register({"jewellery_set": jewellery_set, "kids_watch": kids_watch, "charm": charm, "brooch": brooch, "jewellery_box": jewellery_box, "pendant": pendant, "anklet": anklet, "watch_strap": watch_strap,"hoop_earrings": hoop_earrings, "drop_earrings": drop_earrings, "analog_watch": analog_watch, "digital_watch": digital_watch, "fitness_band": fitness_band, "stud_earrings": stud_earrings, "bangle": bangle, "cufflinks": cufflinks})
