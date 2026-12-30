"""Beauty shapes for the retail drawing kit (gen#214).

Each of the ten types of :mod:`beauty_depth` has its own drawing in the kit's house style: outlines
in the kit's ink, the record's fill on the product's main surface. Each is drawn large, lit on its left
and shaded on its right over a ground shadow, so it fills over half the product area (#1207,
gen#1547). The variant axis that changes how the product looks is a param;
every param is a string with a default, so each shape draws bare.

==============  ==========================================  =====================
shape           draws                                       params
==============  ==========================================  =====================
mascara         an open tube beside its wand, held by the   effect (volume,
                cap: a fat, a long or a curved brush        length, curl)
primer          a squeeze tube standing on its cap, or a    form (tube, pump)
                pump bottle
setting_spray   a round bottle under a fine-mist atomizer   nozzle (mist, pump)
                or a long pump head
serum           a glass bottle with a rubber dropper, or    form (dropper, pump)
                a pump head, in front of its carton
face_mask       a foil sachet with a face, a clay tub with  mask (sheet, clay,
                a spatula, or a wide sleeping-mask pot      overnight)
eye_patches     a foil sachet with one pair in its window:  patch (hydrogel,
                clear gel crescents or woven cloth ones     cloth)
body_mist       an oval spray bottle, a dome cap or a       cap (dome, ring)
                ringed collar and pump
aftershave      a square-shouldered bottle, stoppered or    cap (stopper, spray)
                with a spray head
talc            a round tin with a shaker lid, or with a    lid (shaker, puff)
                powder puff on top
sun_cream       a squeeze bottle with a flip cap, a pump    form (tube, pump,
                bottle or a trigger spray, a sun on each    spray)
false_nails     a tray of glossy nails, widest to           tip (almond, coffin,
                narrowest, as many as the pack holds        square, stiletto,
                                                            oval), units_per_pack
==============  ==========================================  =====================

A drawing never prints a size or a count. These shapes draw one size (``pack_scale_families/
beauty.py``, #1207): the size is in the title, as it is for a wash bottle.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_bath_shave import _lit_path
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow

CAP = "#3a3f46"
GLASS = "#e9eef2"
#: The steel of a collar, a neck and a pump's stem.
STEEL = "#b8bec6"
#: A false nail's tray, and the wells it holds the nails in.
TRAY = "#efe6e1"
WELL = "#d9ccc6"
#: The gloss across a curved nail, and the wet light in a gel patch. Bare, as ``_LIT_DEFS``.
_GLOSS_DEFS = (
    _LIT_DEFS + '<linearGradient id="nail-gloss" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".22"/>'
    '<stop offset=".18" stop-color="#ffffff" stop-opacity=".12"/>'
    '<stop offset=".34" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".52" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
    '<radialGradient id="gel-wet" cx=".4" cy=".3" r=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".65"/>'
    '<stop offset=".55" stop-color="#ffffff" stop-opacity=".08"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".26"/></radialGradient>'
)


def _ell(cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW) -> str:
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _rect(
    x: float, y: float, w: float, h: float, fill: str, r: float = 6, width: float = LW
) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _label(out: list[str], label: str | None) -> list[str]:
    if label:
        out += _panel(264, 350, 100, 28, label, 16)
    return out


def _box(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    """A rounded rectangle as a path, for a face the light is laid over."""
    return (
        f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} "
        f"L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x0 + r:g},{y1:g} "
        f"Q{x0:g},{y1:g} {x0:g},{y1 - r:g} L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"
    )


def _round(x0: float, x1: float, top: float, foot: float, r: float) -> str:
    """A round body standing on ``foot``: shoulders of radius ``r`` at ``top``, a curved base."""
    return (
        f"M{x0:g},{top + r:g} Q{x0:g},{top:g} {x0 + r:g},{top:g} L{x1 - r:g},{top:g} "
        f"Q{x1:g},{top:g} {x1:g},{top + r:g} L{x1:g},{foot - 10:g} "
        f"A{(x1 - x0) / 2:g},10 0 0 1 {x0:g},{foot - 10:g} Z"
    )


def _quarter(paint: str, fill: Fill, x0: float, x1: float, side: float, top: float,
             foot: float, r: float = 26) -> list[str]:  # fmt: skip
    """A flat-sided bottle in three-quarter view: its lit front from ``x0`` to ``x1`` and its
    shaded side, ``side`` wide, at the right."""
    end = x1 + side
    back = (
        f"M{x1:g},{top + r:g} Q{x1:g},{top + 8:g} {x1 - 8:g},{top:g} L{x1 + 12:g},{top - 5:g} "
        f"Q{end:g},{top:g} {end:g},{top + r:g} L{end:g},{foot - 26:g} "
        f"Q{end:g},{foot - 10:g} {end - 14:g},{foot - 7:g} L{x1 - 4:g},{foot:g} Z"
    )
    front = (
        f"M{x0:g},{top + r:g} Q{x0:g},{top:g} {x0 + r:g},{top:g} L{x1 - 8:g},{top:g} "
        f"Q{x1:g},{top + 8:g} {x1:g},{top + r:g} L{x1:g},{foot - 16:g} "
        f"Q{x1:g},{foot:g} {x1 - 16:g},{foot:g} L{x0 + 16:g},{foot:g} "
        f"Q{x0:g},{foot:g} {x0:g},{foot - 16:g} Z"
    )
    return [*_lit_path(back, _shade(fill.base, 0.25)), *_lit_path(front, paint)]


def _pump(cx: float, top: float, color: str = CAP) -> list[str]:
    """A pump on a bottle whose shoulder is at ``top``: a stem, a collar and a long head."""
    head = (
        f"M{cx - 50:g},{top - 46:g} L{cx - 50:g},{top - 66:g} Q{cx - 50:g},{top - 80:g} {cx - 34:g},{top - 80:g} "
        f"L{cx + 82:g},{top - 80:g} Q{cx + 106:g},{top - 80:g} {cx + 106:g},{top - 50:g} "
        f"L{cx + 86:g},{top - 50:g} Q{cx + 84:g},{top - 58:g} {cx + 70:g},{top - 58:g} "
        f"L{cx + 50:g},{top - 46:g} Z"
    )
    return [
        *_lit_path(_box(cx - 14, top - 50, cx + 14, top - 20, 2), STEEL),
        *_lit_path(_box(cx - 48, top - 28, cx + 48, top + 4, 6), color),
        *_lit_path(head, color, 3, "hh-tube"),
    ]


def _atomizer(cx: float, top: float) -> list[str]:
    """A fine-mist spray head on a shoulder at ``top``: a steel collar, a tall actuator and the
    spray hole on its front."""
    return [
        *_lit_path(_box(cx - 52, top - 24, cx + 52, top + 4, 5), STEEL),
        *_lit_path(_box(cx - 42, top - 80, cx + 42, top - 22, 12), CAP),
        _ell(cx, top - 54, 9, 9, STEEL, 2),
        _ell(cx, top - 54, 2.6, 2.6, INK, 0.6),
    ]


def mascara(paint: str, fill: Fill, label: str | None, effect: str = "volume") -> list[str]:
    """A mascara: the open tube, and beside it the cap holding its wand up: ``volume`` (a fat oval
    brush), ``length`` (a long slim brush) or ``curl`` (a brush bent into a curve)."""
    bristle = _shade(fill.base, 0.35)
    out = [
        _LIT_DEFS,
        _shadow(200, 354, 150),
        *_lit_path(_box(96, 34, 150, 82, 4), STEEL),
        _line("M96,50 L150,50 M96,64 L150,64", 2),
        *_lit_path(_round(62, 184, 76, 358, 16), paint),
        _line("M62,116 L184,116 M62,124 L184,124", 2),
        *_lit_path(_box(267, 120, 281, 214, 3), "#8d949c"),
    ]
    e = effect.lower()
    if e == "length":
        out += [
            *_lit_path(_box(252, 32, 296, 178, 20), bristle),
            _line(" ".join(f"M246,{y} L302,{y}" for y in range(50, 170, 11)), 2),
        ]
    elif e == "curl":
        out += [
            *_lit_path(
                "M250,178 Q232,110 262,62 Q284,30 326,30 Q340,34 332,48 Q306,66 300,108 "
                "Q296,146 300,178 Q276,190 250,178 Z",
                bristle,
            ),
            _line(
                "M238,164 L306,168 M236,144 L304,150 M236,124 L304,132 M240,104 L308,114 "
                "M248,84 L314,98 M260,62 L322,82 M278,42 L330,66 M300,30 L336,54",
                2,
            ),
        ]
    else:
        out += [
            *_lit_path(
                "M274,30 Q324,40 324,106 Q324,172 274,182 Q224,172 224,106 Q224,40 274,30 Z",
                bristle,
            ),
            _line(
                "M240,52 L308,52 M226,68 L322,68 M220,84 L328,84 M218,100 L330,100 "
                "M218,116 L330,116 M222,132 L326,132 M228,148 L320,148 M242,164 L306,164",
                2,
            ),
        ]
    out += [
        *_lit_path(_round(214, 334, 206, 358, 14), CAP),
        _line("M214,330 L334,330", 2, stroke=STEEL),
    ]
    return _label(out, label)


def primer(paint: str, fill: Fill, label: str | None, form: str = "tube") -> list[str]:
    """A face primer: a ``tube`` standing on its flat cap, or a ``pump`` bottle."""
    if form.lower() == "pump":
        out = [
            _LIT_DEFS,
            _shadow(200, 354, 130),
            *_pump(186, 112),
            *_quarter(paint, fill, 94, 260, 46, 112, 358),
            _rect(114, 196, 126, 92, _tint(fill.base, 0.6), 6, 2),
        ]
    else:
        out = [
            _LIT_DEFS,
            _shadow(200, 354, 130),
            *_lit_path(
                "M84,44 L316,44 L290,304 Q288,314 278,314 L122,314 Q112,314 110,304 Z", paint
            ),
            *_lit_path(_box(80, 30, 320, 54, 3), _tint(fill.base, 0.4)),
            _line(" ".join(f"M{x},34 L{x},50" for x in range(92, 316, 12)), 1.6),
            *_lit_path(_box(116, 310, 284, 358, 8), CAP),
            _rect(134, 130, 132, 110, _tint(fill.base, 0.6), 6, 2),
        ]
    return _label(out, label)


def setting_spray(paint: str, fill: Fill, label: str | None, nozzle: str = "mist") -> list[str]:
    """A setting spray: a round bottle under a ``mist`` atomizer (a round spray head) or a
    ``pump`` (a long pump head with a spout)."""
    out = [
        _LIT_DEFS,
        _shadow(200, 354, 130),
        *(_pump(192, 110) if nozzle.lower() == "pump" else _atomizer(200, 110)),
        *_lit_path(_round(92, 308, 110, 360, 44), paint),
        *_lit_path("M92,196 L308,196 L308,286 L92,286 Z", _tint(fill.base, 0.6), 2),
    ]
    return _label(out, label)


def serum(paint: str, fill: Fill, label: str | None, form: str = "dropper") -> list[str]:
    """A serum: a glass bottle with a rubber ``dropper`` bulb, or with a ``pump`` head, standing in
    front of the carton it is sold in."""
    out = [
        _LIT_DEFS,
        _shadow(200, 354, 150),
        *_lit_path("M196,52 L222,38 L222,346 L196,356 Z", _shade(fill.base, 0.25)),
        *_lit_path("M52,52 L196,52 L196,356 L52,356 Z", paint),
        _path("M52,52 L78,38 L222,38 L196,52 Z", _tint(fill.base, 0.45)),
        _rect(70, 92, 88, 96, _tint(fill.base, 0.6), 4, 2),
        *_lit_path(_round(166, 344, 178, 360, 34), _tint(fill.base, 0.55)),
        *_lit_path("M166,240 L344,240 L344,322 L166,322 Z", paint, 2),
    ]
    if form.lower() == "pump":
        out += _pump(250, 180)
    else:
        out += [
            *_lit_path("M228,138 L228,92 Q228,52 255,52 Q282,52 282,92 L282,138 Z", "#7c4a3e"),
            *_lit_path(_box(208, 132, 302, 182, 6), CAP),
            _line(" ".join(f"M{x},138 L{x},176" for x in range(218, 300, 10)), 1.6, stroke=STEEL),
        ]
    return _label(out, label)


def face_mask(paint: str, fill: Fill, label: str | None, mask: str = "sheet") -> list[str]:
    """A face mask: a ``sheet`` mask's foil sachet with a face and eye holes, a ``clay`` mask's tub
    with its spatula, or an ``overnight`` mask's wide shallow pot."""
    m = mask.lower()
    if m == "clay":
        out = [
            _LIT_DEFS,
            _shadow(200, 354, 155),
            _line("M262,150 L338,44", 18, stroke=INK),
            _line("M262,150 L338,44", 12, stroke="#d9c3a0"),
            *_lit_path(
                "M54,172 L346,172 L330,340 Q328,358 306,358 L94,358 Q72,358 70,340 Z", paint
            ),
            *_lit_path(_box(40, 118, 360, 176, 14), CAP),
            _line("M44,160 L356,160", 2, stroke=STEEL),
            _rect(116, 208, 168, 100, _tint(fill.base, 0.6), 8, 2),
        ]
    elif m == "overnight":
        out = [
            _LIT_DEFS,
            _shadow(200, 354, 160),
            *_lit_path(
                "M44,196 L356,196 L344,330 Q340,358 308,358 L92,358 Q60,358 56,330 Z", paint
            ),
            *_lit_path("M34,130 L34,188 Q34,202 48,202 L352,202 Q366,202 366,188 L366,130 Z", CAP),
            *_lit_path(
                "M34,130 A166,34 0 1 0 366,130 A166,34 0 1 0 34,130 Z", _tint(fill.base, 0.4)
            ),
            _rect(112, 234, 176, 84, _tint(fill.base, 0.6), 8, 2),
        ]
    else:
        out = [
            _LIT_DEFS,
            _shadow(200, 354, 130),
            *_lit_path(_box(82, 32, 318, 358, 8), paint),
            _line("M82,60 L318,60 M82,332 L318,332", 2.4, ' stroke-dasharray="5 4"'),
            *_lit_path(
                "M200,88 Q124,88 124,186 Q124,290 200,312 Q276,290 276,186 Q276,88 200,88 Z",
                _tint(fill.base, 0.5),
            ),
            _ell(168, 178, 17, 10, "#ffffff", 2.4),
            _ell(232, 178, 17, 10, "#ffffff", 2.4),
            _line("M200,194 L200,232 M176,264 Q200,280 224,264", 2.6),
        ]
    return _label(out, label)


#: The left patch of a pair, from its middle: a comma, wide at the nose and tapered to the temple.
_PATCH = "M-62,-22 Q-66,-40 -50,-40 Q-38,-38 -26,-22 Q-4,2 34,-10 Q58,-18 62,-2 Q62,22 30,34 Q-14,46 -42,18 Q-58,2 -62,-22 Z"


def _patch(cx: float, side: int, cloth: bool, gel: str) -> str:
    """One eye patch, mirrored by ``side``: clear wet gel, or woven cloth."""
    face = _path(_PATCH, "#fbfaf6" if cloth else gel, 2.6)
    if cloth:
        weave = "M-50,-22 L20,26 M-30,-20 L34,22 M-46,0 L-14,30 M4,-4 L48,14 M-54,-30 L-46,-34 M-44,4 L-30,-14 M-28,22 L4,-6 M-4,34 L32,-6 M22,30 L52,-6"
        marks = [_lit(_PATCH), _line(weave, 1.3, ' class="weave" stroke-opacity=".4"')]
    else:
        marks = [
            _lit(_PATCH, "gel-wet"),
            _highlight("M-50,-26 Q-40,6 -6,18", 5, 0.85, ' class="gloss"'),
            _highlight("M20,16 Q38,12 48,2", 3, 0.7),
        ]
    shadow = (
        f'<path class="cast" transform="translate({3 * side} 6)" d="{_PATCH}" fill="#2b3040" '
        f'fill-opacity=".25" stroke="none"/>'
    )
    return f'<g transform="translate({cx:g} 146) scale({side} 1)">{"".join((shadow, face, *marks))}</g>'


def eye_patches(paint: str, fill: Fill, label: str | None, patch: str = "hydrogel") -> list[str]:
    """Eye patches: a foil sachet with one pair in its window, ``hydrogel`` (clear gel) or ``cloth``
    (woven). A pack of six pairs is six sachets (:mod:`pack_copies`)."""
    ends = " ".join(f"M{x},{y} l0,16" for y in (66, 316) for x in range(52, 354, 10))
    body = "M40,62 L360,62 L356,90 Q362,200 356,308 L360,338 L40,338 L44,308 Q38,200 44,90 Z"
    out = [
        _GLOSS_DEFS,
        _shadow(200, 342, 160),
        *_lit_path(body, paint),
        _line(ends, 1.4, ' stroke-opacity=".3"'),
        _line("M44,90 Q200,84 356,90 M44,308 Q200,314 356,308", LW, ' stroke-opacity=".35"'),
        *_lit_path(_box(60, 98, 340, 204, 22), _tint(fill.base, 0.72), LW, "hh-tube"),
        _patch(130, 1, patch.lower() == "cloth", _shade(fill.base, 0.12)),
        _patch(270, -1, patch.lower() == "cloth", _shade(fill.base, 0.12)),
        _line(
            "M60,226 Q92,236 84,264 M342,232 Q318,244 326,272",
            2,
            ' class="folds" stroke-opacity=".3"',
        ),
        _highlight("M56,214 Q52,256 58,298", 6, 0.6),
        _rect(110, 226, 180, 62, "#ffffff", 8, LW_DETAIL),
    ]
    return _label(out, label)


def body_mist(paint: str, fill: Fill, label: str | None, cap: str = "dome") -> list[str]:
    """A body mist: an oval spray bottle in three-quarter view, under a ``dome`` cap or a ``ring``
    collar and pump."""
    out = [_LIT_DEFS, _shadow(200, 354, 130)]
    if cap.lower() == "ring":
        out += [*_pump(188, 114), *_lit_path(_box(124, 98, 252, 116, 5), STEEL)]
    else:
        out += _lit_path("M122,126 L122,84 Q122,32 192,32 Q262,32 262,84 L262,126 Z", CAP)
    out += [
        *_quarter(paint, fill, 92, 264, 46, 116, 358, 40),
        _path("M178,166 Q226,206 178,262 Q130,206 178,166 Z", _tint(fill.base, 0.6), 2.4),
        _line("M178,180 L178,284 M178,222 L198,206 M178,236 L158,220", 2),
    ]
    return _label(out, label)


def aftershave(paint: str, fill: Fill, label: str | None, cap: str = "stopper") -> list[str]:
    """An aftershave: a heavy square-shouldered glass bottle in three-quarter view, with a
    ``stopper`` or a ``spray`` head."""
    out = [_LIT_DEFS, _shadow(200, 354, 140)]
    if cap.lower() == "spray":
        out += _pump(186, 114)
    else:
        out += [
            *_lit_path(_box(152, 100, 224, 124, 3), STEEL),
            *_lit_path("M132,106 L132,52 Q132,32 154,32 L222,32 Q244,32 244,52 L244,106 Z", CAP),
        ]
    out += [
        *_quarter(paint, fill, 72, 278, 54, 118, 358, 12),
        _path("M72,134 L278,134 L278,160 L72,160 Z", _tint(fill.base, 0.45), 2.4),
        _path(
            "M72,326 L278,326 L278,342 Q278,358 262,358 L88,358 Q72,358 72,342 Z",
            _tint(fill.base, 0.6),
            2.4,
        ),
        _rect(112, 192, 126, 96, _tint(fill.base, 0.6), 4, 2),
    ]
    return _label(out, label)


def talc(paint: str, fill: Fill, label: str | None, lid: str = "shaker") -> list[str]:
    """A talc: a round tin with a ``shaker`` lid (a ring of sprinkle holes) or a powder ``puff`` on top."""
    puff = lid.lower() == "puff"
    top = 160 if puff else 112
    out = [
        _LIT_DEFS,
        _shadow(200, 354, 140),
        *_lit_path(_round(78, 322, top, 360, 4), paint),
        _line(f"M78,{top + 50} L322,{top + 50} M78,318 L322,318", 2.4),
        *_lit_path(
            f"M70,{top - 34} L330,{top - 34} L330,{top + 14} A130,14 0 0 1 70,{top + 14} Z", CAP
        ),
    ]
    if puff:
        out += [
            *_lit_path(
                "M70,126 A130,20 0 1 0 330,126 A130,20 0 1 0 70,126 Z", _tint(fill.base, 0.2)
            ),
            *_lit_path(
                "M96,96 Q92,36 200,32 Q308,36 304,96 Q300,134 200,136 Q100,134 96,96 Z", "#f7f1e6"
            ),
            _line("M122,84 Q200,56 278,84 M118,104 Q200,84 282,104", 1.8, stroke="#b9ac95"),
        ]
    else:
        out += [
            *_lit_path("M70,78 A130,34 0 1 0 330,78 A130,34 0 1 0 70,78 Z", _tint(fill.base, 0.2)),
            *(_ell(200 + dx, 78 + dy, 8, 4, INK, 1)
              for dx, dy in ((-78, 0), (-40, -13), (0, -18), (40, -13), (78, 0), (40, 13), (0, 18), (-40, 13), (0, 0))),
        ]  # fmt: skip
    return _label(out, label)


def _sun(cx: float, cy: float, r: float) -> list[str]:
    """The sun printed on a sun cream bottle: a disc and eight short rays."""
    rays = " ".join(
        f"M{cx + 1.35 * r * dx:.1f},{cy + 1.35 * r * dy:.1f} L{cx + 1.8 * r * dx:.1f},{cy + 1.8 * r * dy:.1f}"
        for dx, dy in (
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (0.7, 0.7),
            (-0.7, 0.7),
            (0.7, -0.7),
            (-0.7, -0.7),
        )
    )
    return [_ell(cx, cy, r, r, "#f4c542", 2.6), _line(rays, 2.6)]


def sun_cream(paint: str, fill: Fill, label: str | None, form: str = "tube") -> list[str]:
    """A sun cream: a squat ``tube`` (a squeeze bottle under a wide flip cap), a ``pump`` bottle or
    a ``spray`` bottle under a trigger head, each with a sun printed on its front."""
    kind = form.lower()
    if kind == "pump":
        out = [*_pump(184, 110), *_quarter(paint, fill, 88, 264, 46, 110, 358), *_sun(176, 232, 40)]
    elif kind == "spray":
        trigger = (
            "M120,64 Q120,32 152,32 L286,32 L286,72 L236,72 L232,100 L140,100 L136,72 L120,72 Z"
        )
        out = [
            *_lit_path(
                "M236,70 L262,70 Q250,96 260,124 L244,126 Q228,100 236,70 Z", _shade(CAP, 0.2)
            ),
            *_lit_path(trigger, CAP, 3, "hh-tube"),
            *_lit_path(_box(286, 40, 304, 64, 2), STEEL),
            *_lit_path(_box(132, 94, 240, 124, 5), STEEL),
            *_quarter(paint, fill, 82, 268, 50, 120, 358, 44),
            *_sun(175, 244, 40),
        ]
    else:
        out = [
            *_lit_path(_box(116, 32, 254, 102, 14), CAP),
            _line("M116,76 L254,76", 2, stroke=STEEL),
            *_quarter(paint, fill, 78, 276, 50, 98, 358, 46),
            *_sun(177, 232, 44),
        ]
    return _label([_LIT_DEFS, _shadow(200, 354, 135), *out], label)


#: The rows a tray of false nails is set out in.
NAIL_ROWS = 3


def false_nails(
    paint: str,
    fill: Fill,
    label: str | None,
    tip: str = "almond",
    units_per_pack: str = "24",
) -> list[str]:
    """A tray of the pack's ``units_per_pack`` press-on nails in three rows, widest to narrowest,
    each drawn to its ``tip``: ``almond``, ``coffin``, ``square``, ``stiletto`` or ``oval``."""
    outlines = {
        "almond": "M-22,60 L-22,-10 Q-20,-46 0,-66 Q20,-46 22,-10 L22,60 Q0,74 -22,60 Z",
        "coffin": "M-22,60 L-26,-10 L-14,-62 L14,-62 L26,-10 L22,60 Q0,74 -22,60 Z",
        "square": "M-24,60 L-24,-40 L24,-40 L24,60 Q0,74 -24,60 Z",
        "stiletto": "M-20,60 L-22,0 Q-14,-50 0,-84 Q14,-50 22,0 L20,60 Q0,74 -20,60 Z",
        "oval": "M-24,60 L-24,-14 Q-24,-46 0,-46 Q24,-46 24,-14 L24,60 Q0,74 -24,60 Z",
    }
    outline = outlines[tip.lower()]
    out = [
        _GLOSS_DEFS,
        _shadow(200, 356, 146),
        *_lit_path(_box(56, 50, 344, 354, 16), TRAY),
        *_lit_path(_box(56, 50, 344, 86, 14), _tint(fill.base, 0.35), LW_DETAIL, "hh-tube"),
        _rect(172, 62, 56, 12, "#ffffff", 6, LW_DETAIL),
    ]
    count = int(units_per_pack)
    across = -(-count // NAIL_ROWS)
    pitch = 268 / across
    for row in range(NAIL_ROWS):
        y = 138 + row * 87
        out.append(_path(_box(64, y - 45, 336, y + 38, 10), WELL, LW_DETAIL))
        for i in range(min(across, count - row * across)):
            x = 66 + pitch * (i + 0.5)
            wide = min(0.62, 0.86 * pitch / 48) * (1.08 - 0.3 * i / across)
            out.append(
                f'<g class="nail" transform="translate({x:.1f},{y}) scale({wide:.3f} 0.5)">'
                f'<path transform="translate(5 8)" d="{outline}" fill="#2b3040" fill-opacity=".3" stroke="none"/>'
                f"{_path(outline, paint, LW)}{_lit(outline, 'nail-gloss')}"
                f"{_highlight('M-9,-22 Q-11,10 -9,40', 5, 0.75)}</g>"
            )
    return _label(out, label)


SHAPES = {
    "false_nails": false_nails, "mascara": mascara, "primer": primer, "setting_spray": setting_spray, "serum": serum,
    "face_mask": face_mask, "eye_patches": eye_patches, "body_mist": body_mist,
    "aftershave": aftershave, "talc": talc, "sun_cream": sun_cream,
}  # fmt: skip
register(SHAPES)
