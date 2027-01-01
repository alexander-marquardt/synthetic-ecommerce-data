"""The watch strap and the kids' watch of the kit, drawn as the real things (gen#1418).

- A watch strap is buckled into the round it is worn in, seen from above and in front: the buckle,
  the holes and the keepers at the front, and at the back, across the gap the watch takes, the two
  ends with their spring bars. It keeps its true width for its length.
- A kids' watch is seen from the front as a shop photographs one, its soft strap curving away above
  and below the case.

:mod:`kit_jewellery` registers the shapes. ``stitch``, ``grain`` and ``numbers`` say what a
record's text says of one product (:mod:`jewellery_looks`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.jewellery_light import (
    LIGHT,
    STEEL,
    bead,
    choice,
    metal,
    oval,
    shadow,
    wash,
)
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
    _word,
)

MATERIALS = ("leather", "silicone", "fabric", "mesh")
#: The buckled strap: its middle, its half width and half depth seen at a slant, its top edge at
#: the sides and its height.
_CX, _RX, _RY, _TOP, _HIGH = 200.0, 170.0, 80.0, 120.0, 138.0
#: Half the gap the watch takes at the back, in degrees round the strap.
_GAP = 31.0


def _front(turn: float, down: float, out: float = 0) -> str:
    """The point ``turn`` degrees round from the middle of the front, ``down`` the strap's height."""
    a = math.radians(turn)
    return f"{_CX + (_RX + out) * math.sin(a):.1f},{_TOP + (_RY + out) * math.cos(a) + down * _HIGH:.1f}"


def _run(turns: tuple[float, float], down: float, step: float = 4) -> str:
    """A line along the front at ``down`` from one turn to another."""
    a, b = turns
    n = max(1, round(abs(b - a) / step))
    return " L".join(_front(a + (b - a) * k / n, down) for k in range(n + 1))


def _patch(a: float, b: float, up: float, down: float) -> str:
    """The part of the strap between two turns and two heights."""
    return f"M{_run((a, b), up)} L{_run((b, a), down)} Z"


def _back(side: int) -> str:
    """The inside of one end at the back, from the strap's side to the gap."""
    turns = [90 + (180 - _GAP - 90) * k / 12 for k in range(13)]
    top = " L".join(_front(side * t, 0) for t in turns)
    low = " L".join(_front(side * t, 1) for t in reversed(turns))
    return f"M{top} L{low} Z"


def _dark(color: str) -> bool:
    """Whether ``color`` is dark enough that a mark on it is drawn lighter."""
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 330


def _surface(material: str, paint: str, base: str, stitch: str, grain: str) -> list[str]:
    """What the strap's front shows: stitches, ribs or a grain, a weave and its stripe, or mesh."""
    if material == "leather":
        thread = _shade(base, 0.7) if stitch == "black" else _tint(base, 0.45)
        pores = " ".join(f"M{_front(-84 + 5.6 * k + (row % 2) * 2.8, 0.2 + 0.1 * row)} l3,1.5" for row in range(7) for k in range(30))
        rows = f"M{_run((-87, 87), 0.09)} M{_run((-87, 87), 0.91)}"
        return [
            _line(pores, 1.5, ' stroke-opacity=".28"'),
            _line(rows, 4.4, ' stroke-opacity=".3"'),
            _line(rows, 2.8, ' class="stitch" stroke-dasharray="8 5"', thread),
        ]
    if material == "silicone":
        if grain == "leather":
            pores = " ".join(f"M{_front(-86 + 4.4 * k + (row % 2) * 2.2, 0.08 + 0.085 * row)} q3,-3 6,0 t5,1" for row in range(11) for k in range(37))
            return [_line(pores, 1.5, ' class="grain" stroke-opacity=".4"', _tint(base, 0.6) if _dark(base) else INK)]
        ribs = [f"M{_front(t, 0.07)} L{_front(t, 0.93)}" for t in range(-84, 85, 7)]
        lit = [f"M{_front(t + 1.6, 0.07)} L{_front(t + 1.6, 0.93)}" for t in range(-84, 85, 7)]
        return [_line(" ".join(ribs), 3.2, ' class="rib" stroke-opacity=".34"'), _highlight(" ".join(lit), 1.8, 0.35)]
    if material == "fabric":
        stripe = _patch(-90, 90, 0.36, 0.64)
        weft = " ".join(f"M{_run((-88, 88), 0.05 + 0.06 * k)}" for k in range(16))
        warp = " ".join(f"M{_front(t, 0.02)} L{_front(t, 0.98)}" for t in range(-88, 89, 3))
        return [
            _path(stripe, _tint(base, 0.6) if _dark(base) else _shade(base, 0.5), 1.2, ' class="stripe"'),
            _line(warp, 1.2, ' class="weave" stroke-opacity=".3"'),
            _line(weft, 1.6, ' stroke-opacity=".3" stroke-dasharray="4 3"'),
        ]
    rows = []
    for row in range(15):
        y = 0.03 + row * 0.064
        rows.append("M" + " L".join(_front(-89 + 2.6 * k, y + (0.05 if k % 2 else 0)) for k in range(69)))
    d = " ".join(rows)
    return [_line(d, 2.2, ' class="mesh"', _shade(base, 0.5)), f'<g transform="translate(-.6 -1.4)">{_highlight(d, 0.9, 0.65)}</g>']


def _buckle(base: str, material: str) -> list[str]:
    """The pin buckle, the two keepers and the free end through them."""
    tip = [(-58.0, 0.06), (-66.0, 0.1), (-73.0, 0.24), (-76.0, 0.5), (-73.0, 0.76), (-66.0, 0.9), (-58.0, 0.94)]
    edge = f"M{_run((-16, -58), 0.06)} L" + " L".join(_front(a, v) for a, v in tip[1:]) + f" L{_run((-58, -16), 0.94)}"
    dark = f"M{_run((-16, -58), 0.06)} L" + " L".join(_front(a - 2.4, v + 0.03) for a, v in tip[1:]) + f" L{_run((-58, -16), 0.97)}"
    out = [_line(dark, 5, ' stroke-opacity=".3"'), _line(edge, 2.6, ' class="tip"')]
    for at in (-50, -34):
        keeper = _patch(at - 5, at + 5, -0.05, 1.05)
        out += [shadow(keeper, 3, 3, 0.25), _path(keeper, base if material != "fabric" else _shade(base, 0.1), 2.4, ' class="keeper"'), wash(keeper, "metal", ' opacity=".55"')]
    frame = f"{_patch(-15, 11, -0.1, 1.1)} {_patch(-9, 6, 0.03, 0.97)}"
    prong = _patch(-13, 9, 0.465, 0.535)
    return [
        *out,
        *(f'<ellipse class="hole" cx="{_front(t, 0.5).split(",")[0]}" cy="{_front(t, 0.5).split(",")[1]}" rx="{5.4 * math.cos(math.radians(t)) + 1:.1f}" ry="6" fill="{_shade(base, 0.72)}" stroke="{INK}" stroke-width="1.6"/>' for t in (20, 32, 44, 56)),
        f'<path d="{frame}" fill="#000000" fill-opacity=".3" fill-rule="evenodd" transform="translate(4 5)"/>',
        *metal(frame, STEEL, 2.6, ' class="buckle" fill-rule="evenodd"'),
        *metal(prong, STEEL, 1.8, ' class="prong"'),
        _highlight(f"M{_front(-13, -0.06)} L{_front(-13, 1.04)}", 2.4, 0.9),
    ]


def _slide(paint: str) -> list[str]:
    """The slide clasp of a mesh strap: a hinged plate over the overlapped end."""
    plate, lip = _patch(-26, 12, -0.05, 1.05), _patch(4, 12, -0.05, 1.05)
    end = _line(f"M{_front(-44, 0.01)} L{_front(-44, 0.99)}", 3)
    return [end, shadow(plate, 4, 5, 0.3), *metal(plate, paint, 2.6, ' class="slide"'), _path(lip, _shade(paint, 0.2), 1.8),
            _highlight(f"M{_front(-23, 0.02)} L{_front(-23, 0.98)}", 3, 0.9)]  # fmt: skip


def watch_strap(paint: str, fill: Fill, label: str | None, material: str = "leather", stitch: str = "", grain: str = "") -> list[str]:
    """A watch strap buckled into a round: ``leather`` is stitched, ``silicone`` is ribbed, ``fabric`` is woven with a center stripe, each with a pin buckle and its holes, and ``mesh`` is a fine metal weave with a slide clasp."""
    choice("strap material", material, MATERIALS)
    base = fill.base if fill else paint
    inside = _shade(base, 0.38) if material != "leather" else _mix(_shade(base, 0.2), "#b98f63", 0.55)
    face = _patch(-90, 90, 0, 1)
    out = [LIGHT, ground_shadow.ellipse(_CX, _TOP + _HIGH + _RY * 0.55, 160, 34, opacity=0.14)]
    for side in (-1, 1):
        back = _back(side)
        out += [_path(back, inside, 2.6, ' class="end"'), f'<path d="{back}" fill="#000000" fill-opacity=".2"/>']
        x, y = (float(v) for v in _front(side * (180 - _GAP), 0).split(","))
        bar = f"M{x - 5:.1f},{y - 7:.1f} H{x + 5:.1f} V{y + _HIGH + 7:.1f} H{x - 5:.1f} Z"
        out += metal(bar, STEEL, 2, ' class="spring-bar"')
    out += [_path(face, paint, 2.8, ' class="strap"'), *_surface(material, paint, base, stitch, grain), wash(face, "band")]
    rim = f"M{_run((-89, 89), 0.015)}"
    out.append(_highlight(rim, 2.2, 0.5))
    out += _slide(paint) if material == "mesh" else _buckle(base, material)
    return [*out, *([_word(label, 200, 382, 140, 20)] if label else [])]


FACES = ("teacher", "digital")
_X, _Y, _R = 194.0, 195.0, 131.0


def _kid_strap(paint: str) -> list[str]:
    """Both halves of the soft strap, turning away from the eye at their ends."""
    upper = "M126,100 Q130,60 136,42 Q140,29 154,29 H234 Q248,29 252,42 Q258,60 262,100 Z"
    lower = "M126,290 Q130,330 136,348 Q140,361 154,361 H234 Q248,361 252,348 Q258,330 262,290 Z"
    out = []
    for d in (upper, lower):
        out += [_path(d, paint, 2.8, ' class="watch-strap"'), wash(d, "band")]
    out += [_highlight("M146,44 Q139,62 136,86", 5, 0.6), _highlight("M136,304 Q139,330 146,346", 5, 0.45)]
    for x in (172, 216):  # the vents above the case, and the holes below it
        out.append(f'<rect x="{x - 9}" y="42" width="18" height="9" rx="4.5" fill="#000000" fill-opacity=".34"/>')
    out += [f'<ellipse cx="194" cy="{y}" rx="6" ry="4.6" fill="#000000" fill-opacity=".5"/>' for y in (335, 350)]
    return out


def _teacher(numbers: str) -> list[str]:
    """The time teacher dial: the hours, every five minutes round them, a red hour hand and a blue
    minute hand."""
    out = [_path(oval(_X, _Y, 78, 78), "#ffffff", 1.4, "", "#9db4cc")]
    for k in range(12):  # a wedge of color behind every other hour
        if k % 2 == 0:
            a, b = math.radians(30 * k - 15), math.radians(30 * k + 15)
            out.append(f'<path d="M{_X},{_Y} L{_X + 77 * math.sin(a):.1f},{_Y - 77 * math.cos(a):.1f} L{_X + 77 * math.sin(b):.1f},{_Y - 77 * math.cos(b):.1f} Z" fill="#dcebf7"/>')
    ticks = []
    for k in range(60):
        a, r0 = math.radians(6 * k), 80 if k % 5 == 0 else 84
        ticks.append(f"M{_X + r0 * math.sin(a):.1f},{_Y - r0 * math.cos(a):.1f} L{_X + 89 * math.sin(a):.1f},{_Y - 89 * math.cos(a):.1f}")
    out.append(_line(" ".join(ticks), 1.6, "", "#3f6fb5"))
    hours = "#d6447f" if numbers == "pink" else "#22304a"
    for k in range(1, 13):
        a = math.radians(30 * k)
        out.append(_word(str(k), round(_X + 61 * math.sin(a), 1), round(_Y - 61 * math.cos(a), 1), 30, 21, hours))
        out.append(_word(str(5 * k), round(_X + 98 * math.sin(a), 1), round(_Y - 98 * math.cos(a), 1), 20, 11, "#3f6fb5"))
    for turn, long, wide, ink in ((306, 42, 11, "#d22f2c"), (72, 72, 8, "#2f62b8")):
        a = math.radians(turn)
        ux, uy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
        pts = [(-12, -wide / 2), (long * 0.72, -wide / 2), (long * 0.72, -wide), (long, 0), (long * 0.72, wide), (long * 0.72, wide / 2), (-12, wide / 2)]
        d = "M" + " L".join(f"{_X + u * ux + v * px:.1f},{_Y + u * uy + v * py:.1f}" for u, v in pts) + " Z"
        out += [shadow(d, 3, 4, 0.24), _path(d, ink, 1.4)]
    return [*out, *bead(_X, _Y, 8, "#f2c230", 1.4)]


#: The seven segments of a digit 20 wide and 36 tall, and the segments each digit lights.
_BARS = ("M3,0 H17", "M20,3 V15", "M20,21 V33", "M3,36 H17", "M0,21 V33", "M0,3 V15", "M3,18 H17")
_LIT = {"0": "012345", "1": "12", "9": "012356"}


def _digits(text: str, x: float, y: float, size: float) -> list[str]:
    out = []
    for ch in text:
        if ch == ":":
            out += [f'<circle cx="{x + 4 * size:.1f}" cy="{y + at * size:.1f}" r="{2.6 * size:.1f}" fill="#26332c"/>' for at in (11, 25)]
            x += 14 * size
            continue
        lit = " ".join(_BARS[int(k)] for k in _LIT[ch])
        out.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({size:g})"><path d="{" ".join(_BARS)}" fill="none" stroke="#26332c" stroke-opacity=".1" stroke-width="4.6" stroke-linecap="round"/><path class="digit" d="{lit}" fill="none" stroke="#26332c" stroke-width="4.6" stroke-linecap="round"/></g>')
        x += 29 * size
    return out


def _lcd(base: str) -> list[str]:
    """The digital face: a lit LCD with the time, the day and the date, behind a printed panel."""
    panel, screen = oval(_X, _Y, 100, 100), "M122,158 H266 Q274,158 274,166 V226 Q274,234 266,234 H122 Q114,234 114,226 V166 Q114,158 122,158 Z"
    return [
        _path(panel, _shade(base, 0.55), 2),
        wash(panel, "cloth"),
        _path(screen, "#c6d8bd", 2.2, ' class="lcd"'),
        wash(screen, "cloth"),
        _line("M118,230 V166 Q118,162 122,162 H270", 4, ' stroke-opacity=".28"'),
        *_digits("10:09", 133, 168, 1.0),
        _word("MON 14", 194, 220, 90, 15, "#26332c"),
        _word("LIGHT", 194, 128, 60, 13, "#ffffff"),
        _word("MODE", 194, 264, 60, 13, "#ffffff"),
    ]


def kids_watch(paint: str, fill: Fill, label: str | None, face: str = "teacher", numbers: str = "") -> list[str]:
    """A kids' watch on a silicone strap in the record's fill: a ``teacher`` dial (the hours and the minutes printed, a red hour hand, a blue minute hand) or a ``digital`` LCD, in a chunky round plastic case."""
    choice("face", face, FACES)
    base = fill.base if fill else paint
    case = _mix(base, "#ffffff", 0.35)
    out = [LIGHT, ground_shadow.ellipse(_X, 360, 84, 7), *_kid_strap(paint)]
    buttons = ((-10, 20),) if face == "teacher" else ((-64, 22), (42, 22))
    for dy, tall in buttons:
        x = _X + math.sqrt(_R**2 - min(abs(dy), 60) ** 2) - 5
        out += metal(f"M{x:.1f},{_Y + dy:.1f} H{x + 20:.1f} Q{x + 25:.1f},{_Y + dy:.1f} {x + 25:.1f},{_Y + dy + 5:.1f} V{_Y + dy + tall - 5:.1f} Q{x + 25:.1f},{_Y + dy + tall:.1f} {x + 20:.1f},{_Y + dy + tall:.1f} H{x:.1f} Z", _shade(case, 0.12), 2.2, ' class="button"')
    body = oval(_X, _Y, _R, _R)
    out += [shadow(body, 3, 6, 0.24), *metal(body, case, 2.8, ' class="case"')]
    ring = oval(_X, _Y, 117, 117)
    out += [_path(ring, paint, 2, ' class="bezel"'), wash(ring, "round", ' opacity=".5"')]
    out.append(_path(oval(_X, _Y, 107, 107), "#fbf8f2" if face == "teacher" else _shade(base, 0.3), 2, ' class="dial"'))
    out += _teacher(numbers) if face == "teacher" else _lcd(base)
    glass = f"M{_X - 110},{_Y - 22} A112,112 0 0 1 {_X - 22},{_Y - 110}"
    return [*out, _highlight(glass, 7, 0.55), *([_word(label, 200, 388, 200, 20)] if label else [])]
