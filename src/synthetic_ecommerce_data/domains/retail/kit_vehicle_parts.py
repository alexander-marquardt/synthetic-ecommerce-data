"""Tires, wheels, car parts and trailer parts for the retail drawing kit (gen#1450).

=================  =============================================  ============================
shape              draws                                          params
=================  =============================================  ============================
vehicle_tire       a tire turned to show its tread, by            tire_type (:data:`TIRES`)
                   ``tire_type`` its width, sidewall and grooves
car_wheel          a wheel from the front, by ``wheel_style``     wheel_style (:data:`WHEELS`)
                   its spokes
alternator         an alternator with its pulley, by              alternator_style
                   ``alternator_style`` its fan and its case      (:data:`ALTERNATORS`)
radiator           a finned core between its tanks, by            radiator_style
                   ``radiator_style`` where the tanks are         (:data:`RADIATORS`)
brake_pads         a set of pads, by ``brake_pad_fit`` their      brake_pad_fit (:data:`PADS`)
                   number and their backing plate
shock_absorber     a pair of shocks, by ``shock_style`` the       shock_style (:data:`SHOCKS`)
                   tube, the spring and the reservoir
headlight_bulb     a pair of bulbs, by ``bulb_technology`` what   bulb_technology
                   gives the light                                (:data:`BULBS`)
trailer_harness    a coil of wires with its connector, by         trailer_connector
                   ``trailer_connector`` its pins                 (:data:`CONNECTORS`)
trailer_roof_vent  a roof vent, by ``vent_style`` its lid         vent_style (:data:`VENTS`)
=================  =============================================  ============================

Brake pads, shocks and bulbs also take ``count``, how many the title sells. The drawing shows that
many, so :mod:`pack_copies` lays out no copies of it and prints no count over it.

Each other param's values are the lower-cased attribute values of the spec rows. A wheel and a shock
absorber take the record's color; rubber, metal, glass and wires keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _gloss_arc,
    _line,
    _mix,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

RUBBER = "#3a3b40"
GROOVE = "#17181b"
TREAD = "#6a6c74"
STEEL = "#c3c7cd"
IRON = "#7d828a"
COPPER = "#c47a3a"
GLASS = "#dcebf3"
GLOW = "#ffd766"
FRICTION = "#54504e"
PLASTIC = "#26282d"
LID = "#f4f4f0"
#: The colors a trailer's lights are wired in: ground, running lights, left and right.
WIRES = ("#f4f4f0", "#8a5a33", "#e8c22e", "#3c8d4f")

Point = tuple[float, float]


def _items(places: tuple[Point, ...], count: str, one: Callable[[float, float], list[str]]) -> list[str]:  # fmt: skip
    """The set's ``count`` items, each a ``<g class="part-item">`` in the next of ``places``."""
    return [f'<g class="part-item">{"".join(one(cx, cy))}</g>' for cx, cy in places[: int(count)]]


def _polar(cx: float, cy: float, r: float, degrees: float) -> Point:
    at = math.radians(degrees)
    return cx + r * math.cos(at), cy + r * math.sin(at)


# --------------------------------------------------------------------------
# Tires
# --------------------------------------------------------------------------

#: Type -> the tread's width on the picture, the face's half width, the rim opening's share of
#: the face, and the tread's grooves (each a share of the width).
TIRES: dict[str, tuple[float, float, float, tuple[float, ...]]] = {
    "all-season": (112, 122, 0.60, (0.25, 0.5, 0.75)),
    "winter": (118, 120, 0.58, (0.36, 0.68)),
    "all-terrain": (134, 112, 0.54, (0.5,)),
    "performance": (128, 116, 0.74, (0.3, 0.62)),
    "motorcycle": (84, 136, 0.68, ()),
    "trailer": (96, 130, 0.48, (0.2, 0.4, 0.6, 0.8)),
}
_TOP, _RY = 200, 180


class _Tread:
    """The tread as a surface: ``at(u, t)`` is the point ``u`` across it (0 the far edge, 1 the
    near one) and ``t`` degrees up from its middle."""

    def __init__(self, width: float, rx: float) -> None:
        self.width, self.rx = width, rx
        self.far = 200 - (width + 2 * rx) / 2 + rx
        self.near = self.far + width

    def at(self, u: float, t: float) -> Point:
        a = math.radians(t)
        return self.far + u * self.width - self.rx * math.cos(a), _TOP - _RY * math.sin(a)

    def stroke(self, points: list[tuple[float, float]], width: float, color: str = GROOVE) -> str:
        path = " L".join("{:.1f},{:.1f}".format(*self.at(u, t)) for u, t in points)
        return _line(f"M{path}", width, stroke=color)

    def block(self, u0: float, u1: float, t0: float, t1: float) -> str:
        return _path(_poly(self.at(u0, t0), self.at(u1, t0), self.at(u1, t1), self.at(u0, t1)),
                     TREAD, LW_DETAIL)  # fmt: skip


def _pattern(kind: str, tread: _Tread) -> list[str]:
    """What tells one tread from another, beside its long grooves."""
    steps = range(-72, 73, 12)
    if kind == "all-season":
        return [tread.stroke([(u, t), (u + 0.17, t + 4)], 3.5) for t in steps for u in (0.02, 0.81)]
    if kind == "winter":
        return [tread.stroke([(u + 0.07 * i, t + (3 if i % 2 else 0)) for i in range(4)], 2.5)
                for t in range(-76, 77, 8) for u in (0.06, 0.42, 0.74)]  # fmt: skip
    if kind == "all-terrain":
        return [tread.block(u, u + 0.4, t + lift, t + lift + 8)
                for t in range(-76, 70, 13) for u, lift in ((0.05, 0), (0.55, 5))]  # fmt: skip
    if kind == "performance":
        return [tread.stroke([(0.04, t), (0.46, t + 10), (0.96, t + 2)], 3.5) for t in steps]
    if kind == "motorcycle":
        return [tread.stroke([(0.1, t), (0.5, t + 9)], 5) for t in steps] + [
            tread.stroke([(0.9, t + 6), (0.5, t + 15)], 5) for t in steps[:-1]]  # fmt: skip
    return []


def _flake(cx: float, cy: float, r: float) -> list[str]:
    """The snowflake a winter tire is marked with."""
    arms = (_polar(0, 0, r, a) for a in (30, 90, 150))
    return [_line(f"M{cx - x:.1f},{cy - y:.1f} L{cx + x:.1f},{cy + y:.1f}", 3.5, stroke=LID)
            for x, y in arms]  # fmt: skip


def vehicle_tire(paint: str, fill: Fill, label: str | None, tire_type: str = "all-season") -> list[str]:  # fmt: skip
    """A tire turned to show its tread on the left and its sidewall on the right."""
    width, rx, opening, grooves = TIRES[tire_type]
    tread = _Tread(width, rx)
    far, near = tread.far, tread.near
    band = (f"M{near:.1f},{_TOP - _RY} L{far:.1f},{_TOP - _RY} A{rx},{_RY} 0 0 0 {far:.1f},{_TOP + _RY} "
            f"L{near:.1f},{_TOP + _RY} Z")  # fmt: skip
    ix, iy = rx * opening, _RY * opening
    turned = [(t / 2) for t in range(-172, 173, 8)]
    out = [
        _path(band, RUBBER, LW), *_pattern(tire_type, tread),
        *(tread.stroke([(u, t) for t in turned], 6) for u in grooves),
        *_face(_ellipse_d(near, _TOP, rx, _RY), _shade(RUBBER, 0.12), LW),
        _ell(near, _TOP, rx * 0.93, _RY * 0.93, "none", 2.5),
        _ell(near, _TOP, ix + 9, iy + 11, _mix(RUBBER, "#ffffff", 0.18), LW_DETAIL),
        _ell(near, _TOP, ix, iy, GROOVE, LW),
        # The far bead, seen through the opening, and the light behind it.
        _ell(near - ix * 0.16, _TOP, ix * 0.78, iy * 0.88, "#ffffff", LW_DETAIL),
    ]  # fmt: skip
    if tire_type == "winter":
        out += _flake(near, _TOP - _RY * 0.79, 14)
    if tire_type == "all-terrain":
        for a in range(-80, 81, 16):
            x, y = _polar(0, 0, 1, a)
            out.append(_line(f"M{near + rx * 0.99 * x:.1f},{_TOP + _RY * 0.99 * y:.1f} "
                             f"L{near + rx * 0.86 * x:.1f},{_TOP + _RY * 0.86 * y:.1f}", 9, stroke=GROOVE))  # fmt: skip
    mid = (1 + opening) / 2
    out.append(_gloss_arc((near + rx * mid * 0.5, _TOP - _RY * mid * 0.87),
                          (near + rx * mid * 0.9, _TOP - _RY * mid * 0.6),
                          (near + rx * mid * 0.99, _TOP - _RY * mid * 0.12), 5, 0.45))  # fmt: skip
    return _label(out, label)


# --------------------------------------------------------------------------
# Wheels
# --------------------------------------------------------------------------


def _spoke(at: float, foot: float, tip: float, lean: float = 0.0) -> str:
    """One spoke from the hub to the rim: ``foot`` and ``tip`` are half widths in degrees."""
    return _poly(_polar(200, 200, 44, at - foot), _polar(200, 200, 146, at + lean - tip),
                 _polar(200, 200, 146, at + lean + tip), _polar(200, 200, 44, at + foot))  # fmt: skip


def _spokes(paint: str, base: str, style: str) -> list[str]:
    if style == "steel":
        holes = (_polar(200, 200, 112, a) for a in range(0, 360, 36))
        return [*_face(_ellipse_d(200, 200, 146, 146), paint, LW),
                *(_ell(x, y, 17, 17, GROOVE, LW_DETAIL) for x, y in holes),
                _ell(200, 200, 78, 78, _mix(base, "#ffffff", 0.14), LW_DETAIL)]  # fmt: skip
    turns: dict[str, list[tuple[float, float, float, float]]] = {
        "five-spoke": [(a, 26, 11, 0) for a in range(-90, 270, 72)],
        "ten-spoke": [(a, 11, 4.5, 0) for a in range(-90, 270, 36)],
        "split-spoke": [(a + s * 11, 9, 4.5, -s * 3) for a in range(-90, 270, 72) for s in (-1, 1)],
        "mesh": [(a, 7, 2.6, s * 24) for a in range(-90, 270, 30) for s in (-1, 1)],
    }
    out = []
    for at, foot, tip, lean in turns[style]:
        out += _face(_spoke(at, foot, tip, lean), paint, LW_DETAIL)
    return out


WHEELS = ("five-spoke", "ten-spoke", "split-spoke", "mesh", "steel")


def car_wheel(paint: str, fill: Fill, label: str | None, wheel_style: str = "five-spoke") -> list[str]:  # fmt: skip
    """A wheel from the front, by ``wheel_style``: its rim, its spokes, five lug holes and a cap."""
    base = fill.base
    nuts = (_polar(200, 200, 38, a) for a in range(-54, 306, 72))
    out = [
        *_face(_ellipse_d(200, 200, 184, 184), paint, LW),
        _ell(200, 200, 168, 168, _shade(base, 0.25), LW_DETAIL),
        _ell(200, 200, 150, 150, GROOVE, LW),
        _ell(200, 200, 104, 104, IRON, LW_DETAIL), _ell(200, 200, 88, 88, "#5d6169", 1.0),
        *_spokes(paint, base, wheel_style),
        *_face(_ellipse_d(200, 200, 56, 56), paint, LW),
        *(_ell(x, y, 8, 8, GROOVE, LW_DETAIL) for x, y in nuts),
        _ell(200, 200, 21, 21, _shade(base, 0.35), LW_DETAIL),
        _gloss_arc((58, 118), (96, 52), (166, 30), 6, 0.7),
    ]  # fmt: skip
    return _label(out, label)


# --------------------------------------------------------------------------
# Alternators
# --------------------------------------------------------------------------


def _ears(metal: str) -> list[str]:
    """The two mounting ears an alternator bolts on by."""
    return [part for y in (40, 360) for part in (
        *_face(_rr(150, y - 32, 100, 64, 26), metal, LW), _ell(200, y, 13, 13, GROOVE, LW_DETAIL))]  # fmt: skip


def _pulley(cx: float, cy: float, r: float) -> list[str]:
    return [*_face(_ellipse_d(cx, cy, r, r), IRON, LW),
            *(_ell(cx, cy, r * k, r * k, "none", 2.0) for k in (0.86, 0.74, 0.62)),
            _ell(cx, cy, r * 0.42, r * 0.42, STEEL, LW_DETAIL), _ell(cx, cy, r * 0.18, r * 0.18, GROOVE, 1.0)]  # fmt: skip


def _slots(inner: float, outer: float, step: int, width: float, color: str) -> list[str]:
    return [_line("M{:.1f},{:.1f} L{:.1f},{:.1f}".format(*_polar(200, 200, inner, a), *_polar(200, 200, outer, a)),
                  width, stroke=color) for a in range(0, 360, step)]  # fmt: skip


def _internal_fan(metal: str) -> list[str]:
    return [*_ears(metal), *_face(_ellipse_d(200, 200, 160, 160), metal, LW),
            _ell(200, 200, 140, 140, _mix(metal, "#ffffff", 0.3), LW_DETAIL),
            *_slots(88, 126, 15, 11, GROOVE), *_slots(94, 120, 15, 4, COPPER), *_pulley(200, 200, 66)]  # fmt: skip


def _external_fan(metal: str) -> list[str]:
    blades = []
    for a in range(0, 360, 30):
        blades += _face(_poly(_polar(200, 200, 60, a - 10), _polar(200, 200, 138, a - 4),
                              _polar(200, 200, 138, a + 13), _polar(200, 200, 60, a + 8)), STEEL)  # fmt: skip
    return [*_ears(metal), *_face(_ellipse_d(200, 200, 160, 160), metal, LW),
            _ell(200, 200, 144, 144, GROOVE, LW_DETAIL), *blades, *_pulley(200, 200, 74)]  # fmt: skip


def _heavy_duty(metal: str) -> list[str]:
    """The long case from the side: two halves, the copper winding between them, a small pulley."""
    return [
        *(part for y in (52, 348) for part in _face(_rr(170, y - 34, 74, 68, 20), metal, LW)),
        *(_ell(207, y, 12, 12, GROOVE, LW_DETAIL) for y in (42, 358)),
        _rect(48, 184, 60, 32, STEEL, 4, LW_DETAIL), *_face(_rr(22, 128, 50, 144, 10), IRON, LW),
        *(_line(f"M{x},134 L{x},266", 3.0) for x in (35, 47, 59)),
        *_face(_rr(94, 74, 122, 252, 30), metal, LW), *_face(_rr(252, 74, 124, 252, 30), metal, LW),
        _rect(204, 86, 60, 228, COPPER, 4, LW_DETAIL),
        *(_line(f"M206,{y} L262,{y}", 2.5, stroke=_shade(COPPER, 0.4)) for y in range(102, 306, 16)),
        *(_line(f"M{x},{y} L{x + 54},{y}", 10, stroke=GROOVE) for x in (124, 290) for y in range(118, 290, 28)),
    ]  # fmt: skip


ALTERNATORS = {
    "internal fan": _internal_fan, "external fan": _external_fan, "heavy duty": _heavy_duty,
}  # fmt: skip


def alternator(paint: str, fill: Fill, label: str | None, alternator_style: str = "internal fan") -> list[str]:  # fmt: skip
    """An alternator, by ``alternator_style``."""
    return _label(ALTERNATORS[alternator_style](fill.base), label)


# --------------------------------------------------------------------------
# Radiators
# --------------------------------------------------------------------------


def _core(x: float, y: float, w: float, h: float, upright: bool) -> list[str]:
    """The core: its tubes one way and its folded fins between them."""
    out = [_rect(x, y, w, h, IRON, 2, LW)]
    span, run = (w, h) if upright else (h, w)
    rows = int(span // 26)
    pitch = span / rows
    for i in range(rows):
        lane = i * pitch
        steps = int(run // 9)
        pts = []
        for n in range(steps + 1):
            along, across = n * run / steps, lane + (6 if n % 2 else pitch - 6)
            pts.append((x + across, y + along) if upright else (x + along, y + across))
        out.append(
            _line("M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts), 1.6, stroke=STEEL)
        )
        edge = (
            f"M{x + lane:.1f},{y} L{x + lane:.1f},{y + h}"
            if upright
            else f"M{x},{y + lane:.1f} L{x + w},{y + lane:.1f}"
        )
        out.append(_line(edge, 2.5))
    return out


def _cap(cx: float, y: float) -> list[str]:
    return [_rect(cx - 15, y - 12, 30, 18, STEEL, 2, LW_DETAIL), *_face(_rr(cx - 27, y - 30, 54, 20, 7), IRON, LW_DETAIL)]  # fmt: skip


def _downflow(metal: str) -> list[str]:
    return [
        _rect(26, 104, 40, 36, metal, 6, LW_DETAIL), _rect(334, 292, 40, 36, metal, 6, LW_DETAIL),
        *_core(56, 118, 288, 196, True),
        *_cap(272, 78), *_face(_rr(44, 72, 312, 60, 18), metal, LW), *_face(_rr(44, 298, 312, 56, 18), metal, LW),
    ]  # fmt: skip


def _crossflow(metal: str) -> list[str]:
    return [
        _rect(8, 92, 34, 38, metal, 6, LW_DETAIL), _rect(358, 280, 34, 38, metal, 6, LW_DETAIL),
        *_core(66, 84, 268, 240, False),
        *_cap(54, 74), *_face(_rr(26, 68, 56, 272, 18), metal, LW), *_face(_rr(318, 68, 56, 272, 18), metal, LW),
    ]  # fmt: skip


def _motorcycle_radiator(metal: str) -> list[str]:
    """A narrow curved radiator with its fan's round guard behind a stone grille."""
    return [
        _rect(26, 300, 64, 32, metal, 6, LW_DETAIL), _rect(310, 66, 64, 32, metal, 6, LW_DETAIL),
        *_core(92, 52, 216, 300, False), *_cap(110, 40),
        *_face("M64,34 Q98,200 64,368 L110,368 Q142,200 110,34 Z", metal, LW),
        *_face("M336,34 Q302,200 336,368 L290,368 Q258,200 290,34 Z", metal, LW),
        _path(_ellipse_d(200, 202, 62, 62), "none", 8, stroke=PLASTIC),
        *(_line("M200,202 L{:.1f},{:.1f}".format(*_polar(200, 202, 60, a)), 6, stroke=PLASTIC) for a in range(30, 390, 60)),
        _ell(200, 202, 20, 20, PLASTIC, LW_DETAIL),
    ]  # fmt: skip


RADIATORS = {
    "downflow": _downflow, "crossflow": _crossflow, "motorcycle": _motorcycle_radiator,
}  # fmt: skip


def radiator(paint: str, fill: Fill, label: str | None, radiator_style: str = "downflow") -> list[str]:  # fmt: skip
    """A radiator, by ``radiator_style``."""
    return _label(RADIATORS[radiator_style](fill.base), label)


# --------------------------------------------------------------------------
# Brake pads
# --------------------------------------------------------------------------


def _pad(cx: float, cy: float, w: float, h: float, metal: str, slots: int = 1) -> list[str]:
    """One pad: its steel backing plate with an ear at each end, and the friction block on it."""
    x, y, bend = cx - w / 2, cy - h / 2, h * 0.26
    plate = (f"M{x:.1f},{y + bend:.1f} Q{cx:.1f},{y - bend:.1f} {x + w:.1f},{y + bend:.1f} L{x + w:.1f},{y + h * 0.72:.1f} "
             f"L{x + w * 0.92:.1f},{y + h * 0.76:.1f} L{x + w * 0.9:.1f},{y + h:.1f} Q{cx:.1f},{y + h - bend * 1.3:.1f} {x + w * 0.1:.1f},{y + h:.1f} "
             f"L{x + w * 0.08:.1f},{y + h * 0.76:.1f} L{x:.1f},{y + h * 0.72:.1f} Z")  # fmt: skip
    a, b = x + w * 0.13, x + w * 0.87
    block = (f"M{a:.1f},{y + bend * 1.15:.1f} Q{cx:.1f},{y - bend * 0.35:.1f} {b:.1f},{y + bend * 1.15:.1f} L{b - w * 0.03:.1f},{y + h * 0.86:.1f} "
             f"Q{cx:.1f},{y + h * 0.66:.1f} {a + w * 0.03:.1f},{y + h * 0.86:.1f} Z")  # fmt: skip
    cuts = [cx + (i - (slots - 1) / 2) * w * 0.26 for i in range(slots)]
    return [*_face(plate, metal, LW), *_face(block, FRICTION, LW),
            *(_line(f"M{c:.1f},{y + h * 0.17:.1f} L{c:.1f},{y + h * 0.7:.1f}", 6, stroke=GROOVE) for c in cuts)]  # fmt: skip


def _front_pad(cx: float, cy: float, metal: str) -> list[str]:
    return _pad(cx, cy, 368, 172, metal, 2)


def _rear_pad(cx: float, cy: float, metal: str) -> list[str]:
    return _pad(cx, cy, 184, 156, metal)


def _motorcycle_pad(cx: float, cy: float, metal: str) -> list[str]:
    """A tall pad, hung from one pin through the hole in its backing plate."""
    return [*_face(f"M{cx - 34},20 L{cx + 34},20 L{cx + 48},76 L{cx + 84},96 L{cx + 84},352 Q{cx + 84},378 {cx + 58},378 "
                   f"L{cx - 58},378 Q{cx - 84},378 {cx - 84},352 L{cx - 84},96 L{cx - 48},76 Z", metal, LW),
            _ell(cx, 52, 15, 15, "#ffffff", LW_DETAIL), *_face(_rr(cx - 68, 112, 136, 248, 14), COPPER, LW),
            _line(f"M{cx - 62},300 L{cx + 62},172", 8, stroke=GROOVE)]  # fmt: skip


#: Each fit's pad, and where the pads of its set lie.
PADS: dict[str, tuple[Callable[[float, float, str], list[str]], tuple[Point, ...]]] = {
    "front axle": (_front_pad, ((200, 112), (200, 292))),
    "rear axle": (_rear_pad, ((104, 112), (296, 112), (104, 288), (296, 288))),
    "motorcycle": (_motorcycle_pad, ((106, 200), (294, 200))),
}
#: Where the two of a pair of shocks or bulbs stand.
PAIR: tuple[Point, ...] = ((104, 200), (296, 200))


def brake_pads(paint: str, fill: Fill, label: str | None, brake_pad_fit: str = "front axle", count: str = "2") -> list[str]:  # fmt: skip
    """``count`` brake pads, by ``brake_pad_fit``."""
    one, places = PADS[brake_pad_fit]
    return _label(_items(places, count, lambda cx, cy: one(cx, cy, fill.base)), label)


# --------------------------------------------------------------------------
# Shock absorbers
# --------------------------------------------------------------------------


def _eye(cx: float, cy: float, r: float = 26) -> list[str]:
    return [
        *_face(_ellipse_d(cx, cy, r, r), IRON, LW),
        _ell(cx, cy, r * 0.46, r * 0.46, GROOVE, LW_DETAIL),
    ]


def _coils(cx: float, top: float, bottom: float, half: float, turns: int, paint: str) -> list[str]:
    """A coil spring in front of the shock: each turn a fat slanted bar with round ends."""
    pitch = (bottom - top) / turns
    out = []
    for i in range(turns):
        y = top + i * pitch
        out += _face(f"M{cx - half + 9:.1f},{y + pitch * 0.42:.1f} L{cx + half - 9:.1f},{y:.1f} a9,{pitch * 0.29:.1f} 0 0 1 0,{pitch * 0.58:.1f} "
                     f"L{cx - half + 9:.1f},{y + pitch:.1f} a9,{pitch * 0.29:.1f} 0 0 1 0,{-pitch * 0.58:.1f} Z", paint, LW_DETAIL)  # fmt: skip
    return out


def _twin_tube(cx: float, paint: str, base: str) -> list[str]:
    return [*_eye(cx, 40), *_eye(cx, 360), _rect(cx - 14, 60, 28, 60, STEEL, 2, LW_DETAIL),
            *_face(_rr(cx - 76, 72, 152, 148, 14), _shade(base, 0.3), LW),
            *_face(_rr(cx - 64, 190, 128, 152, 14), paint, LW),
            _rect(cx - 64, 206, 128, 14, _shade(base, 0.42), 0, LW_DETAIL)]  # fmt: skip


def _coilover(cx: float, paint: str, base: str) -> list[str]:
    return [*_eye(cx, 36), *_eye(cx, 364), *_face(_rr(cx - 34, 70, 68, 274, 10), STEEL, LW),
            *(_line(f"M{cx - 34},{y} L{cx + 34},{y}", 2.5) for y in range(296, 338, 9)),
            *_coils(cx, 88, 272, 80, 6, paint),
            *_face(_rr(cx - 84, 62, 168, 28, 10), IRON, LW), *_face(_rr(cx - 84, 270, 168, 26, 10), IRON, LW)]  # fmt: skip


def _reservoir(cx: float, paint: str, base: str) -> list[str]:
    return [*_eye(cx - 28, 38), *_eye(cx - 28, 362), _rect(cx - 42, 58, 28, 70, STEEL, 2, LW_DETAIL),
            *_face(_rr(cx - 86, 112, 116, 234, 14), paint, LW), _rect(cx - 86, 130, 116, 16, _shade(base, 0.35), 0, LW_DETAIL),
            _line(f"M{cx + 20},326 Q{cx + 62},366 {cx + 62},310", 10, stroke=PLASTIC),
            *_face(_rr(cx + 34, 92, 54, 226, 22), _shade(base, 0.25), LW),
            _rect(cx + 34, 128, 54, 12, STEEL, 0, LW_DETAIL), _rect(cx + 34, 268, 54, 12, STEEL, 0, LW_DETAIL)]  # fmt: skip


def _motorcycle_shock(cx: float, paint: str, base: str) -> list[str]:
    """The chromed top cover over the spring, as a cruiser's rear shocks have."""
    return [*_eye(cx, 38), *_eye(cx, 362), *_face(_rr(cx - 30, 180, 60, 164, 8), STEEL, LW),
            *_coils(cx, 190, 312, 76, 5, paint),
            *_face(f"M{cx - 78},204 L{cx - 78},112 Q{cx - 78},62 {cx},62 Q{cx + 78},62 {cx + 78},112 L{cx + 78},204 Z", STEEL, LW),
            _rect(cx - 78, 176, 156, 14, paint if paint.startswith("#") else base, 0, LW_DETAIL),
            *_face(_rr(cx - 82, 306, 164, 34, 12), STEEL, LW)]  # fmt: skip


SHOCKS = {
    "twin-tube": _twin_tube, "coilover": _coilover, "remote reservoir": _reservoir,
    "motorcycle": _motorcycle_shock,
}  # fmt: skip


def shock_absorber(paint: str, fill: Fill, label: str | None, shock_style: str = "twin-tube", count: str = "2") -> list[str]:  # fmt: skip
    """``count`` shock absorbers, by ``shock_style``."""
    one = SHOCKS[shock_style]
    return _label(_items(PAIR, count, lambda cx, _cy: one(cx, paint, fill.base)), label)


# --------------------------------------------------------------------------
# Headlight bulbs
# --------------------------------------------------------------------------


def _bulb_base(cx: float, top: float) -> list[str]:
    """The plug a bulb is wired by, under the metal collar that seats it in the lamp."""
    return [*_face(_rr(cx - 52, top + 28, 104, 378 - top - 28, 16), PLASTIC, LW),
            *(_line(f"M{cx - 40},{y} L{cx + 40},{y}", 3.0, stroke=TREAD) for y in range(int(top) + 62, 366, 16)),
            *_face(_rr(cx - 82, top, 164, 36, 10), STEEL, LW)]  # fmt: skip


def _halogen(cx: float) -> list[str]:
    return [*_bulb_base(cx, 236),
            *_face(f"M{cx - 56},240 L{cx - 56},88 Q{cx - 56},22 {cx},22 Q{cx + 56},22 {cx + 56},88 L{cx + 56},240 Z", GLASS, LW),
            _path(f"M{cx - 54},84 Q{cx - 52},24 {cx},24 Q{cx + 52},24 {cx + 54},84 Z", IRON, LW_DETAIL),
            _line(f"M{cx - 24},238 L{cx - 24},140 M{cx + 24},238 L{cx + 24},140", 5, stroke=IRON),
            _line(f"M{cx - 24},144 l8,-12 l8,12 l8,-12 l8,12 l8,-12 l8,12", 5, stroke=COPPER),
            _gloss_arc((cx - 42, 200), (cx - 46, 140), (cx - 40, 100), 6, 0.8)]  # fmt: skip


def _led(cx: float) -> list[str]:
    """The flat board with its light chips, and the finned cooler in place of a plug."""
    chips = [_rect(cx - 20, y, 40, 30, GLOW, 3, LW_DETAIL) for y in (52, 92, 132)]
    fins = [
        _line(f"M{x},262 L{x},366", 7, stroke=GROOVE) for x in range(int(cx) - 56, int(cx) + 57, 16)
    ]
    return [*_face(_rr(cx - 74, 236, 148, 142, 18), IRON, LW), *fins,
            *_face(_rr(cx - 42, 22, 84, 196, 16), STEEL, LW), _rect(cx - 30, 40, 60, 134, LID, 4, LW_DETAIL), *chips,
            *_face(_rr(cx - 82, 200, 164, 40, 10), STEEL, LW)]  # fmt: skip


def _xenon(cx: float) -> list[str]:
    """A long clear tube with the arc chamber's bead in its middle and the return wire beside it."""
    return [*_bulb_base(cx, 252), *_face(_rr(cx - 40, 20, 80, 236, 34), GLASS, LW),
            _rect(cx - 9, 44, 18, 208, LID, 6, LW_DETAIL), _ell(cx, 128, 25, 34, "#bcd3ff", LW_DETAIL),
            _ell(cx, 128, 9, 16, "#ffffff", 1.0), _line(f"M{cx},24 L{cx + 58},40 L{cx + 58},254", 9, stroke=LID),
            _line(f"M{cx + 53},44 L{cx + 53},254 M{cx + 63},38 L{cx + 63},254", 2.0)]  # fmt: skip


BULBS = {"halogen": _halogen, "led": _led, "xenon": _xenon}


def headlight_bulb(paint: str, fill: Fill, label: str | None, bulb_technology: str = "halogen", count: str = "2") -> list[str]:  # fmt: skip
    """``count`` headlight bulbs, by ``bulb_technology``."""
    one = BULBS[bulb_technology]
    return _label(_items(PAIR, count, lambda cx, _cy: one(cx)), label)


# --------------------------------------------------------------------------
# Trailer wiring harnesses
# --------------------------------------------------------------------------


def _coil() -> list[str]:
    """The harness's wires wound in a coil and held by two ties."""
    out = [_ell(200, 200, 186 - i * 10, 186 - i * 10, WIRES[i % 4], LW_DETAIL) for i in range(8)]
    out.append(_ell(200, 200, 106, 106, "#ffffff", LW_DETAIL))
    for a in (-135, -45):
        (x0, y0), (x1, y1) = _polar(200, 200, 104, a), _polar(200, 200, 188, a)
        out.append(_line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 13, stroke=GROOVE))
    return out


def _flat_plug() -> list[str]:
    pins = [_ell(x, 200, 13, 15, COPPER, LW_DETAIL) for x in (136, 180, 224)]
    return [*_face(_rr(92, 152, 216, 96, 26), PLASTIC, LW), _rect(108, 168, 184, 64, TREAD, 18, LW_DETAIL),
            *pins, _ell(268, 200, 17, 19, GROOVE, LW_DETAIL), _ell(268, 200, 7, 8, COPPER, 1.0)]  # fmt: skip


def _round_plug(pins: int, blades: bool) -> list[str]:
    out = [*_face(_ellipse_d(200, 200, 100, 100), PLASTIC, LW), _ell(200, 200, 78, 78, IRON, LW_DETAIL),
           _rect(180, 88, 40, 26, PLASTIC, 5, LW_DETAIL)]  # fmt: skip
    for i in range(pins - 1):
        a = -90 + i * 360 / (pins - 1)
        x, y = _polar(200, 200, 51, a)
        if blades:
            (x0, y0), (x1, y1) = _polar(200, 200, 40, a), _polar(200, 200, 64, a)
            out += [_line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 17), _line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 11, stroke=COPPER)]  # fmt: skip
        else:
            out.append(_ell(x, y, 12, 12, COPPER, LW_DETAIL))
    return [*out, _ell(200, 200, 12, 12, COPPER, LW_DETAIL)]


CONNECTORS = {
    "4-way flat": _flat_plug, "6-way round": lambda: _round_plug(6, False),
    "7-way blade": lambda: _round_plug(7, True),
}  # fmt: skip


def trailer_harness(paint: str, fill: Fill, label: str | None, trailer_connector: str = "4-way flat") -> list[str]:  # fmt: skip
    """A trailer wiring harness: its coil of wires and, in front, its ``trailer_connector``."""
    return _label([*_coil(), *CONNECTORS[trailer_connector]()], label)


# --------------------------------------------------------------------------
# Trailer roof vents
# --------------------------------------------------------------------------


def _screws(points: tuple[Point, ...]) -> list[str]:
    return [_ell(x, y, 6, 6, STEEL, LW_DETAIL) for x, y in points]


def _crank_vent(lid: str) -> list[str]:
    """The lid propped open over its frame, with the crank's arm under it."""
    return [
        *_face(_poly((14, 282), (92, 204), (386, 204), (322, 282)), STEEL, LW),
        *_face(_poly((14, 282), (322, 282), (322, 306), (14, 306)), _shade(STEEL, 0.15), LW),
        *_face(_poly((322, 282), (386, 204), (386, 228), (322, 306)), _shade(STEEL, 0.28), LW),
        _path(_poly((64, 270), (114, 218), (346, 218), (304, 270)), GROOVE, LW_DETAIL),
        _line("M196,262 L214,150", 12, stroke=IRON), _line("M196,262 L268,246", 9, stroke=IRON),
        _ell(270, 244, 12, 12, PLASTIC, LW_DETAIL),
        *_face("M24,190 L96,60 Q102,48 118,48 L372,48 Q388,48 384,64 L330,190 Z", lid, LW),
        *_face("M24,190 L330,190 L326,220 L30,220 Z", _shade(lid, 0.14), LW),
        *_face("M330,190 L384,64 L380,96 L326,220 Z", _shade(lid, 0.24), LW),
        _line("M112,72 L70,166 M168,72 L134,166 M224,72 L198,166 M280,72 L262,166 M336,72 L310,166", 3.0, stroke=_shade(lid, 0.3)),
        *_screws(((44, 294), (168, 294), (292, 294))),
    ]  # fmt: skip


def _fan_vent(lid: str) -> list[str]:
    """The vent from below: its square frame, its fan behind a guard and the switch."""
    blades = []
    for a in range(0, 360, 60):
        blades += _face(_poly(_polar(200, 186, 26, a - 26), _polar(200, 186, 116, a - 12),
                              _polar(200, 186, 116, a + 22), _polar(200, 186, 26, a + 26)), TREAD)  # fmt: skip
    return [
        *_face(_rr(22, 22, 356, 356, 30), lid, LW), _ell(200, 186, 132, 132, GROOVE, LW), *blades,
        *(_path(_ellipse_d(200, 186, r, r), "none", 3, stroke=STEEL) for r in (54, 80, 106)),
        *_face(_ellipse_d(200, 186, 32, 32), STEEL, LW_DETAIL),
        _rect(150, 334, 100, 30, PLASTIC, 8, LW_DETAIL), _ell(172, 349, 7, 7, "#2fbf71", 1.0), _ell(228, 349, 9, 9, STEEL, 1.0),
        *_screws(((48, 48), (352, 48), (48, 352), (352, 352))),
    ]  # fmt: skip


def _covered_vent(lid: str) -> list[str]:
    """A rounded rain cover over the vent, with the louvers the air leaves by."""
    return [
        *_face(_poly((10, 330), (44, 282), (356, 282), (390, 330)), STEEL, LW),
        *_face(_poly((10, 330), (390, 330), (390, 350), (10, 350)), _shade(STEEL, 0.2), LW),
        *_face("M40,306 L40,170 Q44,62 150,56 L250,56 Q356,62 360,170 L360,306 Z", lid, LW),
        *_face(_rr(74, 168, 252, 122, 12), _shade(lid, 0.16), LW_DETAIL),
        *(_line(f"M94,{y} L306,{y}", 9, stroke=GROOVE) for y in (190, 214, 238, 262)),
        _gloss_arc((66, 150), (76, 88), (146, 78), 7, 0.9), *_screws(((30, 340), (200, 340), (370, 340))),
    ]  # fmt: skip


VENTS = {"manual crank": _crank_vent, "powered fan": _fan_vent, "covered": _covered_vent}


def trailer_roof_vent(paint: str, fill: Fill, label: str | None, vent_style: str = "manual crank") -> list[str]:  # fmt: skip
    """A trailer roof vent, by ``vent_style``."""
    return _label(VENTS[vent_style](fill.base), label)


SHAPES = {
    "vehicle_tire": vehicle_tire,
    "car_wheel": car_wheel,
    "alternator": alternator,
    "radiator": radiator,
    "brake_pads": brake_pads,
    "shock_absorber": shock_absorber,
    "headlight_bulb": headlight_bulb,
    "trailer_harness": trailer_harness,
    "trailer_roof_vent": trailer_roof_vent,
}
register(SHAPES)
