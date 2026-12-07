"""Small appliance shapes for the retail drawing kit (gen#202): fans, heaters, kettles, toasters.

Each type of the appliance rows (:mod:`appliance_rows`) has its own flat drawing in the
kit's house style: outlines in the kit's ink and the record's fill (color and pattern) on
the appliance's body, so a shopper tells a desk fan from a pedestal fan, an oil-filled
radiator from a convector and a jug kettle from a gooseneck at thumbnail size. Every shape is
drawn lit and shaded to fill half of the product area (#1211): the fans in slice 1, the heater,
kettle and toaster in slice 2.

==============  ===================================================  ======================
shape           draws                                                params
==============  ===================================================  ======================
desk_fan        a caged fan head, front on, on a short stand or a    kind, blades
                clip; its blades counted
pedestal_fan    a caged fan head on a tall telescopic pole and a     base, blades
                round or cross base; its blades counted
tower_fan       a column with a louvred grille, or a bladeless       kind, height
                open loop, on a round foot; full height, its width
                true to its height, so a short tower is broader
ceiling_fan     a fan seen from below and a little to the side:      blades, light, wood
                broad paddles round the motor, its blades counted,
                a light bowl
handheld_fan    a caged head on a thick handle, or a neck fan's      kind, blades, fold
                thick horseshoe band with its vents
heater          a fan heater, an oil-filled radiator (its fins       kind, fin_count, tubes
                counted, each lit across), a convector on its feet,
                a halogen heater (its tubes counted) or a ceramic
                heater
kettle          a jug, dome, gooseneck or travel kettle on its       kind, material
                power base, its handle and spout; a glass body
                shows its water
toaster         a toaster from above and in front, its slots         slots, long
                counted
==============  ===================================================  ======================

Counted marks carry a class, so a test counts them in the SVG: ``class="blade"``,
``class="fin"``, ``class="tube"`` and ``class="slot"``. No drawing prints a size, a
wattage or a capacity: one image serves every size its color sells.

Every params value is a string, as a style row's ``params`` carry it, and every param has
a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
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
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

STEEL = "#cfd5da"
STEEL_DARK = "#8f989f"
WOOD = "#b8875a"
BLACK = "#2f2f35"
GLOW = "#f39a3b"
GLASS = "#e3eef0"
WATER = "#9cc7e6"
PAPER = "#fbfaf6"


def _int(value: str, default: int) -> int:
    try:
        return int(float(str(value).split()[0]))
    except (ValueError, IndexError):
        return default


def _yes(value: str) -> bool:
    return str(value).lower() in {"yes", "true", "1"}


def _rect(
    x: float, y: float, w: float, h: float, fill: str, rx: float = 0, width: float = LW, extra: str = ""
) -> str:
    return (
        f'<rect{extra} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
        f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'
    )


def _circle(cx: float, cy: float, r: float, fill: str, width: float = LW, extra: str = "") -> str:
    return (
        f'<circle{extra} cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
        f'stroke="{INK}" stroke-width="{width}"/>'
    )


def _ellipse(
    cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = ""
) -> str:
    return (
        f'<ellipse{extra} cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'
    )


def _shadow(cx: float, cy: float, rx: float) -> str:
    return ground_shadow.ellipse(cx, cy, rx, rx * 0.1)


# --------------------------------------------------------------------------
# Fans
# --------------------------------------------------------------------------
#
# Each fan is drawn filled, lit and shaded to fill the product area (#1211): its body in the
# record's fill, a light over its upper left (``_lit``) and a shade over its lower right
# (``_dim``), on a labelled ground shadow.


def _disk(cx: float, cy: float, r: float, sweep: int = 0) -> str:
    """A circle as path data, drawn one way (``sweep`` 0) or the other (1), so a disk drawn
    one way and a smaller one the other leave the smaller unpainted."""
    return (
        f"M{cx - r:.1f},{cy:.1f} a{r:.1f},{r:.1f} 0 1,{sweep} {2 * r:.1f},0 "
        f"a{r:.1f},{r:.1f} 0 1,{sweep} {-2 * r:.1f},0 Z"
    )


def _lune(cx: float, cy: float, r: float, side: int) -> str:
    """The upper left (``side`` -1) or lower right (1) lune of a disk: its light or its shade."""
    k = -side * 0.17 * r
    return f"{_disk(cx, cy, r)} {_disk(cx + k, cy + k, 0.74 * r, 1)}"


#: The light across a fan's face: lit at its left edge, clear in the middle, shaded at its right.
#: Bare, not in a ``<defs>``: a pack copies the drawing into its own ``<defs>`` (gen#1210).
_TONE_DEFS = (
    '<linearGradient id="fan-tone" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".4"/>'
    '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".26"/></linearGradient>'
)


def _toned(*faces: str) -> list[str]:
    """The light laid over each face ``d``: the gradient once, then one path per face."""
    return [_TONE_DEFS, *(f'<path class="lit" d="{d}" fill="url(#fan-tone)"/>' for d in faces)]


def _caged_head(cx: float, cy: float, r: float, n: int, paint: str, fill: Fill) -> list[str]:
    """A fan head front on: a dark back, ``n`` broad blades (each ``class="blade"``), a hub, a
    grille of rings and spokes, a rim painted in the fill, the light on the upper left of the
    cage and the shade on its lower right."""
    blade = _tint(fill.base, 0.5)
    out = [_circle(cx, cy, r, _shade(fill.base, 0.55), LW_DETAIL)]
    for i in range(n):
        a = 360 * i / n
        bx, by = cx, cy - r * 0.47
        out.append(
            f'<ellipse class="blade" cx="{bx:.1f}" cy="{by:.1f}" rx="{r * 0.27:.1f}" ry="{r * 0.43:.1f}" '
            f'fill="{blade}" stroke="{INK}" stroke-width="{LW_DETAIL}" '
            f'transform="rotate({a:.1f} {cx:.1f} {cy:.1f}) rotate(24 {bx:.1f} {by:.1f})"/>'
        )
    out.append(_circle(cx, cy, r * 0.2, paint, LW_DETAIL))
    out.append(_circle(cx, cy, r * 0.08, _shade(fill.base, 0.3), 1))
    for k in (0.38, 0.62, 0.84):
        out.append(_circle(cx, cy, r * k, "none", 1, ' stroke-opacity=".55"'))
    for i in range(24):
        a = math.radians(360 * i / 24)
        out.append(
            _line(
                f"M{cx + r * 0.22 * math.cos(a):.1f},{cy + r * 0.22 * math.sin(a):.1f} "
                f"L{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}",
                0.9,
                ' stroke-opacity=".45"',
            )
        )
    out.append(_lit(_lune(cx, cy, r, -1), 0.3))
    out.append(_dim(_lune(cx, cy, r, 1), 0.25))
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{paint}" stroke-width="10"/>')
    out.append(_circle(cx, cy, r - 5, "none", LW_DETAIL))
    out.append(_circle(cx, cy, r + 5, "none", LW_DETAIL))
    # A quadratic through the arc's tangent point, not an `A`: the sheet checks hull an arc by its
    # radius box around the chord, which a short arc on a wide cage overshoots.
    k = r * 0.786
    out.append(_highlight(f"M{cx - r * 0.86:.1f},{cy - r * 0.3:.1f} Q{cx - k:.1f},{cy - k:.1f} {cx - r * 0.3:.1f},{cy - r * 0.86:.1f}", 3, 0.7))
    return out


def desk_fan(paint: str, fill: Fill, label: str | None, kind: str = "stand", blades: str = "5") -> list[str]:
    """A desk fan front on: the caged head, its neck and a low round stand with speed buttons,
    or a clamp that grips a desk edge, its screw under the lower jaw."""
    cx, cy, r = 200.0, 164.0, 134.0
    out = [_shadow(cx, 360, 136)]
    neck = f"M{cx - 20},{cy + r - 12} L{cx + 20},{cy + r - 12} L{cx + 24},{322} L{cx - 24},{322} Z"
    if kind == "clip":
        jaw = (
            f"M{cx - 96},{300} L{cx + 84},{300} Q{cx + 104},{300} {cx + 104},{318} L{cx + 104},{352} "
            f"L{cx + 44},{352} L{cx + 44},{332} L{cx - 96},{332} Q{cx - 108},{332} {cx - 108},{316} "
            f"Q{cx - 108},{300} {cx - 96},{300} Z"
        )
        out.append(_path(neck, paint))
        out.append(_path(jaw, paint))
        out += _toned(jaw)
        out.append(_rect(cx - 96, 330, 136, 5, BLACK, 1, 1))
        out.append(_rect(cx + 38, 352, 72, 10, BLACK, 4, LW_DETAIL))
        out.append(_rect(cx + 58, 362, 32, 8, _shade(fill.base, 0.35), 3, LW_DETAIL))
    else:
        out.append(_path(neck, paint))
        top, rx, ry = 322.0, 130.0, 22.0
        base = f"M{cx - rx},{top} A{rx},{ry} 0 0 0 {cx + rx},{top} L{cx + rx},{top + 14} A{rx},{ry} 0 0 1 {cx - rx},{top + 14} Z"
        out.append(_path(base, _shade(fill.base, 0.2)))
        out.append(_ellipse(cx, top, rx, ry, paint))
        out += _toned(_ellipse_d(cx, top, rx, ry))
        for i in range(3):
            out.append(_ellipse(cx - 34 + i * 34, top + 8, 11, 5, _tint(fill.base, 0.6), 1))
    out += _toned(neck)
    out += _caged_head(cx, cy, r, _int(blades, 5), paint, fill)
    return out


def pedestal_fan(paint: str, fill: Fill, label: str | None, base: str = "round", blades: str = "5") -> list[str]:
    """A pedestal fan: the caged head on a two-part telescopic pole, with a control box, on a
    weighted round base or a cross of four feet."""
    cx, cy, r = 200.0, 154.0, 125.0
    out = [_shadow(cx, 360, 146)]
    out.append(_rect(cx - 9, cy + r - 6, 18, 50, _tint(fill.base, 0.25), 3, LW_DETAIL))
    pole = f"M{cx - 15},{cy + r + 40} L{cx + 15},{cy + r + 40} L{cx + 15},{340} L{cx - 15},{340} Z"
    out.append(_path(pole, paint))
    out += _toned(pole)
    out.append(_rect(cx - 30, cy + r + 30, 60, 34, _shade(fill.base, 0.2), 8, LW_DETAIL))
    out.append(_circle(cx - 12, cy + r + 47, 5, PAPER, 1))
    out.append(_circle(cx + 12, cy + r + 47, 5, PAPER, 1))
    if base == "cross":
        feet = (
            f"M{cx - 160},{344} L{cx - 44},{322} L{cx + 44},{322} L{cx + 160},{344} L{cx + 160},{356} "
            f"L{cx + 44},{352} L{cx + 30},{362} L{cx - 30},{362} L{cx - 44},{352} L{cx - 160},{356} Z"
        )
        out.append(_path(feet, paint))
        out += _toned(feet)
        out.append(_rect(cx - 44, 318, 88, 22, _shade(fill.base, 0.2), 8, LW_DETAIL))
    else:
        rx, top = 140.0, 330.0
        band = f"M{cx - rx},{top} A{rx},20 0 0 0 {cx + rx},{top} L{cx + rx},{top + 14} A{rx},20 0 0 1 {cx - rx},{top + 14} Z"
        out.append(_path(band, _shade(fill.base, 0.25)))
        out.append(_ellipse(cx, top, rx, 20, paint))
        out += _toned(_ellipse_d(cx, top, rx, 20))
    out += _caged_head(cx, cy, r, _int(blades, 5), paint, fill)
    return out


def tower_fan(paint: str, fill: Fill, label: str | None, kind: str = "column", height: str = "80") -> list[str]:
    """A tower fan seen a little from its side, drawn to the full height of the product area
    and to its own proportions, so a short tower is a broader one: a column with a louvred
    grille and a top control panel, or a bladeless fan's tall open loop over a vented base."""
    tall = min(max(_int(height, 80), 50), 110)
    foot, h = 356.0, 326.0
    top = foot - h
    cm = h / tall  # pixels per cm: every tower stands the product area's full height
    w = min(30 * cm, 150)  # its front, about 30 cm across
    d = w * 0.36  # and the side seen beside it
    cx = 200.0 - d / 2
    out = [_shadow(200, foot + 4, w * 0.9 + 20)]
    fx = w * 0.82 + 16
    out.append(_ellipse(200, foot - 8, fx, 15, _shade(fill.base, 0.2)))
    out += _toned(_ellipse_d(200, foot - 8, fx, 15))
    if kind == "bladeless":
        base_top = foot - h * 0.36
        body = f"M{cx - w / 2:.1f},{foot - 12} L{cx - w * 0.44:.1f},{base_top:.1f} L{cx + w * 0.44:.1f},{base_top:.1f} L{cx + w / 2:.1f},{foot - 12} Z"
        side = f"M{cx + w / 2:.1f},{foot - 12} L{cx + w * 0.44:.1f},{base_top:.1f} L{cx + w * 0.44 + d:.1f},{base_top - d * 0.3:.1f} L{cx + w / 2 + d:.1f},{foot - 14 - d * 0.3:.1f} Z"
        out.append(_path(side, _shade(fill.base, 0.3)))
        out.append(_path(body, paint))
        out += _toned(body)
        for i in range(7):
            y = base_top + 14 + i * (h * 0.36 - 34) / 7
            out.append(_line(f"M{cx - w * 0.36:.1f},{y:.1f} L{cx + w * 0.36:.1f},{y:.1f}", 2.4, ' stroke-opacity=".6"'))
        lx, ly = w * 0.66, (base_top - top) / 2
        mid = top + ly
        loop = f"{_ellipse_d(cx + d / 2, mid, lx, ly)} {_ellipse_d(cx + d / 2, mid, lx * 0.52, ly - 26, 1)}"
        out.append(_path(loop, paint, LW))
        out += _toned(loop)
        out.append(_highlight(f"M{cx + d / 2 - lx * 0.82:.1f},{mid + ly * 0.2:.1f} Q{cx + d / 2 - lx * 0.86:.1f},{mid - ly * 0.6:.1f} {cx + d / 2 - lx * 0.3:.1f},{top + 12:.1f}", 3, 0.7))
        return out
    body = (
        f"M{cx - w / 2:.1f},{top + w * 0.3:.1f} Q{cx - w / 2:.1f},{top:.1f} {cx:.1f},{top:.1f} "
        f"Q{cx + w / 2:.1f},{top:.1f} {cx + w / 2:.1f},{top + w * 0.3:.1f} L{cx + w / 2:.1f},{foot - 14} "
        f"L{cx - w / 2:.1f},{foot - 14} Z"
    )
    side = (
        f"M{cx + w / 2:.1f},{top + w * 0.3:.1f} Q{cx + w / 2 + d * 0.3:.1f},{top - d * 0.1:.1f} {cx + w / 2 + d:.1f},{top + w * 0.2:.1f} "
        f"L{cx + w / 2 + d:.1f},{foot - 18} L{cx + w / 2:.1f},{foot - 14} Z"
    )
    out.append(_path(side, _shade(fill.base, 0.3)))
    out.append(_path(body, paint))
    out += _toned(body)
    gx, gy0, gy1 = w * 0.3, top + w * 0.5 + 34, foot - 40
    out.append(_rect(cx - gx, gy0, 2 * gx, gy1 - gy0, _shade(fill.base, 0.45), 10, LW_DETAIL))
    n = int((gy1 - gy0 - 12) / 9)
    for i in range(n):
        y = gy0 + 8 + i * 9
        out.append(_line(f"M{cx - gx + 6:.1f},{y:.1f} L{cx + gx - 6:.1f},{y:.1f}", 2.4, "", _tint(fill.base, 0.3)))
    out.append(_ellipse(cx, top + w * 0.3 + 6, w * 0.3, 9, _shade(fill.base, 0.35), LW_DETAIL))
    for i in range(3):
        out.append(_circle(cx - w * 0.14 + i * w * 0.14, top + w * 0.3 + 6, 2.6, PAPER, 0.8))
    out.append(_highlight(f"M{cx - w / 2 + 8:.1f},{top + w * 0.4:.1f} L{cx - w / 2 + 8:.1f},{foot - 30:.1f}", 3.5, 0.7))
    return out


def _ellipse_d(cx: float, cy: float, rx: float, ry: float, sweep: int = 0) -> str:
    """An ellipse as path data, drawn one way or the other (see :func:`_disk`)."""
    return (
        f"M{cx - rx:.1f},{cy:.1f} a{rx:.1f},{ry:.1f} 0 1,{sweep} {2 * rx:.1f},0 "
        f"a{rx:.1f},{ry:.1f} 0 1,{sweep} {-2 * rx:.1f},0 Z"
    )


def ceiling_fan(paint: str, fill: Fill, label: str | None, blades: str = "5", light: str = "no", wood: str = "no") -> list[str]:
    """A ceiling fan seen from below and a little to the side, across the product area's full
    width: its canopy and a short downrod, ``blades`` broad paddles (each ``class="blade"``,
    lit along their leading edge) round the motor housing, and a light bowl under it."""
    n = _int(blades, 5)
    cx, cy, R, squash = 200.0, 192.0, 172.0, 0.8
    blade_fill = WOOD if _yes(wood) else paint
    out = [_path(f"M{cx - 40},30 L{cx + 40},30 Q{cx + 36},58 {cx},62 Q{cx - 36},58 {cx - 40},30 Z", paint, LW_DETAIL)]
    out.append(_rect(cx - 8, 58, 16, cy - 92, _shade(fill.base, 0.15), 2, LW_DETAIL))

    def blade(i: int) -> tuple[float, list[str]]:
        a = math.radians(360 * i / n + 18)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        pts = []
        for along, half in ((50, 24), (R * 0.5, 50), (R * 0.93, 58), (R, 40), (R, -40), (R * 0.93, -58), (R * 0.5, -50), (50, -24)):
            x, y = along * ux + half * px, along * uy + half * py
            pts.append((cx + x, cy + y * squash))
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
        lit = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts[:4] + [((pts[2][0] + pts[5][0]) / 2, (pts[2][1] + pts[5][1]) / 2), ((pts[1][0] + pts[6][0]) / 2, (pts[1][1] + pts[6][1]) / 2)]) + " Z"
        iron = f"M{cx + 34 * ux:.1f},{cy + 34 * uy * squash:.1f} L{cx + 86 * ux:.1f},{cy + 86 * uy * squash:.1f}"
        return uy, [
            f'<path class="blade" d="{d}" fill="{blade_fill}" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>',
            _lit(lit, 0.28),
            _dim(d, 0.12 if uy < 0 else 0.02),
            _line(iron, 9, "", STEEL_DARK),
        ]

    drawn = sorted((blade(i) for i in range(n)), key=lambda t: t[0])
    for depth, svg in drawn:
        if depth < 0:
            out += svg
    motor = f"M{cx - 76},{cy - 6} L{cx - 66},{cy - 44} Q{cx},{cy - 64} {cx + 66},{cy - 44} L{cx + 76},{cy - 6} Q{cx},{cy + 36} {cx - 76},{cy - 6} Z"
    out.append(_ellipse(cx, cy - 4, 76, 32, _shade(fill.base, 0.25)))
    out.append(_path(motor, paint))
    out += _toned(motor)
    for depth, svg in drawn:
        if depth >= 0:
            out += svg
    if _yes(light):
        bowl = f"M{cx - 48},{cy + 14} Q{cx - 44},{cy + 84} {cx},{cy + 88} Q{cx + 44},{cy + 84} {cx + 48},{cy + 14} Z"
        out.append(_path(bowl, "#fbefc9", LW, ' class="light"'))
        out.append(_dim(f"M{cx + 10},{cy + 16} Q{cx + 40},{cy + 70} {cx},{cy + 88} Q{cx + 44},{cy + 84} {cx + 48},{cy + 14} Z", 0.12))
        out.append(_highlight(f"M{cx - 30},{cy + 30} Q{cx - 28},{cy + 64} {cx - 8},{cy + 74}", 3, 0.8))
    else:
        out.append(_ellipse(cx, cy + 16, 22, 9, _shade(fill.base, 0.2), LW_DETAIL))
    return out


def handheld_fan(paint: str, fill: Fill, label: str | None, kind: str = "handheld", blades: str = "5", fold: str = "no") -> list[str]:
    """A handheld fan: a caged head on a thick battery handle with a power button (a hinge
    where it folds), or a neck fan: a thick horseshoe band seen from above, its vents along
    both arms."""
    cx = 200.0
    if kind == "neck":
        oy, ro, ri, top = 196.0, 168.0, 80.0, 74.0
        cap = (ro - ri) / 2
        band = (
            f"M{cx - ro},{top} L{cx - ro},{oy} A{ro},{ro} 0 0 0 {cx + ro},{oy} L{cx + ro},{top} "
            f"A{cap},{cap} 0 0 0 {cx + ri},{top} L{cx + ri},{oy} A{ri},{ri} 0 0 1 {cx - ri},{oy} "
            f"L{cx - ri},{top} A{cap},{cap} 0 0 0 {cx - ro},{top} Z"
        )
        out = [_shadow(cx, 366, 150)]
        out.append(_path(band, paint))
        out += _toned(band)
        for side in (-1, 1):
            x = cx + side * (ro + ri) / 2
            for i in range(8):
                y = top - 18 + i * 16
                out.append(_rect(x - 22, y, 44, 7, _shade(fill.base, 0.45), 3, 1))
        out.append(_circle(cx, oy + (ro + ri) / 2, 10, _tint(fill.base, 0.6), LW_DETAIL))
        out.append(_highlight(f"M{cx - ro + 12},{top + 10} L{cx - ro + 12},{oy} A{ro - 12},{ro - 12} 0 0 0 {cx - 40},{oy + ro - 16}", 4, 0.6))
        return out
    cy, r = 160.0, 131.0
    out = [_shadow(cx, 364, 84)]
    handle = (
        f"M{cx - 34},{cy + r - 14} L{cx + 34},{cy + r - 14} L{cx + 46},{cy + r + 16} L{cx + 46},{344} "
        f"Q{cx + 46},{360} {cx + 30},{360} L{cx - 30},{360} Q{cx - 46},{360} {cx - 46},{344} L{cx - 46},{cy + r + 16} Z"
    )
    out.append(_path(handle, paint))
    out += _toned(handle)
    out.append(_circle(cx, cy + r + 44, 11, _tint(fill.base, 0.6), LW_DETAIL))
    if _yes(fold):
        out.append(_circle(cx, cy + r + 8, 14, _shade(fill.base, 0.2), LW_DETAIL))
        out.append(_line(f"M{cx - 44},{cy + r + 24} L{cx + 44},{cy + r + 24}", LW_DETAIL))
    out += _caged_head(cx, cy, r, _int(blades, 5), paint, fill)
    return out


# --------------------------------------------------------------------------
# Faces
# --------------------------------------------------------------------------
#
# The countertop appliances (#1211, slice 2) are drawn the fans' way: each body face filled in
# its color with the light laid over it (``_toned``), lit at its left and shaded at its right.


def _rr(x: float, y: float, w: float, h: float, r: float = 0.0) -> str:
    """A rounded rectangle as path data, so the light can be laid over it as a face."""
    r = min(r, w / 2, h / 2)
    return (
        f"M{x + r:.1f},{y:.1f} L{x + w - r:.1f},{y:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} "
        f"L{x + w:.1f},{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f} "
        f"L{x + r:.1f},{y + h:.1f} Q{x:.1f},{y + h:.1f} {x:.1f},{y + h - r:.1f} "
        f"L{x:.1f},{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} Z"
    )


def _face(d: str, paint: str, width: float = LW, extra: str = "") -> list[str]:
    """A body face ``d`` in ``paint`` with the light laid over it."""
    return [_path(d, paint, width, extra), *_toned(d)]


def _box(
    x: float,
    y: float,
    w: float,
    h: float,
    paint: str,
    r: float = 0.0,
    width: float = LW,
    extra: str = "",
) -> list[str]:
    """A rounded box face in ``paint``, lit and shaded."""
    return _face(_rr(x, y, w, h, r), paint, width, extra)


# --------------------------------------------------------------------------
# Heaters
# --------------------------------------------------------------------------


def _knob(cx: float, cy: float, r: float = 9) -> list[str]:
    return [
        _circle(cx, cy, r, BLACK, LW_DETAIL),
        _line(f"M{cx},{cy - r + 2} L{cx},{cy - 2}", 2, "", PAPER),
    ]


def heater(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "fan",
    fin_count: str = "9",
    tubes: str = "3",
) -> list[str]:
    """A heater by ``kind``: a fan heater's slatted box, an oil-filled radiator's ``fin_count``
    fins (each ``class="fin"``) on castors, a convector's vented panel on its feet, a halogen
    heater's ``tubes`` glowing tubes (each ``class="tube"``), or a ceramic heater's honeycomb
    tower. Each fills half of the product area, lit and shaded (#1211)."""
    cx = 200.0
    out = [_shadow(cx, 354, 150)]
    if kind == "oil":
        n = max(_int(fin_count, 9), 3)
        width = min(300.0, 28.0 * n + 34)
        x0 = cx - width / 2 - 10
        step = width / n
        for i in range(n):
            d = _rr(x0 + i * step + 1, 52, step - 2, 280, step * 0.4)
            out.append(_path(d, paint, LW_DETAIL, ' class="fin"'))
            out += _toned(d)
        out.append(_rect(x0 - 6, 70, width + 12, 14, _shade(fill.base, 0.3), 5, LW_DETAIL))
        out.append(_rect(x0 - 6, 300, width + 12, 14, _shade(fill.base, 0.3), 5, LW_DETAIL))
        out += _box(x0 + width - 4, 96, 40, 80, _shade(fill.base, 0.15), 8, LW_DETAIL)
        out += _knob(x0 + width + 16, 118, 8)
        out += _knob(x0 + width + 16, 152, 8)
        for x in (x0 + step, x0 + width - step):
            out.append(_rect(x - 4, 330, 8, 10, BLACK, 1, 1))
            out.append(_circle(x, 342, 9, BLACK, LW_DETAIL))
        out.append(_highlight(f"M{x0 + step * 0.3:.1f},76 L{x0 + step * 0.3:.1f},306", 4, 0.5))
        return out
    if kind == "convector":
        out += _box(40, 104, 320, 214, paint, 14)
        out += _box(56, 116, 288, 40, _shade(fill.base, 0.35), 6, LW_DETAIL)
        for i in range(24):
            x = 66 + i * 11.4
            out.append(_line(f"M{x:.1f},122 L{x:.1f},150", 3.2, ' stroke-opacity=".75"'))
        out += _box(290, 178, 50, 110, _shade(fill.base, 0.15), 8, LW_DETAIL)
        out += _knob(315, 206, 10)
        out += _knob(315, 250, 10)
        for x in (88, 312):
            out.append(_rect(x - 5, 316, 10, 20, BLACK, 2, 1))
            out.append(_path(f"M{x - 32},346 Q{x},328 {x + 32},346 Z", BLACK, LW_DETAIL))
        out.append(_highlight("M54,176 L54,304", 5, 0.45))
        return out
    if kind == "halogen":
        n = max(_int(tubes, 3), 1)
        out.append(_ellipse(cx, 340, 130, 14, _shade(fill.base, 0.25)))
        out += _box(84, 36, 232, 300, paint, 40)
        out += _box(106, 70, 188, 210, STEEL, 20, LW_DETAIL)
        gap = 210 / (n + 1)
        for i in range(n):
            y = 70 + gap * (i + 1)
            out.append(_rect(116, y - 11, 168, 22, GLOW, 11, LW_DETAIL, ' class="tube"'))
            out.append(
                _line(f"M124,{y - 4:.1f} L276,{y - 4:.1f}", 3, ' stroke-opacity=".7"', "#ffe2a8")
            )
        for i in range(9):
            x = 116 + i * 21
            out.append(_line(f"M{x},72 L{x},278", 1.1, ' stroke-opacity=".6"'))
        out += _knob(170, 306, 12)
        out += _knob(230, 306, 12)
        out.append(_highlight("M100,90 L100,300", 5, 0.5))
        return out
    if kind == "ceramic":
        out.append(_ellipse(cx, 338, 124, 16, _shade(fill.base, 0.25)))
        out += _box(94, 40, 212, 294, paint, 34)
        out.append(_rect(118, 112, 164, 196, "#5a2a1a", 12, LW_DETAIL))
        for row in range(13):
            for col in range(10):
                x = 130 + col * 15.2 + (row % 2) * 7
                y = 124 + row * 14
                out.append(
                    f'<circle cx="{x:.1f}" cy="{y}" r="5" fill="{GLOW}" fill-opacity=".85"/>'
                )
        out += _knob(166, 76, 11)
        out += _knob(234, 76, 11)
        out.append(_highlight("M108,90 L108,310", 5, 0.5))
        return out
    # fan heater
    out += _box(64, 74, 272, 252, paint, 26)
    out += _box(88, 142, 224, 164, _shade(fill.base, 0.5), 12, LW_DETAIL)
    for i in range(13):
        y = 154 + i * 11.6
        out.append(_line(f"M96,{y:.1f} L304,{y:.1f}", 3.4, "", _tint(fill.base, 0.3)))
    out += _knob(150, 108, 12)
    out += _knob(200, 108, 12)
    out.append(_circle(254, 108, 7, GLOW, 1))
    out.append(_rect(80, 324, 240, 18, BLACK, 7, LW_DETAIL))
    out.append(_highlight("M78,100 L78,300", 5, 0.5))
    return out


# --------------------------------------------------------------------------
# Kettles and toasters
# --------------------------------------------------------------------------


def _band(d: str, width: float, paint: str) -> list[str]:
    """A handle or spout along ``d``: an inked band ``width`` wide in ``paint``."""
    return [
        _path(d, "none", width + 6, "", INK),
        _path(d, "none", width, "", paint),
    ]


def kettle(
    paint: str, fill: Fill, label: str | None, kind: str = "jug", material: str = "steel"
) -> list[str]:
    """A kettle on its power base, by ``kind``: a tall jug with a water window, a round dome
    with an arched handle, a gooseneck with a long thin spout, or a small travel jug. A glass
    body is clear and shows its water; its handle, lid and base carry the fill. Each fills half
    of the product area, lit and shaded (#1211)."""
    cx = 200.0
    glass = material == "glass"
    body = GLASS if glass else paint
    trim = paint if glass else _shade(fill.base, 0.2)
    out = [_shadow(cx, 354, 150)]
    if kind == "travel":
        out.append(_rect(cx - 126, 316, 252, 32, BLACK, 10, LW_DETAIL))
        out.append(
            _path(
                f"M{cx - 108},92 L{cx - 160},66 L{cx - 146},98 L{cx - 108},150 Z", body, LW_DETAIL
            )
        )
        out += _band(
            f"M{cx + 106},118 Q{cx + 166},122 {cx + 164},210 Q{cx + 162},290 {cx + 112},296",
            26,
            trim,
        )
        d = f"M{cx - 116},322 L{cx - 106},92 Q{cx},74 {cx + 106},92 L{cx + 116},322 Q{cx},334 {cx - 116},322 Z"
        out += _face(d, body)
        out.append(_ellipse(cx, 88, 100, 14, trim, LW_DETAIL))
        out.append(_rect(cx - 40, 66, 80, 18, BLACK, 6, LW_DETAIL))
        out.append(_highlight(f"M{cx - 76},120 L{cx - 80},300", 6, 0.55))
        return out
    if kind == "dome":
        out.append(_ellipse(cx, 334, 148, 18, BLACK, LW_DETAIL))
        out.append(
            _path(
                f"M{cx - 120},250 Q{cx - 178},214 {cx - 186},150 L{cx - 164},146 Q{cx - 150},200 {cx - 104},214 Z",
                body,
                LW_DETAIL,
            )
        )
        out += _band(
            f"M{cx - 100},140 Q{cx - 96},36 {cx},34 Q{cx + 96},36 {cx + 100},140", 20, trim
        )
        d = f"M{cx - 154},326 Q{cx - 164},128 {cx},114 Q{cx + 164},128 {cx + 154},326 Q{cx},346 {cx - 154},326 Z"
        out += _face(d, body)
        if glass:
            out.append(
                _path(
                    f"M{cx - 144},252 Q{cx},242 {cx + 144},252 L{cx + 146},324 Q{cx},344 {cx - 146},324 Z",
                    WATER,
                    LW_DETAIL,
                    ' fill-opacity=".7"',
                )
            )
        out.append(_ellipse(cx, 118, 46, 10, trim, LW_DETAIL))
        out.append(_circle(cx, 104, 10, BLACK, LW_DETAIL))
        out.append(_highlight(f"M{cx - 116},296 Q{cx - 124},200 {cx - 60},164", 6, 0.55))
        return out
    if kind == "gooseneck":
        out += _box(cx - 150, 312, 300, 36, BLACK, 10, LW_DETAIL)
        out.append(_rect(cx - 26, 322, 52, 16, "#3a5a6a", 3, 1))
        out += _band(
            f"M{cx - 120},286 Q{cx - 158},282 {cx - 160},210 Q{cx - 162},120 {cx - 180},82",
            14,
            body,
        )
        out += _band(f"M{cx + 118},120 L{cx + 160},120 L{cx + 160},276 L{cx + 122},276", 18, BLACK)
        d = f"M{cx - 130},314 L{cx - 122},92 Q{cx},72 {cx + 122},92 L{cx + 130},314 Z"
        out += _face(d, body)
        out.append(_ellipse(cx, 86, 96, 13, trim, LW_DETAIL))
        out.append(_circle(cx, 70, 12, BLACK, LW_DETAIL))
        out.append(_highlight(f"M{cx - 100},112 L{cx - 106},296", 6, 0.55))
        return out
    # jug
    out.append(_ellipse(cx, 336, 132, 16, BLACK, LW_DETAIL))
    out.append(
        _path(f"M{cx - 100},86 L{cx - 156},60 L{cx - 146},82 L{cx - 102},150 Z", body, LW_DETAIL)
    )
    out += _band(
        f"M{cx + 100},96 Q{cx + 162},100 {cx + 162},200 Q{cx + 162},300 {cx + 112},306", 26, trim
    )
    d = f"M{cx - 120},330 L{cx - 100},80 Q{cx},64 {cx + 100},80 L{cx + 120},330 Q{cx},344 {cx - 120},330 Z"
    out += _face(d, body)
    out.append(_ellipse(cx, 78, 98, 14, trim, LW_DETAIL))
    out.append(_rect(cx - 30, 56, 60, 16, BLACK, 6, LW_DETAIL))
    if glass:
        out.append(
            _path(
                f"M{cx - 112},226 Q{cx},216 {cx + 112},226 L{cx + 119},328 Q{cx},342 {cx - 119},328 Z",
                WATER,
                LW_DETAIL,
                ' fill-opacity=".7"',
            )
        )
        out.append(
            _path(f"M{cx - 112},280 L{cx + 112},280", "none", 3, ' stroke-opacity=".5"', "#4a8fd6")
        )
    else:
        out.append(_rect(cx - 96, 130, 24, 170, WATER, 10, LW_DETAIL))
        for i in range(5):
            out.append(_line(f"M{cx - 96},{154 + i * 30} L{cx - 86},{154 + i * 30}", 1.2))
    out.append(_highlight(f"M{cx + 64},110 L{cx + 82},310", 6, 0.5))
    return out


def toaster(
    paint: str, fill: Fill, label: str | None, slots: str = "2", long: str = "no"
) -> list[str]:
    """A toaster from above and in front: its top face holds ``slots`` slots (each
    ``class="slot"``): two in a row, four in two pairs, or long slots across the whole top;
    the front carries the browning dial and buttons, the side the lever. It fills half of the
    product area, lit and shaded (#1211)."""
    n = max(_int(slots, 2), 1)
    lng = _yes(long)
    pairs = 1 if lng or n <= 2 else (n + 1) // 2
    rows = n if pairs == 1 else 2
    depth = 62
    w = min(250 + (pairs - 1) * 30, 340 - depth)
    h = 178
    x0, y_top = 200 - (w + depth) / 2, 340 - h
    out = [_shadow(200, 352, (w + depth) * 0.5)]
    out.append(
        _path(
            f"M{x0 + w},{y_top} L{x0 + w + depth},{y_top - depth} L{x0 + w + depth},{y_top - depth + h - 14} L{x0 + w},{y_top + h} Z",
            _shade(fill.base, 0.25),
        )
    )
    out.append(
        _path(
            f"M{x0},{y_top} L{x0 + depth},{y_top - depth} L{x0 + w + depth},{y_top - depth} L{x0 + w},{y_top} Z",
            _tint(fill.base, 0.12),
        )
    )
    out += _box(x0, y_top, w, h, paint, 16)
    span = w - 40
    slot_w = (
        (span if lng else span * 0.72) if pairs == 1 else (span - 24) / pairs * (1 if lng else 0.85)
    )
    for p in range(pairs):
        for k in range(rows if pairs == 1 else min(2, n - 2 * p)):
            t = (k + 1) / (rows + 1)
            ox, oy = depth * t, -depth * t
            sx = x0 + 20 + (span - slot_w) / 2 * (pairs == 1) + p * (span + 24) / pairs + ox
            out.append(
                f'<path class="slot" d="M{sx:.1f},{y_top + oy - 5:.1f} L{sx + slot_w:.1f},{y_top + oy - 5:.1f} '
                f'L{sx + slot_w:.1f},{y_top + oy + 5:.1f} L{sx:.1f},{y_top + oy + 5:.1f} Z" '
                f'fill="{BLACK}" stroke="{INK}" stroke-width="1"/>'
            )
    out.append(_rect(x0 + w + depth * 0.4, y_top + 12, 16, 40, BLACK, 4, LW_DETAIL))
    out.append(
        _line(
            f"M{x0 + w + depth * 0.4 + 8},{y_top + 52} L{x0 + w + depth * 0.4 + 8},{y_top + h - 34}",
            2,
            ' stroke-opacity=".6"',
        )
    )
    out += _knob(x0 + w - 50, y_top + h - 54, 16)
    for i in range(3):
        out.append(_rect(x0 + 26 + i * 40, y_top + h - 62, 30, 16, _tint(fill.base, 0.55), 4, 1))
    out.append(_highlight(f"M{x0 + 16},{y_top + 26} L{x0 + 16},{y_top + h - 26}", 5, 0.5))
    out.append(_rect(x0 + 14, y_top + h - 4, 26, 10, BLACK, 2, 1))
    out.append(_rect(x0 + w - 40, y_top + h - 4, 26, 10, BLACK, 2, 1))
    return out


register({
    "desk_fan": desk_fan,
    "pedestal_fan": pedestal_fan,
    "tower_fan": tower_fan,
    "ceiling_fan": ceiling_fan,
    "handheld_fan": handheld_fan,
    "heater": heater,
    "kettle": kettle,
    "toaster": toaster,
})  # fmt: skip

#: The shapes this module adds, in its table's order.
SHAPES = ("desk_fan", "pedestal_fan", "tower_fan", "ceiling_fan", "handheld_fan", "heater",
          "kettle", "toaster")  # fmt: skip
