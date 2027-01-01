"""Large appliance shapes for the retail drawing kit (gen#334): fridges, freezers, dishwashers,
washing machines and tumble dryers, and the three small things their names are borrowed by.

Each shape is drawn front on, in the kit's ink, with the record's fill on the body; the finish is
the SKU's color, so a stainless fridge and a white one are one drawing in two fills. The laundry
machines, the fridge thermometer and the anti-vibration mat are drawn lit and shaded to fill half
of the product area (#1211, slice 3), and so are the fridges and dishwashers, whose doors, handles
and glass take the light of :mod:`appliance_finish` (#1549).

==================  =====================================================  ==================
shape               draws                                                  params
==================  =====================================================  ==================
fridge              a tall two-door fridge freezer (the freezer below, 70/30 or 50/50), a
                    side-by-side pair of tall doors, a short under-counter fridge, a tall
                    larder fridge, a chest freezer (lid, seen a little from above), a tall
                    freezer of drawers or an integrated fridge (a fascia panel, hinge marks)
                    kind
dishwasher          a front-loading door with a handle under a control strip, in a full-size,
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

from synthetic_ecommerce_data.domains.retail import appliance_finish as finish
from synthetic_ecommerce_data.domains.retail import hardware_light as hw
from synthetic_ecommerce_data.domains.retail.kit import (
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


def _cabinet(x: float, y: float, w: float, h: float, fill: Fill) -> list[str]:
    """What stands behind the doors: the shadow on the floor, the plinth and the dark carcass that
    shows in the gaps between the doors."""
    return [
        _shadow(x + w / 2, y + h + 5, w * 0.6),
        *finish.plinth(x + 6, y + h - 14, w - 12, 14, fill),
        _rect(x, y, w, h - 12, _shade(fill.base, 0.45), 6),
    ]


def _chest(paint: str, fill: Fill) -> list[str]:
    """A chest freezer, seen a little from above: the top of its lid, the lid's front edge with
    its handle, and the body with a thermostat, a running light and the grille of its motor."""
    out = [_shadow(200, 352, 186)]
    out += [_rect(x, 336, 26, 13, BLACK, 3, 1) for x in (56, 318)]
    out += finish.surface(40, 142, 320, 198, paint, fill, 8)
    top = "M56,92 L344,92 L366,122 L34,122 Z"
    out += [_path(top, _tint(fill.base, 0.3)), _lit("M56,92 L190,92 L150,122 L34,122 Z", 0.35)]
    out += finish.front(32, 120, 336, 34, paint, fill)
    out.append(finish.shade(40, 155, 320, 9, 0.26))
    out += finish.level_handle(150, 132, 100, 12)
    out += finish.recess(270, 282, 66, 38, fill)
    out += [_line(f"M{x},288 L{x},314", 2.4, ' stroke-opacity=".55"', "#000000") for x in range(279, 330, 8)]
    out += [_circle(74, 300, 13, STEEL, LW_DETAIL), _lit(_disk(70, 296, 6), 0.7), _line("M74,289 L74,297", 2)]
    out.append(_circle(102, 300, 3.5, LAMP, 1))
    return out


def _dispenser(x: float, y: float) -> list[str]:
    """The ice and water dispenser of an American style door: a display over a dark recess, its
    spout, a paddle and a steel drip tray."""
    out = [*finish.glass(x, y, 62, 100, 5), _rect(x + 8, y + 32, 46, 58, _shade(STEEL_DARK, 0.35), 3, 1)]
    out += [finish.shade(x + 8, y + 32, 46, 16, 0.4), _rect(x + 25, y + 34, 12, 14, STEEL, 2, 1)]
    out += [_rect(x + 27, y + 54, 8, 18, STEEL_DARK, 2, 1), _rect(x + 10, y + 82, 42, 6, STEEL, 3, LW_DETAIL), finish.light(x + 10, y + 82, 42, 6, "la-rail", 3)]
    out += [_circle(x + 16 + i * 15, y + 17, 3, WATER, 0.8) for i in range(3)]
    return out


#: The green lamp of an appliance that is running.
LAMP = "#6fd08c"
WOOD_TOP = "#b8875a"


def _worktop(y: float, h: float) -> list[str]:
    """The wooden worktop an appliance stands under or on, lit along its front edge."""
    grain = " ".join(f"M{x0},{y + at:.1f} L{x1},{y + at:.1f}" for x0, x1, at in ((40, 170, h * 0.4), (210, 350, h * 0.35), (90, 290, h * 0.7)))
    return [
        _rect(30, y, 340, h, WOOD_TOP, 3),
        _line(grain, 1.2, ' stroke-opacity=".5"', _shade(WOOD_TOP, 0.4)),
        finish.light(30, y, 340, h, "la-fall", 3),
        _highlight(f"M35,{y + 3} L365,{y + 3}", 1.8, 0.6),
    ]


def fridge(paint: str, fill: Fill, label: str | None, kind: str = "fridge_freezer_7030") -> list[str]:
    """One of eight fridges and freezers; see the module table."""
    if kind == "chest":
        return [finish.LIGHT, *_chest(paint, fill)]
    top, h = 30.0, 322.0
    w = {"side_by_side": 272.0, "under_counter": 214.0, "larder": 204.0, "upright_freezer": 204.0, "integrated": 204.0}.get(kind, 210.0)
    if kind == "under_counter":
        top, h = 52.0, 300.0
    x = 200 - w / 2
    foot = top + h - 14
    out = [finish.LIGHT, *_cabinet(x, top, w, h, fill)]

    def door(left: float, y: float, width: float, bottom: float) -> list[str]:
        return finish.front(left + 1, y + 1, width - 2, bottom - y - 2, paint, fill)

    if kind == "side_by_side":
        half = w / 2
        out += [*door(x, top, half - 1, foot), *door(x + half + 1, top, half - 1, foot)]
        out += [*finish.upright_handle(191 - 15, top + 74, 150), *finish.upright_handle(215, top + 74, 150)]
        return [*out, *_dispenser(x + 28, top + 76)]
    if kind == "under_counter":
        out += [*door(x, top, w, foot), *finish.upright_handle(x + w - 28, top + 40, 96)]
        return [*out, finish.shade(x + 2, top, w - 4, 9, 0.3), *_worktop(top - 16, 18)]
    if kind == "larder":
        out += [*door(x, top, w, foot), *finish.upright_handle(x + w - 28, top + 84, 130)]
        out += [*finish.glass(x + 24, top + 24, 58, 22), _circle(x + 35, top + 35, 3, LAMP, 0.8)]
        return [*out, _line(f"M{x + 46},{top + 35} L{x + 72},{top + 35}", 2.4, "", WATER)]
    if kind == "upright_freezer":
        step = (foot - top) / 5
        for i in range(5):
            y = top + i * step
            out += [*door(x, y, w, y + step - 1), *finish.level_handle(150, y + 15, 100)]
        return out
    if kind == "integrated":
        out += finish.surface(x + 1, top + 1, w - 2, 34, paint, fill, 4, LW_DETAIL)
        out += [*finish.glass(x + w - 78, top + 9, 62, 18), _circle(x + w - 66, top + 18, 3, LAMP, 0.8)]
        out += [*door(x, top + 37, w, foot), *finish.recess(x + 26, top + 62, w - 72, foot - top - 88, fill)]
        for y in (top + 76, foot - 66):
            out += [_rect(x + 5, y, 13, 34, STEEL, 3, LW_DETAIL), finish.light(x + 5, y, 13, 34, "la-post", 3)]
            out += [_circle(x + 11.5, y + at, 2.4, STEEL_DARK, 0.8) for at in (8, 26)]
        return [*out, *finish.upright_handle(x + w - 27, top + 110, 110)]
    cut = top + (foot - top) * (0.5 if kind.endswith("5050") else 0.7)
    out += [*door(x, top, w, cut - 1), *door(x, cut + 1, w, foot)]
    return [*out, *finish.upright_handle(x + w - 28, cut - 106, 88), *finish.upright_handle(x + w - 28, cut + 18, 58)]


def _dish_controls(x: float, y: float, w: float, h: float, paint: str, fill: Fill) -> list[str]:
    """A dishwasher's control strip: three lit buttons, a dark display and a dial's pointer lamp."""
    out = finish.surface(x, y, w, h, paint, fill, 4)
    mid = y + h / 2
    for i in range(3):
        cx = x + 22 + i * 20
        out += [_circle(cx, mid, 6.5, STEEL, LW_DETAIL), _lit(_disk(cx - 1.5, mid - 2, 2.8), 0.8)]
    out += finish.glass(x + w / 2 - 6, mid - 9, w / 2 - 10, 18)
    return [*out, _circle(x + w / 2 + 5, mid, 3, LAMP, 0.8), _line(f"M{x + w / 2 + 16},{mid} L{x + w - 32},{mid}", 2.4, "", WATER)]


def dishwasher(paint: str, fill: Fill, label: str | None, kind: str = "full") -> list[str]:
    """A dishwasher front: full-size, slimline, integrated or table-top."""
    w = {"slim": 190.0, "tabletop": 306.0}.get(kind, 244.0)
    top, h = (66.0, 248.0) if kind == "tabletop" else (46.0, 306.0)
    x = 200 - w / 2
    foot = top + h - 14
    if kind == "tabletop":
        out = [finish.LIGHT, _shadow(200, 344, 176), *_worktop(312, 26), finish.shade(x - 4, 314, 16 + w, 8, 0.28, 4)]
        out += [_rect(at, 302, 30, 13, BLACK, 3, 1) for at in (x + 14, x + w - 44)]
        out.append(_rect(x, top, w, h - 8, _shade(fill.base, 0.45), 6))
        foot = top + h - 9
    else:
        out = [finish.LIGHT, *_cabinet(x, top, w, h, fill)]
    if kind != "integrated":  # a top of its own, seen a little from above
        out.append(_path(f"M{x + 12},{top - 14} L{x + w - 12},{top - 14} L{x + w},{top + 3} L{x},{top + 3} Z", _tint(fill.base, 0.35), extra=' class="top"'))
        out.append(_lit(f"M{x + 12},{top - 14} L{x + w / 2},{top - 14} L{x + w / 2 - 14},{top + 3} L{x},{top + 3} Z", 0.35))
    out += _dish_controls(x + 1, top + 1, w - 2, 38, paint, fill)
    out += finish.front(x + 1, top + 42, w - 2, foot - top - 43, paint, fill)
    if kind == "integrated":
        return [*out, *finish.recess(x + 26, top + 68, w - 52, foot - top - 94, fill)]
    return [*out, *finish.level_handle(x + 24, top + 58, w - 48, 12)]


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
