"""Lighting shapes for the retail drawing kit (gen#197): floor, desk, ceiling and wall lights,
and lampshades.

Same house style as :mod:`kit`: flat outlines in the kit's ink, the record's fill (color and
pattern) on the product's main surface. On a light that surface is the shade (a wall light's
glass, a desk lamp's whole body); the frame, pole or ceiling rose is drawn in the ``finish``,
a SKU option, so a brass SKU's image shows a brass frame (``export.drawing_spec`` draws a
SKU's own value of a param its drawing takes).

==============  ===================================================  =========================
shape           draws                                                params
==============  ===================================================  =========================
floor_lamp      a floor lamp on its base                             style (arc, tripod,
                                                                     uplighter, task,
                                                                     mother-and-child), finish
desk_lamp       a desk lamp, painted all over                        arm (adjustable,
                                                                     gooseneck, clamp-on), base
ceiling_light   a ceiling light under its rose                       kind (pendant, flush,
                                                                     semi-flush, chandelier,
                                                                     spotlight bar), lights,
                                                                     finish
wall_light      a wall light on its back plate                       kind (sconce, swing arm,
                                                                     picture light), power,
                                                                     finish
lampshade       a shade alone, to scale against a fixed fitting      form (drum, empire,
                                                                     tapered, scalloped,
                                                                     pleated), diameter_cm
light_bulb      an LED bulb lit in its color temperature             form (gls, candle, spot),
                                                                     fitting (E27, E14, B22,
                                                                     GU10), kelvin
==============  ===================================================  =========================

A table lamp is :func:`kit_home.table_lamp`, whose ``style`` and ``shade_color`` params this
module's palettes (:data:`SHADE_COLORS`) serve. Every params value is a string, as a row's
``params`` carry it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
import re

from synthetic_ecommerce_data.domains.retail import dark_blues
from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    SIZE,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
    register,
)

#: A finish (a SKU's ``finish``, lowercased) -> the color its frame is drawn in.
FINISHES = {
    "brass": "#c9a227", "antique brass": "#9c7a34", "chrome": "#d5dbe0",
    "satin nickel": "#b4b6ae", "matte black": "#2f2f33", "copper": "#c06a3c",
    "oak": "#c69c6d", "walnut": "#6b4a2f", "matte white": "#f2f1ec",
}  # fmt: skip
#: A shade color (a table lamp SKU's ``shade_color``, lowercased) -> its hex.
SHADE_COLORS = {
    "white": "#f6f3ea", "cream": "#efe6cf", "natural": "#e3d6bb", "grey": "#a3a7ab",
    "black": "#2f2f33", "navy": dark_blues.NAVY, "dark green": "#3f5f45", "pink": "#e8b4b8",
}  # fmt: skip
GLOW = "#fbe7a1"
BULB = "#fff6d8"
#: The floor a standing light stands on.
FLOOR = 364


def finish_color(finish: str) -> str:
    """The frame color of a finish; an unknown finish is a refused drawing, never a guess."""
    try:
        return FINISHES[finish.lower()]
    except KeyError:
        raise ValueError(f"unknown finish {finish!r}; one of {sorted(FINISHES)}") from None


def shade_color(name: str) -> str:
    try:
        return SHADE_COLORS[name.lower()]
    except KeyError:
        raise ValueError(f"unknown shade color {name!r}; one of {sorted(SHADE_COLORS)}") from None


def _rod(d: str, color: str, width: float = 6) -> list[str]:
    """A pole, arm or cord in ``color``: an ink outline under the rod's own stroke."""
    cap = ' stroke-linecap="round" stroke-linejoin="round"'
    return [
        f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 3:g}"{cap}/>',
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}"{cap}/>',
    ]


def _circle(cx: float, cy: float, r: float, fill: str, width: float = LW_DETAIL) -> str:
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _held(text: str) -> str:
    """``text`` as written when it is on the sheet, else the sheet's edge it is past."""
    held = min(max(float(text), 0), SIZE)
    return text if held == float(text) else f"{held:g}"


def _glow(d: str) -> str:
    """A pool of light: the polygon ``d`` (M, L and Z only), its corners held to the sheet, where
    the light stops (gen#242)."""
    d = re.sub(r"-?[\d.]+", lambda m: _held(m[0]), d)
    return _path(d, GLOW, 1.0, ' fill-opacity=".7" stroke-opacity="0"')


def _base(cx: float, rx: float, metal: str) -> list[str]:
    """A round weighted base seen a little from above, standing on the floor."""
    return [
        f'<ellipse cx="{cx:g}" cy="{FLOOR - 6}" rx="{rx:g}" ry="{rx * 0.24:.1f}" fill="{_shade(metal, 0.25)}" stroke="{INK}" stroke-width="{LW}"/>',
        f'<ellipse cx="{cx:g}" cy="{FLOOR - 11}" rx="{rx:g}" ry="{rx * 0.24:.1f}" fill="{metal}" stroke="{INK}" stroke-width="{LW}"/>',
    ]


def _drum(cx: float, top: float, w_top: float, w_bot: float, h: float, paint: str) -> list[str]:
    """A shade from the side: its top and bottom widths and its height, trimmed at both rims."""
    x0, x1 = cx - w_top / 2, cx + w_top / 2
    b0, b1 = cx - w_bot / 2, cx + w_bot / 2
    return [
        _path(
            f"M{x0:.1f},{top:.1f} L{x1:.1f},{top:.1f} L{b1:.1f},{top + h:.1f} L{b0:.1f},{top + h:.1f} Z",
            paint,
        ),
        _line(
            f"M{x0 + 2:.1f},{top + 6:.1f} L{x1 - 2:.1f},{top + 6:.1f} M{b0 + 2:.1f},{top + h - 6:.1f} L{b1 - 2:.1f},{top + h - 6:.1f}",
            1.2,
            ' stroke-opacity=".6"',
        ),
    ]


def _dome(cx: float, top: float, w: float, h: float, paint: str) -> list[str]:
    """A dome shade, open at the bottom, a bulb glowing under its rim."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    return [
        _glow(
            f"M{x0 + 8:.1f},{y1:.1f} L{x1 - 8:.1f},{y1:.1f} L{cx + w * 0.8:.1f},{y1 + h * 1.4:.1f} L{cx - w * 0.8:.1f},{y1 + h * 1.4:.1f} Z"
        ),
        _circle(cx, y1 - 2, w * 0.1, BULB),
        _path(
            f"M{x0:.1f},{y1:.1f} C{x0 + 2:.1f},{top + h * 0.2:.1f} {cx - w * 0.2:.1f},{top:.1f} {cx:.1f},{top:.1f} C{cx + w * 0.2:.1f},{top:.1f} {x1 - 2:.1f},{top + h * 0.2:.1f} {x1:.1f},{y1:.1f} Z",
            paint,
        ),
        _highlight(
            f"M{cx - w * 0.3:.1f},{top + h * 0.75:.1f} Q{cx - w * 0.28:.1f},{top + h * 0.3:.1f} {cx - w * 0.08:.1f},{top + h * 0.15:.1f}",
            3,
            0.5,
        ),
    ]


def _cone(x: float, y: float, angle: float, length: float, mouth: float, paint: str) -> list[str]:
    """A task shade: a cone from its pivot (x, y) along ``angle`` degrees, open at the mouth, lit
    on its upper side (:mod:`kit_toy_light`)."""
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    ex, ey = x + ux * length, y + uy * length
    neck = mouth * 0.28
    pts = [
        (x + px * neck, y + py * neck), (ex + px * mouth / 2, ey + py * mouth / 2),
        (ex - px * mouth / 2, ey - py * mouth / 2), (x - px * neck, y - py * neck),
    ]  # fmt: skip
    d = "M" + " L".join(f"{u:.1f},{v:.1f}" for u, v in pts) + " Z"
    gx, gy = ex + ux * length * 1.6, ey + uy * length * 1.6
    glow = f"M{pts[1][0]:.1f},{pts[1][1]:.1f} L{gx + px * mouth * 1.2:.1f},{gy + py * mouth * 1.2:.1f} L{gx - px * mouth * 1.2:.1f},{gy - py * mouth * 1.2:.1f} L{pts[2][0]:.1f},{pts[2][1]:.1f} Z"
    knuckle = _shade(paint, 0.15) if paint.startswith("#") else INK
    return [
        _glow(glow),
        _path(d, paint),
        light.wash(d, "sheen"),
        *light.ball(x, y, min(neck * 0.9, 16), knuckle),
    ]


def _tube(x0: float, y0: float, x1: float, y1: float, w: float, metal: str) -> list[str]:
    """A straight pole, leg or arm ``w`` thick from (x0, y0) to (x1, y1), lit across."""
    n = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / n * w / 2, (x1 - x0) / n * w / 2
    d = f"M{x0 + px:.1f},{y0 + py:.1f} L{x1 + px:.1f},{y1 + py:.1f} L{x1 - px:.1f},{y1 - py:.1f} L{x0 - px:.1f},{y0 - py:.1f} Z"
    return [_path(d, metal, LW_DETAIL), light.wash(d, "tube")]


def _foot(cx: float, rx: float, metal: str) -> list[str]:
    """A round weighted base on the floor, lit on its top, on the shadow it throws."""
    ry = rx * 0.24
    return [
        light.wash_ell(cx + 10, FLOOR - 2, rx * 1.3, ry * 1.2, "spot"),
        f'<ellipse cx="{cx:g}" cy="{FLOOR - 6}" rx="{rx:g}" ry="{ry:.1f}" fill="{_shade(metal, 0.25)}" stroke="{INK}" stroke-width="{LW}"/>',
        *light.ball(cx, FLOOR - 13, rx, metal, ry),
    ]


def _lit_drum(cx: float, top: float, w_top: float, w_bot: float, h: float, paint: str) -> list[str]:
    """:func:`_drum`, lit on its left and in shade on its right."""
    x0, x1, b0, b1 = cx - w_top / 2, cx + w_top / 2, cx - w_bot / 2, cx + w_bot / 2
    d = f"M{x0:.1f},{top:.1f} L{x1:.1f},{top:.1f} L{b1:.1f},{top + h:.1f} L{b0:.1f},{top + h:.1f} Z"
    return [*_drum(cx, top, w_top, w_bot, h, paint), light.wash(d, "tube")]


def _lit_dome(cx: float, top: float, w: float, h: float, paint: str) -> list[str]:
    """:func:`_dome`, lit on its upper left."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    d = f"M{x0:.1f},{y1:.1f} C{x0 + 2:.1f},{top + h * 0.2:.1f} {cx - w * 0.2:.1f},{top:.1f} {cx:.1f},{top:.1f} C{cx + w * 0.2:.1f},{top:.1f} {x1 - 2:.1f},{top + h * 0.2:.1f} {x1:.1f},{y1:.1f} Z"
    parts = _dome(cx, top, w, h, paint)
    return [*parts[:3], light.wash(d, "ball"), *parts[3:]]


def _bowl(cx: float, y: float, w: float, h: float, paint: str) -> list[str]:
    """An uplighter's bowl, open at the top, throwing its light up onto the ceiling."""
    x0, x1 = cx - w / 2, cx + w / 2
    d = f"M{x0:.1f},{y:.1f} L{x1:.1f},{y:.1f} Q{x1 - w * 0.06:.1f},{y + h:.1f} {cx:.1f},{y + h:.1f} Q{x0 + w * 0.06:.1f},{y + h:.1f} {x0:.1f},{y:.1f} Z"
    inner = _tint(paint, 0.4) if paint.startswith("#") else BULB
    return [
        _glow(
            f"M{x0 + 6:.1f},{y:.1f} L{x1 - 6:.1f},{y:.1f} L{x1 + w * 0.2:.1f},30 L{x0 - w * 0.2:.1f},30 Z"
        ),
        _path(d, paint),
        light.wash(d, "tube"),
        f'<ellipse cx="{cx:g}" cy="{y:g}" rx="{w / 2:g}" ry="{w * 0.05:.1f}" fill="{inner}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
    ]


# --------------------------------------------------------------------------
# Floor lamps
# --------------------------------------------------------------------------


def floor_lamp(
    paint: str, fill: Fill, label: str | None, style: str = "arc", finish: str = "brass"
) -> list[str]:
    """A floor lamp: ``style`` sets its form, ``finish`` its frame, the fill its shade. The shade
    and the base are lit from the upper left and the base throws a shadow (:mod:`kit_toy_light`)."""
    metal = finish_color(finish)
    style = style.lower()
    out = [light.LIGHT]
    if style == "arc":
        out += [*_foot(104, 66, metal), *_rod("M104,346 L104,190 C104,50 226,24 274,98", metal, 10)]
        out += _rod("M274,98 L274,116", INK, 2)
        return out + _lit_dome(274, 116, 196, 118, paint)
    if style == "tripod":
        out.append(light.wash_ell(206, FLOOR - 2, 150, 14, "spot"))
        out.append(_glow("M90,206 L310,206 L356,350 L44,350 Z"))
        out += [
            *_tube(200, 200, 92, 356, 14, metal),
            *_tube(200, 200, 308, 356, 14, metal),
            *_tube(200, 200, 202, 364, 14, metal),
        ]
        return out + _lit_drum(200, 36, 196, 252, 170, paint)
    if style == "uplighter":
        out += [*_foot(200, 84, metal), *_tube(200, 352, 200, 150, 16, metal)]
        return out + _bowl(200, 84, 290, 96, paint)
    if style == "task":
        out += [
            *_foot(130, 78, metal),
            *_tube(130, 352, 130, 112, 16, metal),
            *_tube(130, 112, 218, 66, 14, metal),
        ]
        out += [*light.ball(130, 112, 11, metal)]
        return out + _cone(218, 66, 52, 120, 150, paint)
    if style == "mother-and-child":
        out += [
            *_foot(170, 84, metal),
            *_tube(170, 352, 170, 150, 16, metal),
            *_tube(170, 250, 236, 200, 12, metal),
        ]
        out += [*_bowl(170, 84, 260, 90, paint), *light.ball(236, 200, 8, metal)]
        return out + _cone(236, 200, 28, 80, 104, paint)
    raise ValueError(f"unknown floor lamp style {style!r}")


# --------------------------------------------------------------------------
# Desk lamps
# --------------------------------------------------------------------------


def _light(paint: str) -> bool:
    """Whether a ``#rrggbb`` paint is light enough that a white mark on it would not show."""
    if not paint.startswith("#"):
        return False
    r, g, b = (int(paint[i : i + 2], 16) for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b > 160


def _charging_pad(cx: float, y: float, paint: str) -> list[str]:
    """The phone-charging coil marked on a desk lamp's base: white on a dark base, ink on a
    light one, so a white lamp's pad still shows."""
    ink = INK if _light(paint) else "#ffffff"
    return [
        f'<ellipse cx="{cx:g}" cy="{y:g}" rx="{r}" ry="{r * 0.28:.1f}" fill="none" stroke="{ink}" stroke-opacity=".75" stroke-width="1.6"/>'
        for r in (14, 24, 34)
    ]


def desk_lamp(
    paint: str, fill: Fill, label: str | None, arm: str = "adjustable", base: str = "round"
) -> list[str]:
    """A desk lamp painted all over in the fill: ``arm`` sets its form, a ``pad`` base marks
    the phone-charging coil. Its base, arms and shade are lit from the upper left."""
    arm = arm.lower()
    dark = _shade(paint, 0.3) if paint.startswith("#") else INK
    out: list[str] = [light.LIGHT]
    if arm == "clamp-on":
        out.append(_path("M28,296 L330,296 L330,332 L28,332 Z", "#c69c6d"))
        out.append(light.wash("M28,296 L330,296 L330,332 L28,332 Z", "sheen"))
        out.append(_line("M48,306 L310,306", 1.2, ' stroke-opacity=".4"'))
        out.append(
            _path(
                "M300,278 L344,278 L344,352 L318,352 L318,334 L330,334 L330,292 L300,292 Z", paint
            )
        )
        out += _rod("M324,352 L324,372", INK, 4)
        out.append(_path("M308,368 L340,368 L340,378 L308,378 Z", dark))
        out += [*_tube(322, 280, 268, 156, 16, paint), *_tube(268, 156, 146, 92, 16, paint)]
        out += [*light.ball(322, 280, 11, dark), *light.ball(268, 156, 12, dark)]
        return out + _cone(146, 92, 112, 112, 150, paint)
    width = 200 if base == "pad" else 176
    cx = 130
    out.append(light.wash_ell(cx + 12, 356, width * 0.66, 18, "spot"))
    out.append(
        f'<ellipse cx="{cx}" cy="348" rx="{width / 2:g}" ry="20" fill="{dark}" stroke="{INK}" stroke-width="{LW}"/>'
    )
    out += light.ball(cx, 338, width / 2, paint, 20)
    if base == "pad":
        out += _charging_pad(cx, 338, paint)
    if arm == "adjustable":
        out += [*_tube(cx, 330, 196, 196, 18, paint), *_tube(196, 196, 290, 126, 18, paint)]
        out += [*light.ball(cx, 330, 11, dark), *light.ball(196, 196, 12, dark)]
        return out + _cone(290, 126, 100, 106, 150, paint)
    if arm == "gooseneck":
        out += _tube(cx, 332, cx, 230, 18, paint)
        neck = f"M{cx},232 C{cx},140 190,76 270,78"
        out += _rod(neck, paint, 16)
        out += [_line(f"M{cx - 9 + t * 3:.0f},{228 - t * 15:.0f} l18,0", 1.0) for t in range(0, 7)]
        head = "M246,64 L356,72 Q370,74 368,90 L362,104 L246,96 Z"
        out.append(_glow("M252,100 L360,106 L392,300 L208,286 Z"))
        out += [_path(head, paint), light.wash(head, "sheen")]
        out.append(_line("M254,96 L358,103", 2.6, "", BULB))
        return out
    raise ValueError(f"unknown desk lamp arm {arm!r}")


# --------------------------------------------------------------------------
# Ceiling lights
# --------------------------------------------------------------------------


def _rose(cx: float, w: float, metal: str) -> str:
    """The ceiling rose (canopy) the light hangs from, against the ceiling line."""
    return _path(
        f"M{cx - w / 2:.1f},34 L{cx + w / 2:.1f},34 L{cx + w / 2 - 6:.1f},48 L{cx - w / 2 + 6:.1f},48 Z",
        metal,
    )


def _ceiling() -> str:
    return _line("M30,34 L370,34", 2.0, ' stroke-opacity=".35"')


def ceiling_light(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "pendant",
    lights: str = "1",
    finish: str = "brass",
) -> list[str]:
    """A ceiling light: ``kind`` sets its form, ``lights`` how many shades or heads it has,
    ``finish`` its rose, rods and arms, the fill its shades. The shades are lit from the upper
    left (:mod:`kit_toy_light`)."""
    metal = finish_color(finish)
    kind, n = kind.lower(), max(1, int(lights))
    out = [light.LIGHT, _ceiling()]
    if kind == "pendant":
        if n == 1:
            out += [_rose(200, 70, metal), *_rod("M200,48 L200,120", INK, 2)]
            return out + _lit_dome(200, 120, 290, 150, paint)
        w = min(124.0, 420 / n)
        xs = [28 + w / 2 + (344 - w) * i / (n - 1) for i in range(n)]
        out.append(
            _path(
                f"M{xs[0] - 22:.1f},34 L{xs[-1] + 22:.1f},34 L{xs[-1] + 16:.1f},48 L{xs[0] - 16:.1f},48 Z",
                metal,
            )
        )
        domes = [
            _lit_dome(x, 120 + 44 * ((i + 1) % 2), w, w * 0.7, paint) for i, x in enumerate(xs)
        ]
        out += [dome[0] for dome in domes]  # every pool of light, under every shade
        for i, x in enumerate(xs):
            out += [
                *_rod(f"M{x:.1f},48 L{x:.1f},{120 + 44 * ((i + 1) % 2)}", INK, 1.6),
                *domes[i][1:],
            ]
        return out
    if kind == "flush":
        body = "M52,40 L348,40 L338,138 Q200,166 62,138 Z"
        out.append(_glow("M80,156 L320,156 L380,330 L20,330 Z"))
        out += [_path(body, paint), light.wash(body, "tube")]
        out.append(
            f'<ellipse cx="200" cy="140" rx="136" ry="16" fill="{_tint(paint, 0.45) if paint.startswith("#") else BULB}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
        )
        out.append(_path("M52,34 L348,34 L348,44 L52,44 Z", metal, LW_DETAIL))
        return out
    if kind == "semi-flush":
        out += [
            _rose(200, 96, metal),
            *_rod("M164,48 L120,120 M236,48 L280,120 M200,48 L200,120", metal, 5),
        ]
        out.append(_glow("M80,220 L320,220 L380,340 L20,340 Z"))
        bowl = "M48,116 L352,116 Q336,232 200,234 Q64,232 48,116 Z"
        out += [_path(bowl, paint), light.wash(bowl, "tube")]
        out.append(
            f'<ellipse cx="200" cy="116" rx="152" ry="15" fill="{_shade(paint, 0.15) if paint.startswith("#") else INK}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
        )
        out += light.ball(200, 118, 7, metal)
        return out
    if kind == "chandelier":
        out += [_rose(200, 70, metal), *_tube(200, 48, 200, 150, 8, metal)]
        body = "M180,150 L220,150 L230,232 Q200,252 170,232 Z"
        out += [_path(body, metal), light.wash(body, "tube")]
        w = min(220.0, 380 / n)
        arms: list[str] = []
        for i in range(n):
            t = i / (n - 1) if n > 1 else 0.5
            x = 28 + w / 2 + (344 - w) * t
            sag = 300 - 40 * math.sin(math.pi * t)
            out.append(
                _glow(
                    f"M{x - w * 0.4:.1f},{sag - 30:.1f} L{x + w * 0.4:.1f},{sag - 30:.1f} L{x + w * 0.56:.1f},{sag + 56:.1f} L{x - w * 0.56:.1f},{sag + 56:.1f} Z"
                )
            )
            arms += _rod(
                f"M200,226 Q{(200 + x) / 2:.1f},{sag + 34:.1f} {x:.1f},{sag - 20:.1f}", metal, 6
            )
            cup = f"M{x - 14:.1f},{sag - 20:.1f} L{x + 14:.1f},{sag - 20:.1f} L{x + 10:.1f},{sag - 36:.1f} L{x - 10:.1f},{sag - 36:.1f} Z"
            arms += [_path(cup, metal, LW_DETAIL), light.wash(cup, "tube")]
            arms += _lit_drum(x, sag - 30 - w * 0.8, w * 0.56, w * 0.9, w * 0.8, paint)
        out += arms
        return out
    if kind == "spotlight bar":
        bar = "M40,36 L360,36 L360,60 L40,60 Z"
        out += [_path(bar, metal), light.wash(bar, "tube")]
        w = min(120.0, 300 / n)
        for i in range(n):
            x = 40 + 320 * (i + 0.5) / n
            tilt = -18 + 36 * (i / (n - 1)) if n > 1 else 0
            out += _rod(f"M{x:.1f},60 L{x:.1f},84", metal, 5)
            out.append(f'<g transform="rotate({tilt:.1f} {x:.1f} 88)">')
            out.append(
                _glow(
                    f"M{x - w * 0.42:.1f},196 L{x + w * 0.42:.1f},196 L{x + w:.1f},340 L{x - w:.1f},340 Z"
                )
            )
            can = f"M{x - w / 2:.1f},84 L{x + w / 2:.1f},84 L{x + w / 2 + 2:.1f},196 L{x - w / 2 - 2:.1f},196 Z"
            out += [_path(can, paint), light.wash(can, "tube")]
            out.append(
                f'<ellipse cx="{x:.1f}" cy="196" rx="{w / 2 + 2:.1f}" ry="7" fill="{BULB}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            )
            out.append("</g>")
        return out
    raise ValueError(f"unknown ceiling light kind {kind!r}")


# --------------------------------------------------------------------------
# Wall lights
# --------------------------------------------------------------------------


def _plate(x: float, y: float, w: float, h: float, metal: str) -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{min(w, h) / 2:g}" fill="{metal}" stroke="{INK}" stroke-width="{LW}"/>'


def _plug(out: list[str], x: float, y: float) -> None:
    """A fabric cable looping down from (x, y) to a three-pin plug: a plug-in light."""
    out += _rod(
        f"M{x:.1f},{y:.1f} C{x - 10:.1f},{y + 120:.1f} {x + 140:.1f},{y + 90:.1f} {x + 150:.1f},{y + 150:.1f}",
        "#efe6cf",
        3,
    )
    out.append(
        f'<rect x="{x + 138:.1f}" y="{y + 150:.1f}" width="24" height="28" rx="4" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )
    out.append(
        _line(
            f"M{x + 144:.1f},{y + 178:.1f} l0,8 M{x + 156:.1f},{y + 178:.1f} l0,8 M{x + 150:.1f},{y + 150:.1f} l0,-6",
            2.4,
        )
    )


def _battery(out: list[str], x: float, y: float) -> None:
    """A cordless light's charge marks: a battery with three bars and its USB-C port."""
    out.append(
        f'<rect x="{x:g}" y="{y:g}" width="34" height="16" rx="3" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )
    out.append(f'<rect x="{x + 34:g}" y="{y + 5:g}" width="4" height="6" fill="{INK}"/>')
    out += [
        f'<rect x="{x + 4 + 10 * i:g}" y="{y + 4:g}" width="7" height="8" fill="#5fae5a"/>'
        for i in range(3)
    ]


def wall_light(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "sconce",
    power: str = "hardwired",
    finish: str = "brass",
) -> list[str]:
    """A wall light seen from the side or the front: ``kind`` sets its form, ``power`` adds a
    plug-in cable or a cordless light's battery, ``finish`` its plate and arm, the fill its shade.
    Its shade, plate and arm are lit from the upper left (:mod:`kit_toy_light`)."""
    metal = finish_color(finish)
    kind, power = kind.lower(), power.lower()
    out: list[str] = [light.LIGHT, _line("M40,30 L40,370", 2.0, ' stroke-opacity=".35"')]
    if kind == "sconce":
        out += [_plate(40, 136, 44, 150, metal), light.wash_rect(40, 136, 44, 150, "tube", 22)]
        out += _rod("M84,226 C140,226 190,214 212,168", metal, 8)
        out += light.ball(212, 168, 8, metal)
        out.append(_glow("M140,40 L300,40 L340,28 L100,28 Z"))
        out.append(_glow("M130,240 L294,240 L340,350 L84,350 Z"))
        out += _lit_drum(212, 40, 160, 210, 200, paint)
        cable_at = (62, 286)
    elif kind == "swing arm":
        out += [_plate(40, 110, 40, 130, metal), light.wash_rect(40, 110, 40, 130, "tube", 20)]
        out += [*_tube(80, 176, 130, 176, 10, metal), *_tube(130, 176, 236, 120, 10, metal)]
        out += [*light.ball(130, 176, 9, metal)]
        out += _cone(236, 120, 44, 136, 190, paint)
        cable_at = (60, 240)
    elif kind == "picture light":
        out.append(
            f'<rect x="92" y="150" width="236" height="190" fill="#8a6a4a" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out.append(
            f'<rect x="108" y="166" width="204" height="158" fill="#cfe0e8" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
        )
        out.append(
            _path(
                "M108,290 L160,236 L196,270 L246,214 L312,284 L312,324 L108,324 Z",
                "#7f9f6f",
                LW_DETAIL,
            )
        )
        out.append(_glow("M100,106 L320,106 L328,220 L92,220 Z"))
        out.append(_plate(190, 96, 40, 40, metal))
        out += _rod("M210,116 L210,86", metal, 5)
        hood = "M96,70 L324,70 Q334,70 330,84 L318,108 L102,108 L90,84 Q86,70 96,70 Z"
        out += [_path(hood, paint), light.wash(hood, "sheen")]
        out.append(_line("M108,102 L312,102", 2.6, "", BULB))
        cable_at = (210, 136)
    else:
        raise ValueError(f"unknown wall light kind {kind!r}")
    if power == "plug-in":
        _plug(out, *cable_at)
    elif power == "rechargeable":
        _battery(out, 300, 336)
    return out


# --------------------------------------------------------------------------
# Lampshades
# --------------------------------------------------------------------------

#: Sheet units per centimetre: a 50 cm shade spans 300 of the 400-unit sheet.
PX_PER_CM = 6.0
#: The fixed fitting every shade is drawn against: a 4 cm bulb holder ring.
FITTING_CM = 4.0
#: form (the attribute ``shape``) -> (top width, height), each as a share of the bottom diameter.
SHADE_FORMS = {
    "drum": (1.0, 0.62), "empire": (0.5, 0.72), "tapered": (0.72, 0.66),
    "scalloped": (0.6, 0.7), "pleated": (0.55, 0.72),
}  # fmt: skip


def lampshade(
    paint: str, fill: Fill, label: str | None, form: str = "drum", diameter_cm: str = "30"
) -> list[str]:
    """A shade alone, its bottom ``diameter_cm`` drawn to scale beside a fixed fitting ring and
    dimensioned underneath: a 40 cm drum is visibly larger than a 25 cm one."""
    form = form.lower()
    top_share, h_share = SHADE_FORMS[form]
    d = float(diameter_cm) * PX_PER_CM
    w_top, h = d * top_share, d * h_share
    cx, bottom = 200.0, 300.0
    top = bottom - h
    out: list[str] = []
    if form == "scalloped":
        x0, x1 = cx - w_top / 2, cx + w_top / 2
        b0, b1 = cx - d / 2, cx + d / 2
        n = max(5, round(d / 34))
        step = (b1 - b0) / n
        hem = " ".join(
            f"Q{b1 - step * (i + 0.5):.1f},{bottom + 16:.1f} {b1 - step * (i + 1):.1f},{bottom:.1f}"
            for i in range(n)
        )
        out.append(
            _path(f"M{x0:.1f},{top:.1f} L{x1:.1f},{top:.1f} L{b1:.1f},{bottom:.1f} {hem} Z", paint)
        )
        out.append(
            _line(
                f"M{x0 + 2:.1f},{top + 6:.1f} L{x1 - 2:.1f},{top + 6:.1f}",
                1.2,
                ' stroke-opacity=".6"',
            )
        )
    else:
        out += _drum(cx, top, w_top, d, h, paint)
    if form == "pleated":
        n = max(8, round(d / 14))
        for i in range(1, n):
            t = i / n
            xt, xb = cx - w_top / 2 + w_top * t, cx - d / 2 + d * t
            out.append(
                _line(
                    f"M{xt:.1f},{top + 2:.1f} L{xb:.1f},{bottom - 2:.1f}",
                    1.1,
                    ' stroke-opacity=".45"',
                )
            )
    ring = FITTING_CM * PX_PER_CM / 2
    out.append(
        f'<ellipse cx="{cx:g}" cy="{top:.1f}" rx="{w_top / 2:.1f}" ry="{max(4.0, w_top * 0.08):.1f}" fill="{_shade(paint, 0.35) if paint.startswith("#") else INK}" fill-opacity=".55" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )
    out.append(
        _line(
            f"M{cx - w_top / 2 + 4:.1f},{top:.1f} L{cx - ring:.1f},{top:.1f} M{cx + ring:.1f},{top:.1f} L{cx + w_top / 2 - 4:.1f},{top:.1f}",
            1.6,
            "",
            "#9aa0a6",
        )
    )
    out.append(
        f'<ellipse cx="{cx:g}" cy="{top:.1f}" rx="{ring:.1f}" ry="{ring * 0.4:.1f}" fill="#d5dbe0" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )
    dim = bottom + 34
    out.append(
        _line(
            f"M{cx - d / 2:.1f},{dim:.1f} L{cx + d / 2:.1f},{dim:.1f} M{cx - d / 2:.1f},{dim - 8:.1f} L{cx - d / 2:.1f},{dim + 8:.1f} M{cx + d / 2:.1f},{dim - 8:.1f} L{cx + d / 2:.1f},{dim + 8:.1f}",
            1.4,
        )
    )
    out.append(f'<rect x="{cx - 34:g}" y="{dim - 11:.1f}" width="68" height="22" fill="#ffffff"/>')
    out.append(_word(f"{diameter_cm} cm", cx, dim, 64, 16))
    return out


# --------------------------------------------------------------------------
# Light bulbs (gen#498)
# --------------------------------------------------------------------------

#: A bulb's light by color temperature in kelvin: amber at 2700K to a pale blue-white at 6500K.
KELVIN_LIGHT = {2700: "#ffcf8a", 3000: "#ffdfa8", 4000: "#fff1d2", 6500: "#dcebff"}
#: A bulb's fitting -> (how its cap is made, the cap's width).
CAPS = {"E27": ("screw", 46), "E14": ("screw", 32), "B22": ("bayonet", 46), "GU10": ("pins", 0)}
#: The glass of each form, as a closed path from the top of the sheet's bulb to its neck.
_ENVELOPES = {
    "gls": "M200,58 C128,58 108,132 138,190 C156,224 164,236 164,262 L236,262 C236,236 244,224 262,190 C292,132 272,58 200,58 Z",
    "candle": "M200,48 C216,88 248,118 248,170 C248,214 234,250 234,262 L166,262 C166,250 152,214 152,170 C152,118 184,88 200,48 Z",
}  # fmt: skip


def kelvin_light(kelvin: str) -> str:
    """The color a bulb of ``kelvin`` K glows; an unknown temperature is a refused drawing."""
    try:
        return KELVIN_LIGHT[int(kelvin)]
    except (KeyError, ValueError):
        raise ValueError(
            f"unknown color temperature {kelvin!r}; one of {sorted(KELVIN_LIGHT)}"
        ) from None


def _cap(fitting: str, paint: str) -> list[str]:
    """The metal cap under a bulb's glass: a screw thread, a bayonet with two lugs, or two pins."""
    try:
        kind, w = CAPS[fitting.upper()]
    except KeyError:
        raise ValueError(f"unknown bulb fitting {fitting!r}; one of {sorted(CAPS)}") from None
    metal = "#c3c7cc"
    if kind == "pins":
        out = [_path("M168,262 L232,262 L232,296 L168,296 Z", metal)]
        out += [
            _path(f"M{x - 5},296 L{x + 5},296 L{x + 5},326 L{x - 5},326 Z", "#9aa0a6")
            for x in (182, 218)
        ]
        out.append(f'<circle cx="200" cy="262" r="2.5" fill="{INK}"/>')
        return out
    top, h = 262, 64
    out = [
        _path(
            f"M{200 - w / 2:g},{top} L{200 + w / 2:g},{top} L{200 + w / 2:g},{top + h} L{200 - w / 2:g},{top + h} Z",
            metal,
        )
    ]
    if kind == "screw":
        out += [
            _line(f"M{200 - w / 2:g},{top + y} L{200 + w / 2:g},{top + y + 5}", 1.8)
            for y in (12, 24, 36, 48)
        ]
        out.append(
            _path(
                f"M{200 - 9},{top + h} L{200 + 9},{top + h} L{200 + 6},{top + h + 9} L{200 - 6},{top + h + 9} Z",
                "#9aa0a6",
            )
        )
    else:
        out += [
            _path(
                f"M{x0},{top + 38} L{x1},{top + 38} L{x1},{top + 48} L{x0},{top + 48} Z", "#9aa0a6"
            )
            for x0, x1 in ((200 - w / 2 - 8, 200 - w / 2), (200 + w / 2, 200 + w / 2 + 8))
        ]
        out.append(_line(f"M{200 - w / 2:g},{top + 12} L{200 + w / 2:g},{top + 12}", 1.8))
        out.append(
            _path(
                f"M{200 - 9},{top + h} L{200 + 9},{top + h} L{200 + 6},{top + h + 9} L{200 - 6},{top + h + 9} Z",
                "#9aa0a6",
            )
        )
    return out


def light_bulb(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "gls",
    fitting: str = "E27",
    kelvin: str = "3000",
) -> list[str]:
    """An LED bulb: the glass in the fill, lit in the color of its ``kelvin`` K, on the cap of its
    ``fitting``. ``form`` is the glass (``gls`` pear, ``candle`` flame tip, ``spot`` reflector)."""
    form = form.lower()
    light = kelvin_light(kelvin)
    out: list[str] = []
    if form == "spot":
        out.append(
            f'<ellipse cx="200" cy="150" rx="118" ry="104" fill="{light}" fill-opacity=".45"/>'
        )
        out.append(_path("M118,150 L282,150 L236,262 L164,262 Z", paint))
        out.append(
            f'<ellipse cx="200" cy="150" rx="82" ry="20" fill="{light}" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out.append('<ellipse cx="200" cy="150" rx="34" ry="8" fill="#ffffff" fill-opacity=".7"/>')
        out += _cap(fitting, paint)
    else:
        try:
            glass = _ENVELOPES[form]
        except KeyError:
            raise ValueError(
                f"unknown bulb form {form!r}; one of {sorted([*_ENVELOPES, 'spot'])}"
            ) from None
        out.append(
            f'<ellipse cx="200" cy="150" rx="118" ry="112" fill="{light}" fill-opacity=".45"/>'
        )
        out.append(_path(glass, paint))
        out.append(_path(glass, light, 1.0, ' fill-opacity=".7"'))
        out.append(_line("M170,92 Q150,128 160,168", 5, ' stroke-opacity=".6"', "#ffffff"))
        out += _cap(fitting, paint)
    out.append(_word(f"{kelvin}K", 200, 368, 120, 22))
    return out


register(
    {"floor_lamp": floor_lamp, "desk_lamp": desk_lamp, "ceiling_light": ceiling_light,
     "wall_light": wall_light, "lampshade": lampshade, "light_bulb": light_bulb},
)  # fmt: skip


# --------------------------------------------------------------------------
# Table lamps (drawn through kit_home.table_lamp)
# --------------------------------------------------------------------------


def styled_table_lamp(
    paint: str, fill: Fill, style: str, shade_color_name: str, power: str
) -> list[str]:
    """A table lamp by ``style``: the base takes the fill (the record's color is the base's),
    the shade ``shade_color_name``; ``power`` draws a cable and plug or a cordless battery."""
    style, power = style.lower(), power.lower()
    shade = shade_color(shade_color_name)
    dark = _shade(paint, 0.3) if paint.startswith("#") else INK
    out: list[str] = []
    if power == "plug-in":
        out += _rod("M236,346 Q300,356 318,334 Q332,310 352,324", "#efe6cf", 2.4)
        out.append(
            f'<rect x="346" y="318" width="16" height="22" rx="3" fill="#ffffff" stroke="{INK}" stroke-width="1.4" transform="rotate(30 354 329)"/>'
        )
    if style == "mushroom":
        out.append(_path("M176,336 L224,336 L214,200 L186,200 Z", paint))
        out.append(
            f'<ellipse cx="200" cy="340" rx="58" ry="12" fill="{dark}" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out.append(_glow("M120,198 L280,198 L310,250 L90,250 Z"))
        out += _dome(200, 96, 200, 108, shade)[1:]
    elif style == "ceramic":
        base = "M200,206 C150,206 140,262 156,296 C166,318 176,326 172,338 L228,338 C224,326 234,318 244,296 C260,262 250,206 200,206 Z"
        out += [
            _line("M200,186 L200,208", 6),
            _path(base, paint),
            _highlight("M168,236 Q156,262 166,290", 6, 0.4),
        ]
        out.append(
            f'<rect x="158" y="336" width="84" height="14" rx="4" fill="{dark}" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out += _drum(200, 62, 108, 188, 124, shade)
    elif style == "bedside":
        out.append(_path("M184,338 L216,338 L212,196 L188,196 Z", paint))
        out.append(
            f'<rect x="150" y="334" width="100" height="16" rx="5" fill="{dark}" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out += _drum(200, 96, 140, 140, 100, shade)
    elif style == "touch":
        out.append(
            _path("M168,340 C150,300 186,250 192,196 L208,196 C214,250 250,300 232,340 Z", paint)
        )
        out.append(
            f'<ellipse cx="200" cy="342" rx="60" ry="10" fill="{dark}" stroke="{INK}" stroke-width="{LW}"/>'
        )
        out += [
            f'<circle cx="200" cy="{y}" r="{r}" fill="none" stroke="#ffffff" stroke-opacity=".8" stroke-width="1.6"/>'
            for y, r in ((296, 8), (296, 14))
        ]
        out += _drum(200, 80, 120, 176, 116, shade)
    else:
        raise ValueError(f"unknown table lamp style {style!r}")
    if power == "rechargeable":
        _battery(out, 262, 322)
    return out
