"""Large appliance shapes for the retail drawing kit (gen#334): fridges, freezers, dishwashers,
washing machines and tumble dryers, and the three small things their names are borrowed by.

Each shape is drawn front on, in the kit's ink, with the record's fill on the body; the finish is
the SKU's color, so a stainless fridge and a white one are one drawing in two fills. The laundry
machines, the fridge thermometer and the anti-vibration mat are drawn lit and shaded to fill half
of the product area (#1211, slice 3).

==================  =====================================================  ==================
shape               draws                                                  params
==================  =====================================================  ==================
fridge              a tall two-door fridge freezer (the freezer below, 70/30 or 50/50), a
                    side-by-side pair of tall doors, a short under-counter fridge, a tall
                    larder fridge, a chest freezer (lid, seen a little from above), a tall
                    freezer of drawers or an integrated fridge (a fascia panel, hinge marks)
                    kind
dishwasher          a front-loading door with a handle and a control strip, in a full-size,
                    slimline (narrow), integrated (a panel and no handle) or table-top
                    (small, on a counter) body                               kind
washing_machine     a front loader: its drawer, a dial, a display and a round porthole door on the
                    steel drum
tumble_dryer        a front loader whose round door sits in a square frame, no drawer; a condenser
                    shows its water tank, a vented one its hose, a heat pump the grille of its
                    plinth                                                   kind
washer_dryer        a front loader with a drawer, a larger porthole and two dials
fridge_magnet       a round magnet holding up a note (a decoy's true type)
fridge_thermometer  a dial thermometer on a hook, its safe zone green (a decoy's true type)
anti_vibration_mat  four thick rubber pads from above, each with the recess a machine's foot
                    stands in (a decoy's true type)
==================  =====================================================  ==================

Every params value is a string and every param has a default, so each shape draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import hardware_light as hw
from synthetic_ecommerce_data.domains.retail.kit import (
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
    GLASS,
    STEEL,
    STEEL_DARK,
    WATER,
    _band,
    _box,
    _circle,
    _disk,
    _face,
    _lune,
    _rect,
    _rr,
    _shadow,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

_FLOOR = 352


def _body(x: float, y: float, w: float, h: float, paint: str, fill: Fill) -> list[str]:
    return [_shadow(x + w / 2, y + h + 4, w * 0.62), _rect(x, y, w, h, paint, 6),
            _highlight(f"M{x + 8},{y + 14} L{x + 8},{y + h - 14}", 4, 0.4)]  # fmt: skip


def _bar(x: float, y: float, h: float) -> str:
    return _rect(x, y, 6, h, STEEL, 3, LW_DETAIL)


def fridge(paint: str, fill: Fill, label: str | None, kind: str = "fridge_freezer_7030") -> list[str]:
    """One of eight fridges and freezers; see the module table."""
    if kind == "chest":
        out = [_shadow(200, _FLOOR + 4, 190), _rect(60, 230, 280, 122, paint, 6), _rect(52, 200, 296, 40, _tint(fill.base, 0.12), 6)]
        out += [_rect(168, 213, 64, 12, STEEL, 5, LW_DETAIL), _rect(70, 340, 20, 12, BLACK, 2, 1), _rect(310, 340, 20, 12, BLACK, 2, 1)]
        return out
    if kind == "side_by_side":
        x, y, w, h = 70, 40, 260, 312
        out = _body(x, y, w, h, paint, fill)
        out.append(_line(f"M{x + w / 2},{y} L{x + w / 2},{y + h}", LW))
        out += [_bar(x + w / 2 - 14, y + 90, 90), _bar(x + w / 2 + 8, y + 90, 90), _rect(x + 40, y + 60, 50, 70, _tint(fill.base, 0.2), 4, LW_DETAIL)]
        return out
    if kind == "under_counter":
        x, y, w, h = 110, 200, 180, 152
        out = _body(x, y, w, h, paint, fill)
        out += [_bar(x + w - 18, y + 20, 50), _rect(x - 20, y - 12, w + 40, 12, WOOD_TOP, 2, LW_DETAIL)]
        return out
    if kind in {"upright_freezer", "larder"}:
        x, y, w, h = 105, 50, 190, 302
        out = _body(x, y, w, h, paint, fill)
        if kind == "upright_freezer":
            for i in range(4):
                out += [_line(f"M{x},{y + 70 + i * 58} L{x + w},{y + 70 + i * 58}", LW), _rect(x + 55, y + 82 + i * 58, 80, 8, STEEL, 4, LW_DETAIL)]
        else:
            out += [_bar(x + w - 18, y + 80, 100), _rect(x + 24, y + 22, 60, 22, _tint(fill.base, 0.2), 4, LW_DETAIL)]
        return out
    if kind == "integrated":
        x, y, w, h = 105, 50, 190, 302
        out = _body(x, y, w, h, paint, fill)
        out += [_rect(x + 6, y + 6, w - 12, 36, _tint(fill.base, 0.18), 3, LW_DETAIL)]
        out += [_circle(x + 18, y + 120, 4, STEEL_DARK, 1), _circle(x + 18, y + 230, 4, STEEL_DARK, 1), _bar(x + w - 18, y + 80, 90)]
        return out
    split = 0.5 if kind.endswith("5050") else 0.7
    x, y, w, h = 95, 40, 210, 312
    out = _body(x, y, w, h, paint, fill)
    cut = y + h * split
    out += [_line(f"M{x},{cut} L{x + w},{cut}", LW), _bar(x + w - 20, cut - 70, 60), _bar(x + w - 20, cut + 14, 36)]
    return out


WOOD_TOP = "#b8875a"


def dishwasher(paint: str, fill: Fill, label: str | None, kind: str = "full") -> list[str]:
    """A dishwasher front: full-size, slimline, integrated or table-top."""
    w = {"slim": 140, "tabletop": 190}.get(kind, 220)
    h = 150 if kind == "tabletop" else 280
    x, y = 200 - w / 2, _FLOOR - h
    out = _body(x, y, w, h, paint, fill)
    out.append(_rect(x + 8, y + 8, w - 16, 26, _tint(fill.base, 0.16), 3, LW_DETAIL))
    for i in range(3):
        out.append(_circle(x + 22 + i * 18, y + 21, 4, STEEL_DARK, 1))
    if kind == "integrated":
        out.append(_rect(x + 8, y + 40, w - 16, h - 48, _tint(fill.base, 0.1), 3, LW_DETAIL))
    else:
        out += [_rect(x + 24, y + 46, w - 48, 12, STEEL, 6, LW_DETAIL), _line(f"M{x + 8},{y + 66} L{x + w - 8},{y + 66}", LW_DETAIL)]
    if kind == "tabletop":
        out.append(_rect(x - 24, y + h, w + 48, 14, WOOD_TOP, 2, LW_DETAIL))
    return out


#: A laundry machine's front: its left and top edge, its width and height (#1211).
_MX, _MY, _MW, _MH = 94.0, 58.0, 212.0, 290.0
#: The foot of its control panel.
_PANEL = 106.0


def _machine(paint: str, fill: Fill) -> list[str]:
    """A laundry machine's body, seen front on and a little from above: its lid, its lit front on
    four feet, the control panel across its top and the line of its plinth."""
    r, b = _MX + _MW, _MY + _MH
    out = [_shadow(200, 356, _MW * 0.6)]
    out += [_rect(x, b - 2, 26, 9, BLACK, 2, 1) for x in (_MX + 12, r - 38)]
    out.append(_path(f"M{_MX},{_MY + 6} L{_MX + 14},36 L{r - 14},36 L{r},{_MY + 6} Z", _tint(fill.base, 0.3)))
    out += _box(_MX, _MY, _MW, _MH, paint, 8)
    out.append(_lit(_rr(_MX, _MY, _MW, _PANEL - _MY, 8), 0.22))
    out += [_line(f"M{_MX},{y} L{r},{y}", LW_DETAIL) for y in (_PANEL, b - 26)]
    out.append(_highlight(f"M{_MX + 9},{_PANEL + 12} L{_MX + 9},{b - 40}", 4, 0.5))
    return out


def _drawer(fill: Fill) -> list[str]:
    """The detergent drawer, its finger pull along its foot."""
    return [
        _rect(_MX + 12, _MY + 11, 60, 28, _tint(fill.base, 0.3), 4, LW_DETAIL),
        _rect(_MX + 24, _MY + 29, 36, 6, STEEL_DARK, 3, 1),
    ]


def _dial(cx: float, r: float = 14.0) -> list[str]:
    """A steel dial on the control panel, its pointer up."""
    cy = (_MY + _PANEL) / 2
    return [*_face(_disk(cx, cy, r), STEEL, LW_DETAIL), _line(f"M{cx},{cy - r + 3} L{cx},{cy - 3}", LW_DETAIL)]


def _display(x: float, w: float) -> list[str]:
    """The dark display on the control panel, a glint across it."""
    y = _MY + 13
    return [_rect(x, y, w, 22, BLACK, 3, LW_DETAIL), _highlight(f"M{x + 6},{y + 6} L{x + w * 0.5},{y + 6}", 2, 0.5)]


def _ribs(d: str, width: float) -> str:
    """The ribs of a hose along ``d``."""
    return f'<path d="{d}" fill="none" stroke="{STEEL_DARK}" stroke-width="{width}" stroke-dasharray="3 7"/>'


def _porthole(cx: float, cy: float, r: float) -> list[str]:
    """A porthole door of radius ``r``: a steel ring, a rubber seal, the bowl of glass over the
    holed drum, its handle at the right, a glint at the upper left."""
    g = r * 0.7
    out = [*_face(_disk(cx, cy, r), STEEL), _circle(cx, cy, r * 0.8, BLACK, LW_DETAIL), _circle(cx, cy, g, STEEL_DARK, LW_DETAIL)]
    for ring, n in ((0.3, 6), (0.55, 12), (0.8, 18)):
        for i in range(n):
            a = 2 * math.pi * i / n
            out.append(f'<circle cx="{cx + g * ring * math.cos(a):.1f}" cy="{cy + g * ring * math.sin(a):.1f}" r="2.2" fill="{BLACK}" fill-opacity=".45"/>')
    out += [f'<path d="{_disk(cx, cy, g)}" fill="{GLASS}" fill-opacity=".38"/>', _dim(_lune(cx, cy, g, 1), 0.2)]
    out.append(_highlight(f"M{cx - g * 0.72:.1f},{cy - g * 0.16:.1f} Q{cx - g * 0.62:.1f},{cy - g * 0.6:.1f} {cx - g * 0.16:.1f},{cy - g * 0.72:.1f}", 7, 0.75))
    out.append(_rect(cx + r * 0.8, cy - 20, 13, 40, STEEL_DARK, 5, LW_DETAIL))
    return out


def washing_machine(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A front loader: the drawer, a dial, a display and a porthole door on the drum. It fills
    half of the product area, lit and shaded, as every laundry machine here does (#1211)."""
    out = _machine(paint, fill) + _drawer(fill) + _dial(200) + _display(236, 56)
    out += _porthole(200, 214, 88)
    out.append(_rect(264, 327, 30, 16, _tint(fill.base, 0.2), 3, LW_DETAIL))
    return out


def tumble_dryer(paint: str, fill: Fill, label: str | None, kind: str = "condenser") -> list[str]:
    """A tumble dryer, its round door in a square frame and no drawer; a condenser shows its water
    tank, a vented one the hose from its back, a heat pump the grille of its plinth."""
    out = _machine(paint, fill)
    if kind == "vented":
        hose = "M296,130 C356,130 342,220 340,326"
        out[1:1] = [*_band(hose, 26, STEEL), _ribs(hose, 26)]
    if kind == "condenser":
        out += [_rect(_MX + 12, _MY + 11, 70, 28, _tint(fill.base, 0.3), 4, LW_DETAIL), _rect(_MX + 20, _MY + 18, 54, 13, WATER, 4, LW_DETAIL)]
    else:
        out += _display(_MX + 14, 62)
    out += [_circle(x, (_MY + _PANEL) / 2, 5, STEEL_DARK, 1) for x in (196, 214, 232)]
    out += _dial(270)
    out += _box(112, 122, 176, 184, _tint(fill.base, 0.22), 30, LW_DETAIL)
    out += _porthole(200, 214, 76)
    if kind == "heat_pump":
        out.append(_rect(_MX + 12, 326, 120, 18, _shade(fill.base, 0.25), 3, LW_DETAIL))
        out += [_line(f"M{_MX + 22 + i * 10},330 L{_MX + 22 + i * 10},340", LW_DETAIL) for i in range(11)]
    return out


def washer_dryer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A front loader with a wide porthole and a wash dial beside a dry dial."""
    out = _machine(paint, fill) + _drawer(fill) + _display(178, 44) + _dial(246) + _dial(282)
    out += _porthole(200, 215, 97)
    out.append(_rect(264, 327, 30, 16, _tint(fill.base, 0.2), 3, LW_DETAIL))
    return out


def fridge_magnet(paint: str, fill: Fill, label: str | None) -> list[str]:
    """One round glazed magnet holding up a handwritten note, so a set shows its count."""
    note = "M98,112 L302,112 L302,296 Q300,316 280,322 L98,322 Z"
    curl = "M302,296 Q286,296 282,300 Q284,312 280,322 Q300,316 302,296 Z"
    rules = " ".join(f"M116,{y} H284" for y in range(208, 306, 22))
    words = " ".join(
        f"M122,{y} q6,-9 12,0 t12,0 t12,0 M168,{y} q6,-9 12,0 t12,0 t12,0 t12,0"
        for y in (204, 226, 248, 270)
    )
    out = [
        *hw.raised(note, hw.NOTE, "hw-page"),
        _line(rules, 1.2, ' stroke-opacity=".5"', "#8fb0cf"),
        _line(words, 2, ' stroke-opacity=".7"'),
        *hw.raised(curl, hw.NOTE, "hw-roll", 1.6),
        hw.magnet(200, 134, 58, paint),
    ]
    return hw.with_defs(out)


def _zone(cx: float, cy: float, r: float, start: float, end: float, color: str) -> str:
    """A band of a dial's scale at radius ``r``, between two shares of its 270 degree sweep."""
    # Short chords, not an `A`: the sheet checks hull an arc by its radius box around the chord.
    turns = [math.radians(135 + 270 * (start + (end - start) * i / 24)) for i in range(25)]
    d = " L".join(f"{cx + r * math.cos(t):.1f},{cy + r * math.sin(t):.1f}" for t in turns)
    return f'<path d="M{d}" fill="none" stroke="{color}" stroke-width="18"/>'


def fridge_thermometer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A dial thermometer hung by its hook: a lit bezel, the scale with its cold, safe (green) and
    warm zones, the needle in the green. It fills half of the product area (#1211)."""
    cx, cy, r = 200.0, 213.0, 146.0
    out = _band("M200,74 L200,52 Q200,38 214,38 Q228,38 228,52 L228,56", 11, STEEL)
    out += _face(_disk(cx, cy, r), paint)
    out += _face(_disk(cx, cy, r * 0.84), "#fbfaf6", LW_DETAIL)
    dial = r * 0.7
    for start, end, color in ((0, 0.36, "#6fa8d6"), (0.36, 0.58, "#4fa35c"), (0.58, 1, "#d9695a")):
        out.append(_zone(cx, cy, dial, start, end, color))
    for i in range(19):
        a = math.radians(135 + 15 * i)
        inner = dial - (28 if i % 3 == 0 else 20)
        out.append(_line(f"M{cx + inner * math.cos(a):.1f},{cy + inner * math.sin(a):.1f} L{cx + (dial - 13) * math.cos(a):.1f},{cy + (dial - 13) * math.sin(a):.1f}", LW_DETAIL))
    a = math.radians(135 + 270 * 0.47)
    tip, tail = dial - 6, -24
    out.append(_line(f"M{cx + tail * math.cos(a):.1f},{cy + tail * math.sin(a):.1f} L{cx + tip * math.cos(a):.1f},{cy + tip * math.sin(a):.1f}", 6))
    out.append(_circle(cx, cy, 13, STEEL, LW_DETAIL))
    k = r * 0.72
    out.append(_highlight(f"M{cx - r * 0.87:.1f},{cy - r * 0.3:.1f} Q{cx - k:.1f},{cy - k:.1f} {cx - r * 0.3:.1f},{cy - r * 0.87:.1f}", 6, 0.8))
    return out


def anti_vibration_mat(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Four thick rubber pads from above, in a square: each a lit top over its shaded edge, its
    treads, and the round recess a machine's foot stands in. They fill half of the product area
    (#1211)."""
    side, top, rim = 144, 130, _tint(fill.base, 0.4)
    out = []
    for x in (46, 210):
        for y in (40, 206):
            cx, cy = x + side / 2, y + top / 2
            out.append(_path(_rr(x, y + 16, side, top, 24), _shade(fill.base, 0.5)))
            out += _box(x, y, side, top, paint, 24)
            out += [_line(f"M{x + d},{y + 22} L{x + d},{y + top - 22}", 4, "", rim) for d in (12, side - 12)]
            out += [_line(f"M{x + 34},{y + d} L{x + side - 34},{y + d}", 4, "", rim) for d in (9, top - 9)]
            out += [_circle(cx, cy, 46, _tint(fill.base, 0.22), LW_DETAIL), _circle(cx, cy, 36, _shade(fill.base, 0.35), LW_DETAIL)]
            out.append(_lit(_lune(cx, cy, 36, 1), 0.16))
            out.append(_highlight(f"M{x + 10},{y + 30} Q{x + 10},{y + 10} {x + 30},{y + 8}", 4, 0.6))
    return out


register({
    "fridge": fridge, "dishwasher": dishwasher, "washing_machine": washing_machine,
    "tumble_dryer": tumble_dryer, "washer_dryer": washer_dryer, "fridge_magnet": fridge_magnet,
    "fridge_thermometer": fridge_thermometer, "anti_vibration_mat": anti_vibration_mat,
})  # fmt: skip

#: The shapes this module adds, in its table's order.
SHAPES = ("fridge", "dishwasher", "washing_machine", "tumble_dryer", "washer_dryer", "fridge_magnet",
          "fridge_thermometer", "anti_vibration_mat")  # fmt: skip
