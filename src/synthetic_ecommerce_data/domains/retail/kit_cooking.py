"""Cooking appliance shapes for the retail drawing kit (#1116): range cookers, built-in ovens, hobs and
cooker hoods.

Each shape is drawn in the kit's ink with the record's fill on the body, so a black range and a
red one are one drawing in two fills; an induction or ceramic hob is black glass whatever the
finish. The range, the oven and the hob are drawn lit and shaded (#1549): their fronts, handles and
glass take the light of :mod:`appliance_finish`, their wood and knobs that of :mod:`wood_finish`.

=============  ============================================================  ==================
shape          draws                                                         params
=============  ============================================================  ==================
range_cooker   a freestanding range seen front on, its hob on top: gas       kind, width, ovens
               burners with pan supports and knobs (dual fuel) or flat black
               zones and a touch strip (induction); 90, 100 or 110 cm wide,
               two or three oven doors with glass, a drawer at its foot
built_in_oven  an oven in a wood housing: one door (single) or two stacked   kind
               (double), each with glass and a handle
hob            a hob seen from above on a worktop: outlined zones on black   kind, width, zones
               glass (induction), ringed zones (ceramic) or burners under
               a grid (gas); 60 to 90 cm wide, its zones as many as it has
cooker_hood    a cooker hood seen front on: a chimney and a flared canopy    kind, width
               (chimney) or a slim hood under a wall cabinet (integrated),
               filters and lamps below; 50 to 100 cm wide
=============  ============================================================  ==================

Every params value is a string and every param has a default, so each shape draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import appliance_finish as finish
from synthetic_ecommerce_data.domains.retail import wood_finish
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
from synthetic_ecommerce_data.domains.retail.kit_appliances import (
    BLACK,
    STEEL,
    STEEL_DARK,
    WATER,
    WOOD,
    _circle,
    _int,
    _rect,
    _shadow,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

_FLOOR = 352
_RING = "#c8463a"  # a ceramic zone's heating ring
_ZONE = "#8f989f"  # an induction zone's printed outline
IRON = "#1d1d21"  # the cast iron of a pan support
#: The light only a cooking appliance has: a lamp in an oven, the glow of a radiant zone, the
#: light on a burner's cap.
_GLOW = (
    "<defs>"
    '<linearGradient id="cook-lamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb45c" stop-opacity=".42"/><stop offset="1" stop-color="#ffb45c" stop-opacity=".04"/></linearGradient>'
    '<radialGradient id="cook-heat"><stop offset="0" stop-color="#ff5a3c" stop-opacity=".5"/><stop offset="1" stop-color="#c8463a" stop-opacity=".12"/></radialGradient>'
    '<radialGradient id="cook-cap" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffffff" stop-opacity=".5"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="#000000" stop-opacity=".3"/></radialGradient>'
    "</defs>"
)


def _zone(cx: float, cy: float, rx: float, ry: float, heat: bool) -> list[str]:
    """A cooking zone printed on black glass, the glass showing through: a ceramic one glows red
    over its radiant rings, an induction one is a fine outline with a cross at its middle."""
    def ring(k: float, width: float, extra: str = "") -> str:
        ink = _RING if heat else _ZONE
        return f'<ellipse{extra} cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx * k:.1f}" ry="{ry * k:.1f}" fill="none" stroke="{ink}" stroke-width="{width:g}"/>'

    if heat:
        glow = f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#cook-heat)"/>'
        return [glow, ring(1, 2.6, ' class="zone"'), ring(0.78, 1.4), ring(0.56, 1.4), ring(0.34, 1.4)]
    a, b = rx * 0.22, ry * 0.22
    return [
        ring(1, 1.8, ' class="zone"'),
        ring(0.82, 0.8),
        _line(f"M{cx - a:.1f},{cy:.1f} L{cx + a:.1f},{cy:.1f} M{cx:.1f},{cy - b:.1f} L{cx:.1f},{cy + b:.1f}", 1.4, "", _ZONE),
    ]


def _burner(cx: float, cy: float, rx: float, ry: float) -> list[str]:
    """A gas burner: a dark spill ring, a steel crown and a cast-iron cap that catches the light."""
    def disk(k: float, up: float, fill: str, width: float = 0, extra: str = "") -> str:
        return f'<ellipse{extra} cx="{cx:.1f}" cy="{cy - up:.1f}" rx="{rx * k:.1f}" ry="{ry * k:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width:g}"/>'

    rise = ry * 0.12
    # The burner's own shade on the hob, which turns with it: a path, as a dark translucent
    # ellipse is read as the product's ground shadow (#1182).
    sx, sy = rx * 1.08, ry * 1.08
    arc = f"a{sx:.1f},{sy:.1f} 0 1 0"
    return [
        f'<path d="M{cx + 1.5 - sx:.1f},{cy + 2.5:.1f} {arc} {2 * sx:.1f},0 {arc} {-2 * sx:.1f},0 Z" fill="#000000" fill-opacity=".3"/>',
        disk(1, 0, "url(#wood-ball)", LW_DETAIL, ' class="burner"'),
        disk(0.72, rise, BLACK, 1),
        disk(0.72, rise, "url(#cook-cap)"),
    ]


def _iron(d: str, width: float) -> list[str]:
    """Cast-iron pan supports along ``d``: their shadow, the bar and the light on its top."""
    cast = _line(d, width, ' stroke-opacity=".28"', "#000000")
    return [
        f'<g transform="translate(2,3)">{cast}</g>',
        _line(d, width, "", IRON),
        _highlight(d, width * 0.28, 0.32),
    ]


def _window(x: float, y: float, w: float, h: float) -> list[str]:
    """An oven door's window: dark glass set into the door, the racks behind it, the room's light
    lying across it."""
    out = [_rect(x, y, w, h, BLACK, 5, LW_DETAIL, ' class="window"')]
    ix, iy, iw, ih = x + 6, y + 6, w - 12, h - 12
    out += [finish.shade(ix, iy, iw, ih, 0.5, 3), f'<rect x="{ix:.1f}" y="{iy:.1f}" width="{iw:.1f}" height="{ih:.1f}" rx="3" fill="url(#cook-lamp)"/>']
    for at in (0.42, 0.72):
        rack = iy + ih * at
        teeth = " ".join(f"M{ix + 4 + i * 7:.1f},{rack:.1f} l0,3.5" for i in range(int((iw - 8) // 7) + 1))
        out.append(_line(f"M{ix + 2:.1f},{rack:.1f} L{ix + iw - 2:.1f},{rack:.1f} {teeth}", 1.3, ' stroke-opacity=".55"', STEEL))
    band = min(w * 0.3, 44)
    out.append(_lit(f"M{x + w * 0.2:.1f},{y + 2:.1f} l{band:.1f},0 L{x + 2 + band * 0.7:.1f},{y + h - 2:.1f} L{x + 2:.1f},{y + h - 2:.1f} L{x + 2:.1f},{y + h * 0.75:.1f} Z", 0.16))
    out.append(_lit(f"M{x + w * 0.2 + band * 1.25:.1f},{y + 2:.1f} l{band * 0.25:.1f},0 L{x + band:.1f},{y + h - 2:.1f} L{x + band * 0.75:.1f},{y + h - 2:.1f} Z", 0.13))
    edge = f"M{x + 5:.1f},{y + h + 1.6:.1f} L{x + w - 4:.1f},{y + h + 1.6:.1f}"
    return [*out, finish.light(x, y, w, h, "la-glass", 5), _highlight(edge, 1.6, 0.6)]


def _oven_door(x: float, y: float, w: float, h: float, paint: str, fill: Fill) -> list[str]:
    """An oven door standing proud of its body: the finish, a bar handle and a window under it."""
    out = [finish.shade(x + 2, y + 3, w, h, 0.25, 5), *finish.front(x, y, w, h, paint, fill)]
    out += _window(x + 13, y + 31, w - 26, h - 45)
    return [*out, *finish.level_handle(x + 9, y + 11, w - 18, 9)]


def _knob(cx: float, cy: float, r: float) -> str:
    """A steel control knob with its pointer, on the front or the hob it turns on."""
    return f'<g class="knob">{"".join(wood_finish.knob(cx, cy, r))}{_line(f"M{cx:.1f},{cy - r + 1.5:.1f} L{cx:.1f},{cy - 1:.1f}", 1.8)}</g>'


def _range_top(x: float, top: float, w: float, kind: str, burners: int, paint: str, fill: Fill) -> list[str]:
    """The hob of a range, seen a little from above, between its upstand and the front edge."""
    back, y = 16.0, top - 46
    plate = f"M{x + back:.1f},{y:.1f} L{x + w - back:.1f},{y:.1f} L{x + w:.1f},{top:.1f} L{x:.1f},{top:.1f} Z"
    out = finish.surface(x + back, y - 16, w - 2 * back, 18, paint, fill, 3, LW_DETAIL)
    if kind == "induction":
        out += [_path(plate, BLACK), f'<path d="{plate}" fill="url(#la-glass)"/>']
        for i in range(4):
            out += _zone(x + w * (0.17 + i * 0.22), top - (17 if i % 3 == 0 else 26), 25, 10.5, False)
        return [*out, _lit(f"M{x + w * 0.62:.1f},{y + 2:.1f} l30,0 l-22,42 l-34,0 Z", 0.16), _highlight(f"M{x + 6:.1f},{top - 2:.1f} L{x + w - 6:.1f},{top - 2:.1f}", 2, 0.6)]
    out += [_path(plate, _tint(fill.base, 0.12)), f'<path d="{plate}" fill="url(#la-sheen)"/>', f'<path d="{plate}" fill="url(#la-fall)"/>']
    step = (w - 2 * back) / burners
    for i in range(burners):
        cx = x + back + step * (i + 0.5)
        out += _burner(cx, top - 18, 17, 7.5)
        # a pan support stands over each burner on its four feet
        a = step / 2 - 4
        out += _iron(f"M{cx - a:.1f},{top - 10:.1f} L{cx - a + 4:.1f},{top - 33:.1f} L{cx + a - 4:.1f},{top - 33:.1f} L{cx + a:.1f},{top - 10:.1f} Z M{cx - a + 2:.1f},{top - 21:.1f} L{cx - 9:.1f},{top - 21:.1f} M{cx + 9:.1f},{top - 21:.1f} L{cx + a - 2:.1f},{top - 21:.1f}", 4)
    return out


def range_cooker(paint: str, fill: Fill, label: str | None, kind: str = "dual_fuel", width: str = "90", ovens: str = "2") -> list[str]:
    """A range cooker; see the module table."""
    cm = _int(width, 90)
    w = {100: 298.0, 110: 326.0}.get(cm, 270.0)
    x, top, foot = 200 - w / 2, 112.0, _FLOOR - 13.0
    n = max(1, min(3, _int(ovens, 2)))
    out = [finish.LIGHT, wood_finish.DEFS, _GLOW, _shadow(200, _FLOOR + 3, w * 0.58)]
    out += [_rect(at, foot - 4, 20, 17, BLACK, 3, 1) for at in (x + 10, x + w - 30)]
    out += finish.plinth(x + 34, foot - 4, w - 68, 12, fill)
    out += _range_top(x, top, w, kind, 5 if cm >= 100 else 4, paint, fill)
    out.append(_rect(x, top, w, foot - top, _shade(fill.base, 0.5), 5, LW, ' class="body"'))
    # the control strip: knobs for gas, a touch strip for induction
    out += finish.surface(x, top, w, 34, paint, fill, 4)
    if kind == "induction":
        out += finish.glass(x + w * 0.2, top + 8, w * 0.6, 18, 4)
        out += [_circle(x + w * (0.25 + i * 0.05), top + 17, 2.6, WATER, 0) for i in range(4)]
        out.append(_line(f"M{x + w * 0.6:.1f},{top + 17:.1f} L{x + w * 0.74:.1f},{top + 17:.1f}", 2.4, "", WATER))
    else:
        out += [_knob(x + w * (0.12 + i * 0.152), top + 17, 9.5) for i in range(6)]
    # the oven doors side by side, the widest first, and the storage drawer at the foot
    dy, drawer = top + 38, 40.0
    dh = foot - drawer - 5 - dy
    widths = (1.0,) if n == 1 else (0.58, 0.42) if n == 2 else (0.4, 0.3, 0.3)
    cx = x + 3
    for part in widths:
        dw = (w - 6 - 4 * (n - 1)) * part
        out += _oven_door(cx, dy, dw, dh, paint, fill)
        cx += dw + 4
    out += finish.front(x + 3, foot - drawer - 1, w - 6, drawer, paint, fill)
    return [*out, *finish.level_handle(200 - w * 0.2, foot - drawer + 10, w * 0.4, 9)]


def built_in_oven(paint: str, fill: Fill, label: str | None, kind: str = "single") -> list[str]:
    """A built-in oven in its wood housing: one door, or two stacked for a double."""
    double = kind == "double"
    x, y, w = 78.0, 34.0, 244.0
    out = [finish.LIGHT, wood_finish.DEFS, _GLOW, _shadow(200, _FLOOR + 2, 146)]
    out += [_rect(x + 8, _FLOOR - 14, w - 16, 14, _shade(WOOD, 0.6), 1, LW_DETAIL), _rect(x, y, w, _FLOOR - 12 - y, WOOD, 4)]
    out += [wood_finish.upright_grain(at, y, 14, _FLOOR - 12 - y, WOOD, i) for i, at in enumerate((x, x + w - 14))]
    # the housing: a drawer under the oven, and over a single one the foot of the cupboard above
    top, foot = (y + 12, 312.0) if double else (y + 50, 284.0)
    if not double:
        out += wood_finish.panel(x + 5, y + 5, w - 10, 38, WOOD, "cabinet", 3)
        out += wood_finish.handle(200, y + 33, 64)
    out += wood_finish.panel(x + 5, foot + 8, w - 10, _FLOOR - 26 - foot, WOOD, "cabinet", 4)
    if not double:
        out += wood_finish.handle(200, foot + 24, 64)
    out.append(wood_finish.sheen(x, y, w, _FLOOR - 12 - y, 4))
    # the oven: its frame stands proud of the housing, the controls over the doors
    ox, ow = x + 14, w - 28
    out += [finish.shade(ox + 3, top + 4, ow, foot - top, 0.32, 5), _rect(ox, top, ow, foot - top, _shade(fill.base, 0.5), 5, LW, ' class="body"')]
    strip = 28.0 if double else 36.0
    out += finish.surface(ox, top, ow, strip, paint, fill, 4)
    mid = top + strip / 2
    out += finish.glass(200 - 40, mid - 9, 80, 18, 4)
    out.append(_line(f"M184,{mid:.1f} L216,{mid:.1f}", 2.6, ' stroke-dasharray="6 4"', WATER))
    out += [_knob(at, mid, 9.0 if double else 11.0) for at in (ox + 30, ox + ow - 30)]
    first = top + strip + 3
    if not double:
        return [*out, *_oven_door(ox + 3, first, ow - 6, foot - 3 - first, paint, fill)]
    cut = first + (foot - 3 - first) * 0.43
    return [*out, *_oven_door(ox + 3, first, ow - 6, cut - 2 - first, paint, fill), *_oven_door(ox + 3, cut + 2, ow - 6, foot - 5 - cut, paint, fill)]


def _zones(n: int) -> list[tuple[float, float, float]]:
    """Where a hob's zones sit on a 0..1 plate, and each one's size: (x, y, r)."""
    if n <= 2:
        return [(0.3, 0.5, 0.3), (0.7, 0.5, 0.22)][:n]
    if n == 3:
        return [(0.25, 0.3, 0.2), (0.25, 0.72, 0.16), (0.7, 0.5, 0.28)]
    four = [(0.25, 0.28, 0.18), (0.25, 0.72, 0.2), (0.75, 0.28, 0.2), (0.75, 0.72, 0.16)]
    if n == 4:
        return four
    return [(0.16, 0.28, 0.14), (0.16, 0.72, 0.16), (0.5, 0.5, 0.22), (0.84, 0.28, 0.16), (0.84, 0.72, 0.14)]


def _worktop() -> list[str]:
    """The wood worktop a hob lies in, seen from above: grained boards with a lit front edge."""
    out = ['<rect x="28" y="84" width="352" height="256" rx="6" fill="#000000" fill-opacity=".2"/>', _rect(24, 78, 352, 256, WOOD, 5)]
    out += [wood_finish.grain(24, 78 + i * 64, 352, 64, WOOD, i) for i in range(4)]
    out += [_line(f"M26,{at} L374,{at}", 1.2, ' stroke-opacity=".3"') for at in (142, 206, 270)]
    return [*out, wood_finish.sheen(24, 78, 352, 256, 5), _highlight("M30,81.5 L370,81.5", 2.2, 0.5), finish.shade(24, 324, 352, 10, 0.18, 4)]


def _grates(x: float, y: float, w: float, h: float, spots: list[tuple[float, float, float]]) -> list[str]:
    """The pan supports of a gas hob: one iron frame over each column of burners, with four
    fingers that reach in over each burner."""
    out: list[str] = []
    columns = sorted({cx for cx, _, _ in spots})
    half = w / len(columns) / 2 - 4
    for i, middle in enumerate(columns):
        fx = x + w * (i + 0.5) / len(columns)
        d = f"M{fx - half:.1f},{y:.1f} L{fx + half:.1f},{y:.1f} L{fx + half:.1f},{y + h:.1f} L{fx - half:.1f},{y + h:.1f} Z"
        for cx, cy, r in spots:
            if cx != middle:
                continue
            gap, reach = r * 0.55, min(r * 1.9, cy - y, y + h - cy)
            d += f" M{fx - half:.1f},{cy:.1f} L{cx - gap:.1f},{cy:.1f} M{cx + gap:.1f},{cy:.1f} L{fx + half:.1f},{cy:.1f}"
            d += f" M{cx:.1f},{cy - reach:.1f} L{cx:.1f},{cy - gap:.1f} M{cx:.1f},{cy + gap:.1f} L{cx:.1f},{cy + reach:.1f}"
        out += _iron(d, 5.5)
    return out


def hob(paint: str, fill: Fill, label: str | None, kind: str = "induction", width: str = "60", zones: str = "4") -> list[str]:
    """A hob from above on a worktop: induction, ceramic or gas; see the module table."""
    cm = _int(width, 60)
    w = 236 + (max(60, min(90, cm)) - 60) * 2.6
    x, y, h = 200 - w / 2, 102.0, 206.0
    gas = kind == "gas"
    places = _zones(max(2, min(5, _int(zones, 4))))
    out = [finish.LIGHT, wood_finish.DEFS, _GLOW, *_worktop(), finish.shade(x + 3, y + 6, w + 3, h + 2, 0.34, 9)]
    if gas:
        out += finish.surface(x, y, w, h, paint, fill, 8, LW, ' class="body"')
        out.append(_highlight(f"M{x + 7:.1f},{y + 4:.1f} L{x + w - 7:.1f},{y + 4:.1f}", 2.2, 0.75))
        # the burners lie over a strip of knobs, one for each
        bx, by, bw, bh = x + 10, y + 11, w - 20, h - 50
        spots = [(bx + bw * zx, by + bh * zy, bh * zr * 0.72) for zx, zy, zr in places]
        for cx, cy, r in spots:
            out += _burner(cx, cy, r, r)
        out += _grates(bx, by, bw, bh, spots)
        gap = min(34.0, w / (len(places) + 1))
        return [*out, *(_knob(200 + (i - (len(places) - 1) / 2) * gap, y + h - 19, 10) for i in range(len(places)))]
    out += [_rect(x, y, w, h, BLACK, 8, LW, ' class="body"'), finish.light(x, y, w, h, "la-glass", 8)]
    plate = h - 26
    for zx, zy, zr in places:
        r = plate * zr * 1.08
        out += _zone(x + w * zx, y + 4 + plate * zy, r, r, kind == "ceramic")
    # the touch strip at the front edge, then the room's light across the glass and its bevel
    mid = y + h - 15
    out += [_circle(200 + (i - 2.5) * 13, mid, 3.4, _ZONE, 0) for i in range(6) if i not in (2, 3)]
    out.append(_line(f"M194,{mid - 4} l0,8 M200,{mid - 4} l0,8 M206,{mid - 4} l0,8", 2, "", _RING))
    out.append(_lit(f"M{x + w * 0.56:.1f},{y + 3:.1f} L{x + w * 0.8:.1f},{y + 3:.1f} L{x + w * 0.44:.1f},{y + h - 3:.1f} L{x + w * 0.2:.1f},{y + h - 3:.1f} Z", 0.1))
    out.append(_lit(f"M{x + w * 0.84:.1f},{y + 3:.1f} L{x + w * 0.88:.1f},{y + 3:.1f} L{x + w * 0.52:.1f},{y + h - 3:.1f} L{x + w * 0.48:.1f},{y + h - 3:.1f} Z", 0.1))
    return [*out, _highlight(f"M{x + 8:.1f},{y + 3.5:.1f} L{x + w - 8:.1f},{y + 3.5:.1f}", 2.2, 0.6), _highlight(f"M{x + 3.5:.1f},{y + 8:.1f} L{x + 3.5:.1f},{y + h - 8:.1f}", 1.8, 0.35)]


def cooker_hood(paint: str, fill: Fill, label: str | None, kind: str = "chimney", width: str = "60") -> list[str]:
    """A cooker hood seen front on and a little from below, across the product area: a chimney
    over a flared canopy, or a slim hood under a wall cabinet; its lip, then its filters and lamps
    underneath. A wider hood is drawn wider, from 284 units at 50 cm to the area's width at 100 cm
    (gen#1372); it hangs on a wall, so no shadow falls on a floor."""
    cm = _int(width, 60)
    w = 284 + (max(50, min(100, cm)) - 50) * 1.2
    x, y = 200 - w / 2, 226
    out: list[str] = []
    if kind == "integrated":
        out += [_rect(x, 30, w, y - 30, WOOD, 3), _line(f"M200,38 L200,{y - 8}", LW_DETAIL)]
        out += [_lit(f"M{x + 8},38 L{x + w * 0.3},38 L{x + w * 0.16},{y - 8} L{x + 8},{y - 8} Z", 0.25), _dim(f"M{x + 4},{y - 30} L{x + w - 4},{y - 30} L{x + w - 4},{y - 4} L{x + 4},{y - 4} Z", 0.16)]
        out += [_circle(186, y - 50, 5, STEEL, 1), _circle(214, y - 50, 5, STEEL, 1)]
    else:
        out += [_rect(130, 28, 140, 130, paint, 2), _line("M130,128 L270,128"), _lit("M138,34 L176,34 L176,152 L138,152 Z", 0.3), _dim("M236,34 L264,34 L264,152 L236,152 Z", 0.14)]
        canopy = f"M122,158 L278,158 L{x + w},{y} L{x},{y} Z"
        out += [_path(canopy, _tint(fill.base, 0.06)), _lit(f"M126,162 L170,162 L{x + w * 0.22},{y - 4} L{x + 6},{y - 4} Z", 0.3), _dim(f"M240,162 L274,162 L{x + w - 6},{y - 4} L{x + w * 0.8},{y - 4} Z", 0.14)]
    # the canopy's lip with its buttons, then the filters and lamps underneath it
    out += [_rect(x, y, w, 42, paint, 3), _highlight(f"M{x + 10},{y + 9} L{x + w * 0.5},{y + 9}", 3, 0.4), _dim(f"M{x + 3},{y + 30} L{x + w - 3},{y + 30} L{x + w - 3},{y + 40} L{x + 3},{y + 40} Z", 0.16)]
    out += [_circle(x + w * (0.4 + i * 0.05), y + 20, 4, STEEL_DARK, 1) for i in range(5)]
    out.append(_path(f"M{x + 8},{y + 42} L{x + w - 8},{y + 42} L{x + w - 28},{y + 104} L{x + 28},{y + 104} Z", STEEL))
    out.append(_dim(f"M{x + 40},{y + 84} L{x + w - 40},{y + 84} L{x + w - 30},{y + 102} L{x + 30},{y + 102} Z", 0.12))
    out += [_line(f"M{x + 34},{y + 54 + i * 11} L{x + w - 34},{y + 54 + i * 11}", 1.5) for i in range(4)]
    out += [_circle(x + w * 0.25, y + 92, 7, "#fff3c4", LW_DETAIL), _circle(x + w * 0.75, y + 92, 7, "#fff3c4", LW_DETAIL)]
    return out


register({"range_cooker": range_cooker, "built_in_oven": built_in_oven, "hob": hob, "cooker_hood": cooker_hood})

#: The shapes this module adds, in its table's order.
SHAPES = ("range_cooker", "built_in_oven", "hob", "cooker_hood")
