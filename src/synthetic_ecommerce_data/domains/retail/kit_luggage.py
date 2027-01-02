"""Luggage and travel shapes for the retail drawing kit (gen#209, redrawn by gen#1198).

Each luggage type has its own drawing, so a shopper tells a hard suitcase from a soft one, a
holdall from a weekend bag, and a packing cube from a passport holder at thumbnail size. Each is
drawn close up in the record's fill and lit as :mod:`bag_light` lights a bag: from the left,
shaded to the right and along the bottom, standing on a ground shadow, so it fills at least half
of the product area (gen#1198). A drawing never prints a size beyond what it shows: a style's
sizes share one image per colorway, and the ``size`` param only sets the height of the case.

==================  ===============================================  =====================
shape               draws                                            params
==================  ===============================================  =====================
suitcase            a tall upright case with its right side showing, size, shell, wheels
                    a telescopic handle; hard with vertical ribs
                    (one ``class="rib"`` each) or soft with a
                    zipped front pocket; four spinner wheels or two
cabin_case          a small case; ``carry-on`` with a front flap and  kind, wheels, shell
                    a handle, ``under-seat`` a squat case with a
                    grab handle; wheels or feet
holdall             a soft barrel bag, two handles, a shoulder       wheels, strap
                    strap, an optional wheel pair
weekend_bag         a rounded duffel with two top handles and a zip;  compartments, sleeve
                    one ``class="pocket"`` end pocket per compartment
luggage_set         two or three nested cases, one in front of the   pieces
                    other, one ``class="piece"`` group each
travel_organizer    a stack of packing cubes (``class="cube"`` each), kind, cubes
                    a passport holder with a window, a toiletry roll
                    or an adapter case with plug pins
neck_pillow         a U shaped pillow with a snap strap, with or      hood
                    without a hood
==================  ===============================================  =====================

Every param is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import (
    HARDWARE,
    _band,
    _circle,
    _ell,
    _group,
    _n,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

#: A case's top edge by size; every case stands on the same floor (:data:`FLOOR`).
CASE_TOP = {"large": 58, "medium": 64, "cabin": 72}
#: Where a case's body ends, above its wheels, and the shadow it stands on.
FLOOR = 334
GROUND = 356
WHEEL = "#2f2f34"
METAL = "#b8bcc2"


def _rounded(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    return f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"


def _side(x1: float, top: float, bottom: float, depth: float, paint: str) -> list[str]:
    """The case's right side, seen past its front edge ``x1``: darker, as the light is on the left."""
    d = f"M{x1 - 20:g},{top:g} L{x1 + depth - 14:g},{top + 10:g} Q{x1 + depth:g},{top + 12:g} {x1 + depth:g},{top + 30:g} L{x1 + depth:g},{bottom - 22:g} Q{x1 + depth:g},{bottom - 8:g} {x1 + depth - 14:g},{bottom - 6:g} L{x1 - 20:g},{bottom:g} Z"
    return [_path(d, paint, 3.4), _dim(d, 0.3)]


def _trolley(mid: float, top: float, half: float, rise: float) -> list[str]:
    """A telescopic handle drawn out ``rise`` above the case: two metal bars and a grip."""
    out = []
    for x in (mid - half, mid + half):
        out += [_rect(x - 5, top - rise, 10, rise + 4, METAL, 2, 1.8),
                _highlight(f"M{x - 2:g},{top - rise + 4:g} L{x - 2:g},{top - 2:g}", 1.6, 0.8)]  # fmt: skip
    return [*out, _rect(mid - half - 16, top - rise - 16, 2 * half + 32, 20, WHEEL, 9, 2.2),
            _highlight(f"M{mid - half - 6:g},{top - rise - 11:g} L{mid + half + 6:g},{top - rise - 11:g}", 2.2, 0.5)]  # fmt: skip


def _carry(mid: float, top: float, half: float) -> list[str]:
    """A padded carry handle on the case's top edge."""
    return [_rect(mid - half - 10, top - 8, 20, 14, WHEEL, 4, 1.8), _rect(mid + half - 10, top - 8, 20, 14, WHEEL, 4, 1.8),
            _rect(mid - half, top - 22, 2 * half, 16, WHEEL, 8, 2), _highlight(f"M{mid - half + 8:g},{top - 17:g} L{mid + half - 8:g},{top - 17:g}", 2, 0.45)]  # fmt: skip


def _wheel(x: float, y: float, r: float) -> list[str]:
    return [
        _circle(x, y, r, WHEEL, 2),
        _circle(x, y, r * 0.4, METAL, 1.2),
        _highlight(
            f"M{x - r * 0.6:.1f},{y - r * 0.5:.1f} Q{x - r * 0.2:.1f},{y - r * 0.8:.1f} {x + r * 0.2:.1f},{y - r * 0.7:.1f}",
            1.6,
            0.5,
        ),
    ]


def _wheels(x0: float, x1: float, y: float, kind: str) -> list[str]:
    """Four spinner wheels (``4``: a twin wheel under each corner) or two larger wheels (``2``)
    under a case whose body ends at ``y``."""
    if kind == "2":
        return [*_wheel(x0 + 28, y + 6, 15), *_wheel(x1 - 28, y + 6, 15)]
    out = []
    for x in (x0 + 30, x1 - 30):
        out += [
            _rect(x - 16, y - 8, 32, 14, WHEEL, 4, 1.8),
            *_wheel(x - 8, y + 10, 9),
            *_wheel(x + 8, y + 10, 9),
        ]
    return out


def _feet(x0: float, x1: float, y: float) -> list[str]:
    return [
        _rect(x0 + 16, y - 6, 30, 16, WHEEL, 4, 1.8),
        _rect(x1 - 46, y - 6, 30, 16, WHEEL, 4, 1.8),
    ]


def _case(
    paint: str, fill: Fill, x0: float, x1: float, top: float, bottom: float, hard: bool
) -> list[str]:
    """A rounded case front between the x and y bounds, ribbed when hard, pocketed when soft."""
    ink = _shade(fill.base, 0.45)
    out = light.body(_rounded(x0, top, x1, bottom, 22), paint)
    if hard:
        step = (x1 - x0) / 5
        for i in range(1, 5):
            x = x0 + step * i
            out.append(_group("rib", [_line(f"M{x:g},{top + 16:g} L{x:g},{bottom - 16:g}", 5, ' stroke-opacity=".4"', _shade(fill.base, 0.4)),
                                      _highlight(f"M{x + 4:g},{top + 18:g} L{x + 4:g},{bottom - 18:g}", 2.4, 0.4)]))  # fmt: skip
        out += [_rect(x0 + 8, top + 8, 22, 22, METAL, 6, 1.6), _rect(x1 - 30, top + 8, 22, 22, METAL, 6, 1.6),
                _rect(x0 + 8, bottom - 30, 22, 22, METAL, 6, 1.6), _rect(x1 - 30, bottom - 30, 22, 22, METAL, 6, 1.6)]  # fmt: skip
    else:
        py = top + (bottom - top) * 0.4
        out += [light.stitch(_rounded(x0 + 10, top + 10, x1 - 10, bottom - 10, 16), ink),
                *light.panel(_rounded(x0 + 16, py, x1 - 16, bottom - 16, 14), _tint(paint, 0.06) if paint.startswith("#") else paint),
                *light.zipper(x0 + 28, x1 - 28, py + 18)]  # fmt: skip
    return out


def _label(out: list[str], label: str | None) -> list[str]:
    if label:
        out += _panel(150, 360, 100, 28, label, 16)
    return out


def suitcase(
    paint: str,
    fill: Fill,
    label: str | None,
    size: str = "medium",
    shell: str = "hard",
    wheels: str = "4",
) -> list[str]:
    """An upright suitcase, its right side showing: ``size`` (cabin, medium, large) sets its
    height, ``shell`` is hard (vertical ribs) or soft (a zipped front pocket), ``wheels`` is ``4``
    (twin spinner wheels) or ``2``."""
    top = CASE_TOP.get(size.lower(), CASE_TOP["medium"])
    x0, x1 = 84, 296
    mid = (x0 + x1) / 2
    out = [light.ground(GROUND, 140), *_trolley(mid, top, 40, 26), *_wheels(x0, x1 + 20, FLOOR, wheels),
           *_side(x1, top, FLOOR, 30, _shade(paint, 0.1) if paint.startswith("#") else paint),
           *_case(paint, fill, x0, x1, top, FLOOR, shell.lower() != "soft"), *_carry(mid, top, 30)]  # fmt: skip
    return _label(out, label)


def cabin_case(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "carry-on",
    wheels: str = "yes",
    shell: str = "soft",
) -> list[str]:
    """A cabin case: ``carry-on`` (an upright case with a front flap and a telescopic handle) or
    ``under-seat`` (a squat case with a grab handle); ``wheels`` is ``yes`` (spinner wheels) or
    ``no`` (feet); ``shell`` is ``hard`` (ribs) or ``soft``."""
    under = kind.lower() == "under-seat"
    top, (x0, x1) = (120, (40, 330)) if under else (70, (90, 290))
    mid = (x0 + x1) / 2
    side = _shade(paint, 0.1) if paint.startswith("#") else paint
    out = [light.ground(GROUND, 150)]
    out += _carry(mid, top, 46) if under else _trolley(mid, top, 34, 26)
    out += (
        _wheels(x0, x1 + 20, FLOOR, "4") if wheels.lower() == "yes" else _feet(x0, x1 + 20, FLOOR)
    )
    out += [
        *_side(x1, top, FLOOR, 30, side),
        *_case(paint, fill, x0, x1, top, FLOOR, shell.lower() == "hard"),
    ]
    fy = top + (FLOOR - top) * (0.34 if under else 0.3)
    out += [
        *light.panel(_rounded(x0 + 10, top + 10, x1 - 10, fy, 14), paint, 5),
        _rect(mid - 11, fy - 12, 22, 18, HARDWARE, 4, 1.6),
    ]
    if not under:
        out += _carry(mid, top, 26)
    return _label(out, label)


def holdall(
    paint: str, fill: Fill, label: str | None, wheels: str = "no", strap: str = "yes"
) -> list[str]:
    """A soft barrel holdall with two wrapped handles and an end panel at each side; ``strap`` draws
    the shoulder strap and ``wheels`` ``yes`` a wheel pair under its ends."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    out = [light.ground(GROUND, 168)]
    if strap.lower() == "yes":
        out += _band("M52,180 C52,40 348,40 348,180", dark, 12)
    out += _band("M140,150 C140,74 260,74 260,150", dark, 14)
    out += [_rect(176, 80, 48, 22, dark, 8, 2), _highlight("M184,86 L216,86", 2, 0.45)]
    if wheels.lower() == "yes":
        out += [*_wheel(78, 334, 16), *_wheel(322, 334, 16)]
    body = "M64,144 L336,144 Q372,144 372,184 L372,300 Q372,336 336,336 L64,336 Q28,336 28,300 L28,184 Q28,144 64,144 Z"
    end = _tint(paint, 0.04) if paint.startswith("#") else paint
    out += [*light.body(body, paint),
            *light.panel("M28,184 Q28,144 64,144 L74,144 Q60,240 74,336 L64,336 Q28,336 28,300 Z", end, 0),
            *light.panel("M372,184 Q372,144 336,144 L326,144 Q340,240 326,336 L336,336 Q372,336 372,300 Z", end, 0),
            *light.zipper(86, 314, 164),
            *light.panel(_rounded(104, 220, 296, 316, 12), paint),
            *light.zipper(118, 282, 238)]  # fmt: skip
    for x in (140, 260):
        out += [
            _rect(x - 14, 136, 28, 40, dark, 4, 2),
            light.stitch(f"M{x - 8},{142} L{x - 8},{170} L{x + 8},{170} L{x + 8},{142}", ink),
        ]
    if strap.lower() == "yes":
        out += [*light.anchor(52, 176, dark), *light.anchor(348, 176, dark)]
    return _label(out, label)


def weekend_bag(
    paint: str, fill: Fill, label: str | None, compartments: str = "1", sleeve: str = "no"
) -> list[str]:
    """A rounded duffel: two top handles, a zip, leather corner patches, one end pocket per
    compartment beyond the first (``compartments``, at most 3) and a trolley sleeve strap across
    the back when ``sleeve`` is ``yes``."""
    n = min(max(_n(compartments, 1), 1), 3)
    dark = _shade(fill.base, 0.35)
    out = [light.ground(GROUND, 170), *_band("M126,150 C126,46 274,46 274,150", dark, 14),
           *light.body("M30,214 Q30,128 120,128 L280,128 Q370,128 370,214 L370,300 Q370,340 330,340 L70,340 Q30,340 30,300 Z", paint),
           *light.zipper(66, 334, 150)]  # fmt: skip
    for x in (126, 274):
        out += [
            _path(f"M{x - 16},136 L{x + 16},136 L{x + 16},176 L{x},186 L{x - 16},176 Z", dark, 2.2),
            _circle(x, 168, 5, HARDWARE, 1.4),
        ]
    out += [
        _path("M30,292 L30,300 Q30,340 70,340 L92,340 Q60,320 58,284 Z", dark, 2.2),
        _path("M370,292 L370,300 Q370,340 330,340 L308,340 Q340,320 342,284 Z", dark, 2.2),
    ]
    if sleeve.lower() == "yes":
        out += [
            _rect(
                96,
                226,
                208,
                26,
                _tint(fill.base, 0.2) if fill.base.startswith("#") else dark,
                4,
                2.4,
            ),
            _highlight("M104,232 L296,232", 2, 0.4),
        ]
    pocket = _tint(paint, 0.08) if paint.startswith("#") else paint
    for i in range(n - 1):
        x = 52 + i * 52
        out.append(
            _group(
                "pocket",
                [
                    *light.panel(_rounded(x, 264, x + 44, 322, 8), pocket, 4),
                    _rect(x + 14, 272, 16, 10, HARDWARE, 3, 1.2),
                ],
            )
        )
    out.append(
        _group(
            "pocket",
            [
                *light.panel(_rounded(276, 264, 344, 322, 8), pocket, 4),
                _rect(300, 272, 20, 10, HARDWARE, 3, 1.2),
            ],
        )
    )
    return _label(out, label)


def luggage_set(paint: str, fill: Fill, label: str | None, pieces: str = "3") -> list[str]:
    """Two or three cases of falling height, each standing a little in front of the one behind it,
    one ``class="piece"`` group each."""
    n = 2 if _n(pieces, 3) <= 2 else 3
    plan = (
        ((30, 186, 52), (196, 352, 124))
        if n == 2
        else ((28, 158, 52), (138, 262, 110), (240, 356, 168))
    )
    shades = (0.0, 0.1, 0.2)
    out = [light.ground(GROUND, 176)]
    for i, (x0, x1, top) in enumerate(plan):
        tone = _tint(fill.base, shades[i]) if paint == fill.base else paint
        mid = (x0 + x1) / 2
        out.append(_group("piece", [
            *_trolley(mid, top, 24, 0), *_wheels(x0, x1, FLOOR, "4"),
            *_case(tone, fill, x0, x1, top, FLOOR, True),
        ]))  # fmt: skip
    return _label(out, label)


def _cube(paint: str, fill: Fill, x0: float, x1: float, y0: float, y1: float) -> list[str]:
    """One packing cube: a zipped lid with a mesh window and a grab tab."""
    mesh = f"M{x0 + 26:g},{y0 + 22:g} L{x1 - 26:g},{y0 + 22:g} L{x1 - 26:g},{y1 - 18:g} L{x0 + 26:g},{y1 - 18:g} Z"
    out = [
        *light.body(_rounded(x0, y0, x1, y1, 14), paint),
        _path(mesh, "#e8eaec", 2, ' fill-opacity=".55"'),
    ]
    out += [
        _line(f"M{x:g},{y0 + 22:g} L{x:g},{y1 - 18:g}", 1, ' stroke-opacity=".35"')
        for x in range(int(x0) + 38, int(x1) - 26, 12)
    ]
    return [
        *out,
        *light.zipper(x0 + 14, x1 - 14, y0 + 12),
        _rect(x0 - 6, (y0 + y1) / 2 - 8, 14, 16, _shade(fill.base, 0.3), 3, 1.6),
    ]


def travel_organizer(
    paint: str, fill: Fill, label: str | None, kind: str = "packing cubes", cubes: str = "3"
) -> list[str]:
    """A travel organizer: ``packing cubes`` (a stack of ``cubes``, ``class="cube"`` each),
    ``passport holder`` (a window and a crest), ``toiletry roll`` (a rolled bag with two straps)
    or ``adapter case`` (a zip case with plug pins in its mesh window)."""
    k = kind.lower()
    ink = _shade(fill.base, 0.45)
    out: list[str] = []
    if k == "passport holder":
        out += [light.ground(GROUND, 116),
                *light.body(_rounded(92, 36, 308, 348, 18), paint), light.stitch(_rounded(104, 48, 296, 336, 12), ink),
                _rect(128, 76, 144, 84, "#eef3f6", 8, 2), _highlight("M138,90 L182,90", 3, 0.8),
                _circle(200, 236, 34, "none", 2.4), _line("M200,206 L200,266 M170,236 L230,236 M178,216 Q200,236 222,216 M178,256 Q200,236 222,256", 1.8),
                _rect(286, 150, 24, 90, _shade(fill.base, 0.3), 6, 2)]  # fmt: skip
    elif k == "toiletry roll":
        cap = _tint(paint, 0.1) if paint.startswith("#") else paint
        out += [light.ground(GROUND, 170),
                *light.body("M60,96 L340,96 Q364,96 364,208 Q364,320 340,320 L60,320 Q36,320 36,208 Q36,96 60,96 Z", paint),
                _ell(334, 208, 30, 112, cap, 3.4), _ell(334, 208, 16, 70, _shade(fill.base, 0.2), 2), _lit("M314,120 Q322,104 334,98 L334,150 Z", 0.2)]  # fmt: skip
        for x in (130, 250):
            out += [
                *_band(f"M{x},94 L{x},322", "#d9d2c0", 16),
                _rect(x - 14, 196, 28, 24, HARDWARE, 4, 1.8),
            ]
        out += [_highlight("M60,116 L300,116", 4, 0.35)]
    elif k == "adapter case":
        out += [light.ground(GROUND, 168),
                *light.body(_rounded(36, 92, 364, 340, 40), paint), light.stitch(_rounded(48, 104, 352, 328, 32), ink),
                *light.zipper(60, 340, 120), _path(_rounded(76, 150, 324, 312, 16), "#e8eaec", 2, ' fill-opacity=".5"')]  # fmt: skip
        for x in (130, 200, 270):
            out += [
                _rect(x - 22, 210, 44, 56, "#f4f4f2", 8, 2),
                _rect(x - 12, 176, 8, 36, METAL, 2, 1.4),
                _rect(x + 4, 176, 8, 36, METAL, 2, 1.4),
            ]
    else:
        n = min(max(_n(cubes, 3), 1), 3)
        span = (340 - 44) / n
        for i in range(n):
            y0 = 44 + span * i
            inset = (n - 1 - i) * 10
            tone = _tint(fill.base, 0.06 * (n - 1 - i)) if paint == fill.base else paint
            out.append(
                _group("cube", _cube(tone, fill, 32 + inset, 368 - inset, y0, y0 + span - 4))
            )
        out.insert(0, light.ground(GROUND, 170))
    return _label(out, label)


def neck_pillow(paint: str, fill: Fill, label: str | None, hood: str = "no") -> list[str]:
    """A U shaped travel pillow open at the front, its ends held by a snap strap; ``hood`` ``yes``
    adds a hood behind the head."""
    ink = _shade(fill.base, 0.45)
    out = [light.ground(GROUND, 150)]
    if hood.lower() == "yes":
        back = _shade(paint, 0.12) if paint.startswith("#") else paint
        out += [_path("M74,200 Q60,22 200,20 Q340,22 326,200 Z", back, 3.4), _dim("M74,200 Q60,22 200,20 Q340,22 326,200 Z", 0.12),
                _highlight("M100,140 Q110,52 200,44", 4, 0.3)]  # fmt: skip
    body = "M36,170 Q36,64 200,64 Q364,64 364,170 L364,270 Q364,350 290,350 Q236,350 236,292 L236,206 Q236,180 200,180 Q164,180 164,206 L164,292 Q164,350 110,350 Q36,350 36,270 Z"
    out += [*light.body(body, paint), light.stitch("M60,170 Q66,92 200,90 Q334,92 340,170", ink),
            light.stitch("M100,330 Q60,310 60,250 M300,330 Q340,310 340,250", ink),
            *_band("M150,300 L250,300", _shade(fill.base, 0.3), 18), _circle(200, 300, 8, HARDWARE, 1.6)]  # fmt: skip
    return _label(out, label)


SHAPES = {
    "suitcase": suitcase, "cabin_case": cabin_case, "holdall": holdall, "weekend_bag": weekend_bag,
    "luggage_set": luggage_set, "travel_organizer": travel_organizer, "neck_pillow": neck_pillow,
}  # fmt: skip
register(SHAPES)
