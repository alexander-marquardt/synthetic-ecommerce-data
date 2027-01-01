"""Home accessories and decor shapes for the retail drawing kit (gen#217).

Each type of the specs of gen#217 (``type_specs/clock.py`` and the rest) has its own drawing in the kit's house style (the clock, stems, trinket tray and door stop lit by :mod:`kit_toy_light`, gen#1205): outlines in the
kit's ink, the record's fill (color and pattern) on the product's main surface.

===============  ==========================================  ==========================
shape            draws                                       params
===============  ==========================================  ==========================
clock            a round wall clock, an arched mantel clock  type (wall, mantel, alarm)
                 or a twin-bell alarm clock
ornament         a vase, a bird figure or a glass orb        form (vase, bird, orb)
                 on a stand
stems            a bunch of artificial stems: eucalyptus,    flower (eucalyptus, peony,
                 peony, rose or pampas, loose or in a vase   rose, pampas), holder (loose,
                                                             vase)
trinket_tray     a round or a rectangular tray with a rim    outline (round, rectangular)
wallpaper        a roll with its paper unrolled              finish (matt, metallic)
diary            a closed diary with a ribbon marker,        band (no, yes)
                 with or without an elastic band
door_stop        a wedge, or a weighted stop with a handle   kind (wedge, weighted)
===============  ==========================================  ==========================

A drawing never prints a size, a year or a diameter: a style's SKUs share one image per colorway.
Every param is a
string with a default, so each shape also draws bare. The foliage, a ribbon or a sheet's reverse
is never the product's color; the fill paints the main surface only.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)

LEAF = "#5f8a4e"
LEAF_DARK = "#44683a"
STEM = "#4e6e3f"
METAL = "#8d949c"
PAPER = "#fbfaf6"
#: Marks around a clock face: one per hour.
HOURS = 12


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


# --------------------------------------------------------------------------
# Clocks
# --------------------------------------------------------------------------


def _dial(cx: float, cy: float, r: float) -> list[str]:
    """A clock face: paper, hour marks, two hands and a pin (the same time on every clock)."""
    out = [_ell(cx, cy, r, r, PAPER, 2.4)]
    for h in range(HOURS):
        a = math.radians(h * 30)
        inner = r * (0.78 if h % 3 == 0 else 0.86)
        out.append(
            _line(
                f"M{cx + inner * math.sin(a):.1f},{cy - inner * math.cos(a):.1f} L{cx + r * 0.94 * math.sin(a):.1f},{cy - r * 0.94 * math.cos(a):.1f}",
                2.4,
            )
        )
    out += [
        _line(f"M{cx},{cy} L{cx - r * 0.3:.1f},{cy - r * 0.42:.1f}", 4.4),
        _line(f"M{cx},{cy} L{cx + r * 0.48:.1f},{cy - r * 0.2:.1f}", 3.0),
        _ell(cx, cy, 5, 5, INK, 1),
    ]
    return out


def clock(paint: str, fill: Fill, label: str | None, type: str = "wall") -> list[str]:  # noqa: A002
    """A clock: ``wall`` (a round frame), ``mantel`` (an arched case on a plinth) or ``alarm`` (twin
    bells on feet). The light falls on the case from the upper left (:mod:`kit_toy_light`)."""
    dark = _shade(fill.base, 0.3)
    kind = type.lower()
    if kind == "mantel":
        case = "M62,334 L62,196 Q62,58 200,58 Q338,58 338,196 L338,334 Z"
        out = [
            light.LIGHT,
            _path("M44,332 L356,332 L356,358 L44,358 Z", dark),
            _path(case, paint),
            light.wash(case, "sheen"),
            *_dial(200, 198, 98),
            _line("M150,312 L250,312", 2.4),
            _highlight("M86,196 Q88,124 148,86", 5, 0.5),
        ]
    elif kind == "alarm":
        out = [
            light.LIGHT,
            _line("M112,320 L86,360 M288,320 L314,360", 9),
            *light.ball(118, 98, 50, dark),
            *light.ball(282, 98, 50, dark),
            _line("M200,72 L200,52 M180,52 L220,52", 6),
            _ell(200, 214, 146, 146, paint),
            light.wash_ell(200, 214, 146, 146, "ball"),
            *_dial(200, 214, 108),
            _highlight("M84,178 Q94,120 142,96", 5, 0.5),
        ]
    else:
        out = [
            light.LIGHT,
            _ell(200, 196, 164, 164, paint),
            light.wash_ell(200, 196, 164, 164, "ball"),
            _ell(200, 196, 140, 140, dark, 2.4),
            *_dial(200, 196, 130),
            _highlight("M74,142 Q92,84 150,58", 5, 0.5),
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Ornaments
# --------------------------------------------------------------------------


def ornament(paint: str, fill: Fill, label: str | None, form: str = "vase") -> list[str]:
    """A decorative object: a ``vase``, a ``bird`` figure or a glass ``orb`` on a stand."""
    dark = _shade(fill.base, 0.3)
    kind = form.lower()
    if kind == "bird":
        out = [
            _path(
                "M70,300 Q70,200 150,190 Q150,120 210,120 Q250,120 262,150 L330,164 L262,178 Q250,250 300,290 L330,330 L236,330 Q200,330 190,300 Z",
                paint,
            ),
            _ell(222, 142, 5, 5, INK, 1),
            _path("M120,226 Q166,206 196,262 Q150,286 112,262 Z", dark, 2.4),
            _line("M150,330 L150,358 M210,330 L210,358 M140,358 L162,358 M200,358 L224,358", 4),
            _highlight("M96,262 Q94,226 126,206", 4, 0.5),
        ]
    elif kind == "orb":
        out = [
            _path("M150,350 L250,350 L238,318 L162,318 Z", dark),
            _ell(200, 196, 112, 112, paint),
            _ell(200, 196, 84, 84, "none", 1.6),
            _highlight("M122,150 Q140,100 196,90", 6, 0.6),
            _highlight("M262,250 Q244,284 210,294", 4, 0.35),
        ]
    else:
        out = [
            _path(
                "M170,56 L230,56 L226,100 Q320,150 316,244 Q312,340 250,350 L150,350 Q88,340 84,244 Q80,150 174,100 Z",
                paint,
            ),
            _ell(200, 56, 30, 8, dark, 2.4),
            _line("M110,190 Q200,222 290,190", 2, ' stroke-opacity=".5"'),
            _highlight("M112,236 Q108,186 138,150", 5, 0.5),
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Artificial flowers and stems
# --------------------------------------------------------------------------


def _leaves(x: float, y: float, n: int, dy: float, size: float) -> list[str]:
    out: list[str] = []
    for i in range(n):
        side = -1 if i % 2 else 1
        yy = y + i * dy
        out.append(
            _path(
                f"M{x},{yy} Q{x + side * size:.1f},{yy - size * 0.6:.1f} {x + side * size * 1.5:.1f},{yy - size * 0.1:.1f} Q{x + side * size * 0.8:.1f},{yy + size * 0.5:.1f} {x},{yy} Z",
                LEAF,
                2,
            )
        )
    return out


def _bloom(kind: str, cx: float, cy: float, r: float, paint: str, dark: str) -> list[str]:
    if kind == "peony":
        return [
            _ell(cx, cy, r, r * 0.92, paint),
            _ell(cx, cy + 4, r * 0.74, r * 0.66, paint, 2),
            _ell(cx, cy + 6, r * 0.46, r * 0.4, dark, 2),
            _line(
                f"M{cx - r * 0.5:.1f},{cy - r * 0.2:.1f} Q{cx:.1f},{cy - r * 0.6:.1f} {cx + r * 0.5:.1f},{cy - r * 0.2:.1f}",
                1.8,
            ),
        ]
    return [
        _path(
            f"M{cx - r:.1f},{cy - r * 0.2:.1f} Q{cx - r:.1f},{cy - r * 1.1:.1f} {cx:.1f},{cy - r:.1f} Q{cx + r:.1f},{cy - r * 1.1:.1f} {cx + r:.1f},{cy - r * 0.2:.1f} Q{cx + r:.1f},{cy + r * 0.9:.1f} {cx:.1f},{cy + r:.1f} Q{cx - r:.1f},{cy + r * 0.9:.1f} {cx - r:.1f},{cy - r * 0.2:.1f} Z",
            paint,
        ),
        _path(
            f"M{cx - r * 0.5:.1f},{cy:.1f} Q{cx - r * 0.5:.1f},{cy - r * 0.6:.1f} {cx:.1f},{cy - r * 0.5:.1f} Q{cx + r * 0.5:.1f},{cy - r * 0.6:.1f} {cx + r * 0.5:.1f},{cy:.1f} Q{cx + r * 0.4:.1f},{cy + r * 0.5:.1f} {cx:.1f},{cy + r * 0.45:.1f} Z",
            dark,
            2,
        ),
        _line(
            f"M{cx - r * 0.2:.1f},{cy - r * 0.1:.1f} Q{cx:.1f},{cy + r * 0.2:.1f} {cx + r * 0.25:.1f},{cy - r * 0.05:.1f}",
            1.8,
        ),
    ]


#: Where the stems of a bunch meet: at the tie of a loose bunch, in the mouth of a vase.
TIE = (200.0, 300.0)
#: The stems of each flower, back ones first: the angle each leans from upright, in degrees, and
#: the length from the tie to the middle of its bloom or to the tip of its plume or its leaves.
SPRAYS: dict[str, tuple[tuple[float, float], ...]] = {
    "bloom": (
        (-52, 176),
        (52, 176),
        (-26, 222),
        (26, 222),
        (0, 242),
        (-34, 118),
        (34, 118),
        (0, 146),
    ),
    "pampas": ((-54, 212), (54, 212), (-19, 268), (19, 268), (-37, 244), (37, 244), (0, 272)),
    "eucalyptus": (
        (-60, 196),
        (60, 196),
        (-40, 232),
        (40, 232),
        (-20, 254),
        (20, 254),
        (0, 268),
    ),
}


def _along(lean: float, r: float, side: float = 0) -> tuple[float, float]:
    """The point ``r`` up a stem that leans ``lean`` degrees from :data:`TIE`, ``side`` to its right."""
    a = math.radians(lean)
    ux, uy = math.sin(a), -math.cos(a)
    return TIE[0] + ux * r - uy * side, TIE[1] + uy * r + ux * side


def _stem(lean: float, length: float, loose: bool) -> str:
    """One stem from its head down to the tie, and past it to a splayed foot when ``loose``."""
    (x, y), (fx, fy) = _along(lean, length), _along(lean * 0.5, -62 if loose else -20)
    d = f"M{x:.1f},{y:.1f} L{TIE[0]:.1f},{TIE[1]:.1f} L{fx:.1f},{fy:.1f}"
    return (
        f'<path class="stem" d="{d}" fill="none" stroke="{INK}" stroke-width="8"/>'
        f'<path d="{d}" fill="none" stroke="{STEM}" stroke-width="5"/>'
    )


def _leaf(lean: float, r: float, side: int, size: float, paint: str) -> str:
    """A pointed leaf growing from a stem ``r`` up it, to its left (-1) or its right (1)."""
    x, y = _along(lean, r)
    tx, ty = _along(lean, r + size * 0.5, side * size)
    ax, ay = _along(lean, r + size * 0.75, side * size * 0.3)
    bx, by = _along(lean, r - size * 0.1, side * size * 0.7)
    return _path(
        f"M{x:.1f},{y:.1f} Q{ax:.1f},{ay:.1f} {tx:.1f},{ty:.1f} Q{bx:.1f},{by:.1f} {x:.1f},{y:.1f} Z",
        paint,
        2,
    )


def _plume(lean: float, tip: float, paint: str, dark: str) -> list[str]:
    """A pampas plume round the top of a stem: a soft brush with no hard outline, edged with a
    fringe of fine hairs and streaked with them along its length."""
    steps, long, wide = 22, 196.0, 42.0
    rows = []
    for i in range(1, steps):
        t = i / steps
        rows.append((tip - long + long * t, wide * math.sin(math.pi * t**1.2) ** 0.55))
    left = [_along(lean, r, -half) for r, half in rows]
    right = [_along(lean, r, half) for r, half in reversed(rows)]
    ring = [_along(lean, tip - long), *left, _along(lean, tip), *right]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + " Z"
    hairs = []
    for r, half in rows:
        for share in (-1, -0.62, -0.25, 0.25, 0.62, 1):
            (x, y), (mx, my) = (
                _along(lean, r, half * share),
                _along(lean, r + 12, half * share * 1.08),
            )
            ex, ey = _along(lean, r + 20, half * share + 7 * share)
            hairs.append(f"M{x:.1f},{y:.1f} Q{mx:.1f},{my:.1f} {ex:.1f},{ey:.1f}")
    fringe = f'fill="none" stroke="{dark}" stroke-width="1.5" stroke-linecap="round"'
    return [
        f'<g class="plume"><path d="{d}" fill="{paint}" stroke="{dark}" stroke-width="1.2"/>'
        f'{light.wash(d, "ball")}<path d="{" ".join(hairs)}" {fringe} stroke-opacity=".7"/></g>'
    ]


def _sprig(lean: float, tip: float, paint: str) -> list[str]:
    """A eucalyptus stem's leaves: round ones in pairs, smaller towards the single one at its tip."""
    out = []
    for i in range(5):
        r, size = 78 + i * (tip - 100) / 4.5, 32 - i * 1.9
        for side in (-1, 1):
            x, y = _along(lean, r, side * (size + 2))
            turn = f' transform="rotate({lean + side * -22:.0f} {x:.1f} {y:.1f})"'
            out.append(
                f'<g class="leaf"{turn}>{_ell(x, y, size, size * 0.68, paint, 2)}'
                f"{light.wash_ell(x, y, size, size * 0.68, 'ball')}</g>"
            )
    x, y = _along(lean, tip)
    return [*out, _ell(x, y, 15, 20, paint, 2), light.wash_ell(x, y, 15, 20, "ball")]


def stems(
    paint: str, fill: Fill, label: str | None, flower: str = "eucalyptus", holder: str = "loose"
) -> list[str]:
    """A bunch of separate artificial stems: ``eucalyptus`` (round leaves in pairs), ``peony`` or
    ``rose`` (a bloom on each stem, over its leaves), ``pampas`` (a feathery plume on each); tied
    ``loose``, their feet splayed below the tie, or standing in a glass ``vase``."""
    dark = _shade(fill.base, 0.3)
    kind = flower.lower()
    vase = holder.lower() == "vase"
    blooms = kind in ("peony", "rose")
    sprays = SPRAYS["bloom" if blooms else kind]
    out = [light.LIGHT, *(_stem(lean, length, not vase) for lean, length in sprays)]
    if blooms:
        for lean, length in sprays[:5]:
            out += [_leaf(lean, length - 82, side, 70, LEAF) for side in (-1, 1)]
        for lean, length in sprays:
            x, y = _along(lean, length)
            r = 53 if kind == "peony" else 49
            out += [*_bloom(kind, x, y, r, paint, dark), light.wash_ell(x, y, r, r * 0.92, "ball")]
    else:
        for lean, length in sprays:
            out += (
                _plume(lean, length, paint, dark)
                if kind == "pampas"
                else _sprig(lean, length, paint)
            )
    if vase:
        glass = "M142,280 L258,280 Q252,300 276,330 Q288,364 264,364 L136,364 Q112,364 124,330 Q148,300 142,280 Z"
        out += [
            _path(glass, "#dfe8ea"),
            light.wash(glass, "tube"),
            _highlight("M150,314 Q132,336 138,352", 4, 0.6),
        ]
    else:
        out.append(_rect(180, 291, 40, 18, LEAF_DARK, 3, 2))
    return _label(out, label)


# --------------------------------------------------------------------------
# Trays
# --------------------------------------------------------------------------


def trinket_tray(paint: str, fill: Fill, label: str | None, outline: str = "round") -> list[str]:
    """A decorative tray seen from above at an angle: ``round`` or ``rectangular``, its raised rim
    lit along the top and throwing a shadow on the tray's floor."""
    dark = _shade(fill.base, 0.3)
    floor = _tint(fill.base, 0.3)
    if outline.lower() == "rectangular":
        top, inner = "M58,104 L342,104 L372,292 L28,292 Z", "M86,128 L314,128 L338,272 L62,272 Z"
        out = [
            light.LIGHT,
            _path("M28,292 L372,292 L372,322 L28,322 Z", dark, 2.4),
            _path(top, paint),
            light.wash(top, "sheen"),
            _path(inner, floor, 2.4),
            light.wash(inner, "fade"),
            _rect(150, 192, 100, 14, dark, 7, 2.4),
            _highlight("M88,116 L312,116", 4, 0.5),
        ]
    else:
        out = [
            light.LIGHT,
            _ell(200, 228, 172, 112, dark),
            _ell(200, 206, 172, 112, paint),
            light.wash_ell(200, 206, 172, 112, "sheen"),
            _ell(200, 214, 142, 88, floor, 2.4),
            light.wash_ell(200, 214, 142, 88, "fade"),
            _highlight("M72,168 Q122,110 200,100", 4, 0.5),
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Wallpaper
# --------------------------------------------------------------------------


def wallpaper(paint: str, fill: Fill, label: str | None, finish: str = "matt") -> list[str]:
    """A wallpaper roll with its paper unrolled to the right; ``metallic`` adds a sheen."""
    dark = _shade(fill.base, 0.3)
    out = [
        _path("M130,90 L338,90 L338,326 L130,326 Z", paint),
        _path("M96,70 L132,70 L132,346 L96,346 Z", paint),
        _ell(114, 70, 18, 10, _tint(fill.base, 0.25)),
        _ell(114, 346, 18, 10, paint),
        _ell(114, 70, 6, 4, dark, 1.6),
        _line("M338,90 L338,326", 4),
    ]
    if finish.lower() == "metallic":
        out += [_highlight("M160,120 L300,300", 8, 0.55), _highlight("M200,100 L322,260", 5, 0.4)]
    else:
        out += [
            _line(
                "M150,120 L320,120 M150,180 L320,180 M150,240 L320,240 M150,300 L320,300",
                1.4,
                ' stroke-opacity=".25"',
            )
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# Diaries
# --------------------------------------------------------------------------


def diary(paint: str, fill: Fill, label: str | None, band: str = "no") -> list[str]:
    """A closed diary: a hard cover, a spine, a ribbon marker; ``yes`` adds an elastic band."""
    dark = _shade(fill.base, 0.3)
    out = [
        _path("M96,48 L316,48 Q330,48 330,62 L330,338 Q330,352 316,352 L96,352 Z", paint),
        _path("M70,56 L96,48 L96,352 L70,344 Z", dark, 2.4),
        _line("M310,52 L310,348", 2, ' stroke-opacity=".45"'),
        _line("M276,352 L276,378 L286,368 L296,378 L296,352", 3, stroke="#c0392b"),
        _rect(140, 96, 130, 60, "none", 6, 2),
        _highlight("M112,64 L112,330", 4, 0.4),
    ]
    if band.lower() == "yes":
        out += [_path("M236,48 L252,48 L252,352 L236,352 Z", dark, 2)]
    return _label(out, label)


# --------------------------------------------------------------------------
# Picnic blankets and door stops
# --------------------------------------------------------------------------


def door_stop(paint: str, fill: Fill, label: str | None, kind: str = "wedge") -> list[str]:
    """A door stop: a ``wedge`` of rubber or wood seen from its thin end, its ridged top lit and its
    side and back in shade, or a ``weighted`` drum with a carrying handle."""
    dark = _shade(fill.base, 0.3)
    if kind.lower() == "weighted":
        body = "M64,150 L336,150 L346,332 Q346,354 322,354 L78,354 Q54,354 54,332 Z"
        out = [
            light.LIGHT,
            _path("M120,152 Q120,64 200,64 Q280,64 280,152", "none", 9),
            _path("M120,152 Q120,64 200,64 Q280,64 280,152", "none", 4, stroke=METAL),
            _path(body, paint),
            light.wash(body, "tube"),
            _ell(200, 150, 136, 24, _tint(fill.base, 0.2)),
            _line("M60,300 L340,300", 2, ' stroke-opacity=".4"'),
            _highlight("M86,178 L92,322", 5, 0.5),
        ]
    else:
        top = "M28,344 L300,194 L372,44 L100,194 Z"
        out = [
            light.LIGHT,
            _path("M28,344 L300,344 L300,194 Z", dark, 2.4),
            _path("M300,344 L372,194 L372,44 L300,194 Z", _shade(fill.base, 0.45), 2.4),
            _path(top, paint),
            light.wash(top, "sheen"),
            _line(
                "M110,288 L178,250 M150,276 L246,224 M196,258 L300,200 M246,236 L336,154",
                2,
                ' stroke-opacity=".4"',
            ),
            _highlight("M60,330 L296,200", 4, 0.5),
        ]
    return _label(out, label)


SHAPES = {
    "clock": clock, "ornament": ornament, "stems": stems, "trinket_tray": trinket_tray,
    "wallpaper": wallpaper, "diary": diary,
    "door_stop": door_stop,
}  # fmt: skip
register(SHAPES)
