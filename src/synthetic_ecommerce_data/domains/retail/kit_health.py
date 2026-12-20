"""The Health department's own shapes: a capped supplement bottle (gen#1028) and first aid
and health monitors (gen#968, slice 2).

=================  ===============================================  ================================
shape              draws                                            params
=================  ===============================================  ================================
supplement_bottle  a capped bottle with a wrapped label: a band in   nutrient, form
                   the nutrient's color, its name, a tablet or a
                   capsule glyph
plaster_box        a carton of plasters with one plaster in front   plaster (fabric, waterproof,
                   of it, drawn by ``plaster``                      clear, blister, sensitive)
first_aid_kit      a first-aid kit in the box's color, with the     case (soft pouch, hard case)
                   white cross on it
thermometer        a digital thermometer with its display           kind (digital stick, ear,
                                                                    forehead)
bp_monitor         a blood-pressure monitor with its display and    fit (upper arm, wrist)
                   its cuff
=================  ===============================================  ================================

Vitamins and minerals drew the retail ``tub`` (a tall tapered open pot), which reads as a paper
cup. The bottle is the colorway's base (white, amber, sage), the screw cap its accent. The
label carries what tells two bottles of one brand apart on a shelf: the nutrient's name, a
band colored by the nutrient (:func:`band_color`), and a glyph by ``form`` (a scored tablet
for ``Tablets``, a two-tone capsule for ``Capsules``). Both are drawing params holding the
attribute values, so a derived style that swaps the nutrient or the form is redrawn.

Each param's values of the slice 2 shapes are the lower-cased attribute values of the spec rows
(``health_rows``), so a derived style that swaps a plaster's type or a thermometer's kind draws
what it states (gen#512). The cross of a first-aid kit is the white one of the first-aid sign,
never a red one.

Every shape fills at least half of the product area, lit and shaded on a ground shadow (#1207).
A stick or an ear thermometer is small, so it is drawn with the carton it is sold in.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import zlib

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _rim,
    _shade,
    _tint,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_beauty import _box, _lit_path
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect, _tilted

#: The label band's colors: a nutrient or mineral picks one by a stable hash of its name, so
#: one nutrient has one color across brands and builds.
BANDS = (
    "#d9532b", "#e8a33a", "#e2c93f", "#7aa846", "#3f9a83", "#3e86c2",
    "#5b5fb8", "#9a58a8", "#c94f7c", "#8a6a4a", "#4a6f80", "#b33a3a",
)  # fmt: skip

#: The bottle's outline: a wide shoulder, a short neck under the cap, a round foot.
_BODY = "M84,146 Q84,108 130,100 L130,88 L270,88 L270,100 Q316,108 316,146 L316,340 A116,16 0 0 1 84,340 Z"
#: Half the body's width, which the wrapped label's edges curve by.
_HALF = 116
#: The wrapped label: its left and right edges, its top, its height and its band's height.
_LEFT, _RIGHT, _TOP, _HEIGHT, _BAND = 90, 310, 158, 160, 38


def band_color(nutrient: str) -> str:
    """The label band's color for ``nutrient``: one of :data:`BANDS`, by a stable hash."""
    return BANDS[zlib.crc32(nutrient.lower().encode()) % len(BANDS)]


def _wrapped(top: float, height: float) -> str:
    """A strip of the label from ``top`` down ``height``, its edges arcs of the bottle's rim."""
    rx, ry = _rim(_HALF)
    return (
        f"M{_LEFT},{top:g} A{rx:g},{ry:g} 0 0 0 {_RIGHT},{top:g} "
        f"L{_RIGHT},{top + height:g} A{rx:g},{ry:g} 0 0 1 {_LEFT},{top + height:g} Z"
    )


def _glyph(form: str, cx: float, cy: float, color: str) -> str:
    """A scored tablet for ``Tablets``, a two-tone capsule for ``Capsules``, an amber oval for
    ``Softgels`` and a domed drop for ``Gummies``, else nothing."""
    kind = form.strip().lower()
    if kind.startswith("tablet"):
        return (
            f'<g class="tablet">'
            f'<ellipse cx="{cx:g}" cy="{cy + 3:g}" rx="14" ry="9" fill="#e4e4e0" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="14" ry="9" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            f'<path d="M{cx - 8:g},{cy:g} L{cx + 8:g},{cy:g}" stroke="{INK}" stroke-width="1"/>'
            "</g>"
        )
    if kind.startswith("capsule"):
        left = f"M{cx:g},{cy - 8:g} L{cx - 10:g},{cy - 8:g} A8,8 0 0 0 {cx - 10:g},{cy + 8:g} L{cx:g},{cy + 8:g} Z"
        right = f"M{cx:g},{cy - 8:g} L{cx + 10:g},{cy - 8:g} A8,8 0 0 1 {cx + 10:g},{cy + 8:g} L{cx:g},{cy + 8:g} Z"
        return (
            f'<g class="capsule" transform="rotate(-30 {cx:g} {cy:g})">'
            f'<path d="{left}" fill="{color}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            f'<path d="{right}" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            "</g>"
        )
    if kind.startswith("softgel"):  # a clear amber oval with its seam (gen#968, slice 4)
        return (
            f'<g class="softgel" transform="rotate(-20 {cx:g} {cy:g})">'
            f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="15" ry="9" fill="#e0a43a" fill-opacity=".85" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            f'<path d="M{cx - 13:g},{cy:g} L{cx + 13:g},{cy:g}" stroke="{INK}" stroke-width=".8" stroke-opacity=".6"/>'
            f'<ellipse cx="{cx - 5:g}" cy="{cy - 3:g}" rx="4" ry="2" fill="#ffffff" fill-opacity=".7"/>'
            "</g>"
        )
    if kind.startswith("gumm"):  # a domed gummy drop in the nutrient's color, sugar-dusted
        return (
            f'<g class="gummy">'
            f'<path d="M{cx - 12:g},{cy + 8:g} Q{cx - 13:g},{cy - 10:g} {cx:g},{cy - 10:g} Q{cx + 13:g},{cy - 10:g} {cx + 12:g},{cy + 8:g} Z" fill="{color}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            f'<circle cx="{cx - 4:g}" cy="{cy - 3:g}" r="1.2" fill="#ffffff"/>'
            f'<circle cx="{cx + 4:g}" cy="{cy + 1:g}" r="1.2" fill="#ffffff"/>'
            "</g>"
        )
    return ""


def supplement_bottle(
    paint: str, fill: Fill, label: str | None, nutrient: str = "", form: str = ""
) -> list[str]:
    """A capped supplement bottle: the nutrient's band and name and the form's glyph on its label."""
    name = nutrient or label or ""
    color = band_color(name)
    _rx, ry = _rim(_HALF)
    sag = ry * (1 - (1 - ((_RIGHT - _LEFT) / 2 / _HALF) ** 2) ** 0.5)
    word_y = _TOP + _BAND + sag + 32
    glyph_y = word_y + 50
    glyph = _glyph(form, 0, 0, color)
    ridges = " ".join(f"M{x},44 L{x},86" for x in range(132, 276, 12))
    wrapped = _wrapped(_TOP, _HEIGHT)
    return [
        _LIT_DEFS,
        _shadow(200, 354, 136),
        f'<path class="bottle" d="{_BODY}" fill="{paint}" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>',
        _lit(_BODY),
        f'<rect class="cap" x="118" y="36" width="164" height="58" rx="8" fill="{fill.accent}" stroke="{INK}" stroke-width="{LW}"/>',
        _line(ridges, 1.2, ' stroke-opacity=".5"'),
        _lit(_box(118, 36, 282, 94, 8)),
        f'<path class="label" d="{wrapped}" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<path class="band" d="{_wrapped(_TOP, _BAND)}" fill="{color}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _word(name, 200, word_y, _RIGHT - _LEFT - 24, 32) if name else "",
        f'<g transform="translate(150 {glyph_y:g}) scale(1.7)">{glyph}</g>' if glyph else "",
        _word(form, 238, glyph_y, 106, 20, "#5a5f66") if form else "",
        _lit(wrapped),
        _highlight("M100,150 Q102,124 130,114", 6, 0.5),
    ]


#: A display's glass and its digits.
SCREEN = "#cfe3d4"
DIGITS = "#24323a"
#: The steel tip of a stick thermometer and the grey of a cuff's tube.
STEEL = "#c3c7cd"
TUBE = "#7d838c"
#: A plaster's color by its type, and the pad in its middle.
PLASTER = {
    "fabric": "#d9a77c",
    "waterproof": "#e6c3a2",
    "clear": "#f1ece4",
    "blister": "#f0dcc4",
    "sensitive": "#f3d6c2",
}
PAD = "#f8f4ee"
#: The carton a thermometer is sold in: a pale blue its white body stands out against.
MONITOR_CARTON = "#8fb3cc"
#: The white cross of the first-aid sign.
CROSS = "#ffffff"


def _cross(cx: float, cy: float, arm: float) -> str:
    """The white cross of the first-aid sign, ``arm`` from its center to each tip."""
    w = arm * 0.6
    d = (
        f"M{cx - w / 2},{cy - arm} h{w} v{arm - w / 2} h{arm - w / 2} v{w} h{-(arm - w / 2)} "
        f"v{arm - w / 2} h{-w} v{-(arm - w / 2)} h{-(arm - w / 2)} v{-w} h{arm - w / 2} Z"
    )
    return _path(d, CROSS)


def _screen(x: float, y: float, w: float, h: float, digits: str) -> list[str]:
    """A small display with its reading, as large as the display holds."""
    size = min(h * 0.62, w * 0.9 / (0.62 * len(digits)))
    return [
        _rect(x, y, w, h, SCREEN, 4, LW_DETAIL),
        f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + size * 0.36:.1f}" font-size="{size:.1f}" '
        f'font-family="Helvetica, Arial, sans-serif" text-anchor="middle" '
        f'fill="{DIGITS}">{digits}</text>',
    ]


def plaster_box(paint: str, fill: Fill, label: str | None, plaster: str = "fabric") -> list[str]:
    """A carton of plasters and, in front of it, one plaster of its ``plaster`` type."""
    out = [
        _LIT_DEFS,
        _shadow(200, 346, 160),
        _path("M40,96 L306,96 L350,64 L84,64 Z", _tint(fill.base, 0.35)),
        *_lit_path("M306,96 L350,64 L350,288 L306,320 Z", _shade(fill.base, 0.2)),
        *_lit_path(_box(40, 96, 306, 320, 5), paint),
        _rect(62, 120, 222, 56, PAPER, 5, LW_DETAIL),
    ]
    color = PLASTER.get(plaster, PLASTER["fabric"])
    if plaster == "blister":  # an oval cushion, all pad
        out += [
            _ell(242, 290, 102, 58, color),
            _ell(242, 290, 68, 36, _tint(color, 0.4), LW_DETAIL),
        ]
        out.append(_highlight("M162,276 Q178,246 214,240", 5, 0.6))
        return _label(out, label)
    outline = _box(96, 250, 360, 326, 36)
    strip = _path(outline, color)
    if plaster == "clear":
        strip = strip.replace("/>", ' fill-opacity="0.55"/>')
    out += [strip, _lit(outline, "hh-tube"), _rect(188, 261, 80, 54, PAD, 8, LW_DETAIL)]
    if plaster == "fabric":  # the breathing holes of a fabric strip
        out += [_ell(x, y, 2.6, 2.6, _shade(color, 0.3), 0)
                for x in (122, 144, 166, 290, 312, 334) for y in (274, 302)]  # fmt: skip
    if plaster == "waterproof":  # a drop of water beading on it
        out.append(_path("M322,212 Q346,248 322,266 Q298,248 322,212 Z", "#7fb7e0"))
    if plaster == "sensitive":  # the soft scalloped edge of a gentle strip
        out += [_ell(x, 250, 9, 6, color, LW_DETAIL) for x in (134, 166, 290, 322)]
    out.append(_highlight("M52,112 L52,304", 6, 0.4))
    return _label(out, label)


def first_aid_kit(paint: str, fill: Fill, label: str | None, case: str = "soft pouch") -> list[str]:
    """A first-aid kit: a zipped soft pouch or a hard case with a handle, the white cross on it."""
    out = [_LIT_DEFS, _shadow(200, 344, 162)]
    if case == "hard case":
        out += [
            _path("M146,100 L146,68 Q146,52 162,52 L238,52 Q254,52 254,68 L254,100", "none", 14),
            *_lit_path(_box(46, 96, 354, 340, 18), paint),
            _line("M46,152 L354,152", 3),
            _rect(70, 136, 26, 34, STEEL, 4, LW_DETAIL),
            _rect(304, 136, 26, 34, STEEL, 4, LW_DETAIL),
            _cross(200, 246, 72),
        ]
    else:
        pouch = (
            "M56,106 Q56,66 96,66 L304,66 Q344,66 344,106 L354,304 Q354,340 318,340 "
            "L82,340 Q46,340 46,304 Z"
        )
        out += [
            *_lit_path(pouch, paint),
            _line("M70,96 Q200,62 330,96", 5, ' stroke-dasharray="7 5"'),
            _rect(312, 78, 15, 38, STEEL, 5, LW_DETAIL),
            _cross(200, 214, 76),
        ]
    out.append(_highlight("M66,180 L66,300", 7, 0.35))
    return _label(out, label)


def _sales_carton() -> list[str]:
    """The carton a small thermometer is sold in, standing behind it with a paper panel."""
    return [
        _path("M44,90 L240,90 L272,62 L76,62 Z", _tint(MONITOR_CARTON, 0.45)),
        *_lit_path("M240,90 L272,62 L272,322 L240,350 Z", _shade(MONITOR_CARTON, 0.2)),
        *_lit_path(_box(44, 90, 240, 350, 5), MONITOR_CARTON),
        _rect(62, 112, 160, 44, PAPER, 5, LW_DETAIL),
        _highlight("M54,106 L54,336", 5, 0.5),
    ]


def thermometer(
    paint: str, fill: Fill, label: str | None, kind: str = "digital stick"
) -> list[str]:
    """A digital thermometer by ``kind``: a slim stick laid before its carton, an ear probe
    standing before it, or a forehead thermometer's wide head on its grip."""
    out = [_LIT_DEFS, _shadow(200, 352, 150)]
    if kind == "digital stick":
        out += _sales_carton()
        stick = [
            *_lit_path("M204,74 Q204,42 236,42 Q268,42 268,74 L260,300 L212,300 Z", paint),
            *_lit_path(_box(218, 300, 254, 348, 6), _tint(fill.base, 0.4)),
            *_lit_path(_box(227, 348, 245, 388, 8), STEEL),
            *_screen(214, 84, 44, 92, "36"),
            _ell(236, 214, 14, 14, _shade(fill.base, 0.25)),
            _highlight("M211,78 L214,200", 4, 0.5),
        ]
        out += _tilted(stick, -40, 236, 216)
    elif kind == "ear":
        out += [
            *_sales_carton(),
            *_lit_path(
                "M258,176 L268,100 Q272,78 294,78 Q316,78 316,100 L312,176 Z", _tint(fill.base, 0.4)
            ),
            _ell(292, 80, 16, 8, STEEL),
            *_lit_path(
                "M182,352 L206,214 Q214,160 262,160 L318,160 Q350,160 348,200 L322,352 Z", paint
            ),
            *_screen(224, 184, 98, 60, "37.1"),
            _ell(262, 296, 22, 22, _shade(fill.base, 0.25)),
            _highlight("M212,232 L196,336", 5, 0.4),
        ]
    else:  # a forehead thermometer: a wide flat head and a grip
        out += [
            *_lit_path(_box(34, 70, 72, 158, 10), _tint(fill.base, 0.4)),
            *_lit_path("M140,352 L156,176 L274,176 L294,352 Z", paint),
            *_lit_path(_box(56, 44, 360, 186, 38), paint),
            *_screen(122, 68, 180, 94, "36.8"),
            _ell(212, 230, 22, 22, _shade(fill.base, 0.25)),
            _highlight("M80,86 L80,146", 6, 0.4),
        ]
    return _label(out, label)


def bp_monitor(paint: str, fill: Fill, label: str | None, fit: str = "upper arm") -> list[str]:
    """A blood-pressure monitor: a desk unit with its arm cuff on a tube, or a wrist unit on its
    cuff."""
    cuff, key = _shade(fill.base, 0.35), _shade(fill.base, 0.25)
    out = [_LIT_DEFS, _shadow(200, 350, 160)]
    if fit == "wrist":
        out += [
            *_lit_path(_box(34, 126, 366, 274, 58), cuff),
            _line("M76,146 L76,254 M324,146 L324,254", LW_DETAIL),
            *_lit_path(_box(102, 66, 298, 336, 26), paint),
            *_screen(124, 92, 152, 112, "118"),
            _ell(200, 268, 28, 28, key),
            _highlight("M113,100 L113,306", 6, 0.35),
        ]
    else:
        out += [
            *_lit_path(
                "M38,236 Q38,222 52,222 L226,222 Q240,222 240,236 L240,336 Q240,350 226,350 "
                "L52,350 Q38,350 38,336 Z",
                cuff,
            ),
            _line("M60,222 L60,350 M38,330 L240,330", LW_DETAIL),
            _line("M214,316 Q280,352 318,276", 9, stroke=TUBE),
            *_lit_path(_box(104, 48, 362, 284, 26), paint),
            *_screen(130, 74, 206, 118, "118/76"),
            _ell(186, 238, 24, 24, key),
            _ell(280, 238, 24, 24, key),
            _highlight("M116,82 L116,254", 6, 0.35),
        ]
    return _label(out, label)


SHAPES = {
    "plaster_box": plaster_box,
    "first_aid_kit": first_aid_kit,
    "thermometer": thermometer,
    "bp_monitor": bp_monitor,
}
register(SHAPES)
register({"supplement_bottle": supplement_bottle})
