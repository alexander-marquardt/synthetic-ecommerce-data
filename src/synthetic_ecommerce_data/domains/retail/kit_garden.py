"""Garden machine and barbecue shapes for the retail drawing kit (gen#203).

Each type of :mod:`garden_rows` has its own drawing in the kit's house style: outlines in the
kit's ink, the record's fill (color and pattern) on the product's main surface, a lit patch and a
shaded side on each body, and a ground shadow. Each fills at least half of the product area at
every size it sells, but for the grass trimmer, a thin tool held at its own measured floor
(``tests/test_garden_fill_1201.py``, gen#1201).

==============  ==========================================  ==========================
shape           draws                                       params
==============  ==========================================  ==========================
lawn_mower      a deep deck under a motor hood on four      power (cordless, petrol,
                wheels, a fabric grass box and a push       electric), drive (push,
                handle                                      self)
robot_mower     a wide low dome on two big wheels, docked   boundary (wire, gps)
                on its charging station
grass_trimmer   a shaft laid on the diagonal, a cutting     head (line, blade), power
                head under its guard at the foot and a      (cordless, petrol, electric)
                grip with a loop handle at the top
bbq             a charcoal kettle, barrel, kamado egg or    kind (kettle, barrel,
                portable bowl, the bowl or base a tone      kamado, portable, gas),
                darker than the lid, or a gas cabinet with  burners
                a knob per burner (one ``class="knob"``
                each)
garden_hose     a hose coiled in six turns seen from        style (coiled,
                above, every other turn a tone darker,      expandable)
                with a brass connector on its free end;
                an expandable one is crinkled with a
                second connector at its inner end
potted_herb     a full clump of narrow leaves over a wide   leaves (foliage hex), bloom
                pot, a flower spike over it when it         (flower hex, none: no flower)
                blooms (gen#509)
==============  ==========================================  ==========================

A decoy's title may name a part in a color the product lacks ("Red Wheels", "White Shelves"): its
row passes ``part`` (one of :data:`PARTS`) and ``part_color`` (a main color), and the shape draws
that part, and only that part, in the color, marking each element ``data-part="<part>"``
(:class:`_Part`). ``tests/test_retail_garden_203.py`` reads the rendered drawing for it.

A drawing never prints a width, an area or a diameter: a style's SKUs share one image per
colorway. Every param is a string with a default, so each shape also draws bare. The mower's power
source is drawn as what feeds it (a battery pack, a fuel cap and pull cord, or a cable), which
``tests/test_retail_garden_203.py`` counts against the record.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _area, _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import (
    FABRIC_DARK,
    POLE,
    _ell,
    _label,
    _rect,
)

#: The knob classes a drawing marks: one group each, so a test counts them against the record.
KNOB_CLASS = "knob"
SHELF_CLASS = "shelf"
SIDE_BURNER_CLASS = "side-burner"
DRIVE_LEVER_CLASS = "drive-lever"
DRIVE_ARROW_CLASS = "drive-arrow"
BATTERY_CLASS = "battery"
FUEL_CLASS = "fuel-cap"
CABLE_CLASS = "cable"
GREASE = "#4a4f57"

#: The swatch of each main color: the rows' own (:mod:`garden_rows`) and a named part's.
ACCENT_HEX = {
    "red": "#c8312e",
    "blue": "#3f6fb5",
    "green": "#4f8a3a",
    "yellow": "#f2c230",
    "black": "#2d2d33",
    "white": "#f4f1ea",
}
#: shape -> the parts a decoy can name, the first being the one a short-title decoy draws in its color.
PARTS = {
    "lawn_mower": ("handle", "wheels", "grass-box"),
    "robot_mower": ("bumper", "wheels", "button"),
    "grass_trimmer": ("handle", "shaft", "engine"),
    "bbq": ("legs", "lid-handle", "shelves"),
    "garden_hose": ("connectors",),
    "hedge_trimmer": ("handle", "guard", "blade"),
    "garden_furniture": ("legs", "cushions"),
    "parasol": ("pole", "base", "valance"),
}


class _Part:
    """The part a decoy names, drawn in the named color: ``fill`` gives the color to that part's
    element (or its own default), ``mark`` tags it ``data-part``. With no part, neither changes
    anything, so a bare drawing is the product's own."""

    def __init__(self, shape: str, part: str, color: str) -> None:
        self.part = part.lower()
        if self.part and self.part not in PARTS[shape]:
            raise ValueError(f"{shape!r} shows no part named {part!r}; it shows {PARTS[shape]}")
        self.hex = ACCENT_HEX[color.lower()] if self.part else ""

    def fill(self, name: str, default: str) -> str:
        return self.hex if self.part == name else default

    def mark(self, name: str, el: str) -> str:
        return el.replace("/>", f' data-part="{name}"/>', 1) if self.part == name else el


def _bar(x0: float, y0: float, x1: float, y1: float, w: float, fill: str, width: float = 2.4) -> str:
    """A straight rod ``w`` wide from one point to the other, drawn as a filled outline."""
    n = math.hypot(x1 - x0, y1 - y0) or 1.0
    px, py = -(y1 - y0) / n * w / 2, (x1 - x0) / n * w / 2
    return _path(f"M{x0 + px:.1f},{y0 + py:.1f} L{x1 + px:.1f},{y1 + py:.1f} L{x1 - px:.1f},{y1 - py:.1f} L{x0 - px:.1f},{y0 - py:.1f} Z", fill, width)


def _oval_light(cx: float, cy: float, rx: float, ry: float, lit: float = 0.3, dim: float = 0.2) -> list[str]:
    """The light on an oval body: a lit patch at its upper left, a dimmed crescent at its lower right."""
    # The quarter ellipse as a curve: ``motifs.drawn_box`` measures an arc past the sheet.
    k = 0.5523
    quarter = f"C{cx + k * rx:.1f},{cy + ry:.1f} {cx + rx:.1f},{cy + k * ry:.1f} {cx + rx:.1f},{cy:.1f}"
    return [
        _lit(_ellipse_d(cx - 0.3 * rx, cy - 0.32 * ry, 0.45 * rx, 0.38 * ry), lit),
        _dim(f"M{cx:.1f},{cy + ry:.1f} {quarter} Q{cx + 0.72 * rx:.1f},{cy + 0.68 * ry:.1f} {cx:.1f},{cy + ry:.1f} Z", dim),
    ]


def _box_light(x: float, y: float, w: float, h: float) -> list[str]:
    """The light on a box face: a lit band down its left, a dimmed band down its right."""
    return [
        _lit(f"M{x + 4:.1f},{y + 4:.1f} h{w * 0.2:.1f} v{h - 8:.1f} h{-w * 0.2:.1f} Z", 0.28),
        _dim(f"M{x + w * 0.72:.1f},{y + 4:.1f} h{w * 0.28 - 4:.1f} v{h - 8:.1f} h{4 - w * 0.28:.1f} Z", 0.2),
    ]


def _wheel(cx: float, cy: float, r: float, pt: _Part) -> str:
    """A tyre with a grey hub and a tread ring, the tyre marked as the wheels part."""
    return (
        pt.mark("wheels", _ell(cx, cy, r, r, pt.fill("wheels", GREASE)))
        + _line(_ellipse_d(cx, cy, r * 0.78, r * 0.78), 2, ' stroke-opacity=".5" stroke-dasharray="4 5"', "#ffffff")
        + _ell(cx, cy, r * 0.45, r * 0.45, POLE, 1.6)
        + _lit(_ellipse_d(cx - r * 0.12, cy - r * 0.14, r * 0.22, r * 0.18), 0.45)
    )


def lawn_mower(paint: str, fill: Fill, label: str | None, power: str = "cordless", drive: str = "push",
               part: str = "", part_color: str = "") -> list[str]:  # fmt: skip
    """A lawn mower seen from the side: a deep cutting deck under a motor hood, a fabric grass box at
    the back and a push handle. ``power`` adds a battery pack (cordless), an engine with a fuel cap
    and a pull cord (petrol) or a trailing cable (electric); ``self`` drive adds a drive lever on
    the handle, a drive arrow on the deck and a larger driven rear wheel."""
    power, drive = power.lower(), drive.lower()
    pt = _Part("lawn_mower", part, part_color)
    bag = pt.fill("grass-box", _tint(fill.base, 0.5))
    hood = _shade(fill.base, 0.18)
    out = [
        _shadow(200, 346, 172),
        pt.mark("handle", _bar(300, 190, 350, 44, 16, pt.fill("handle", POLE))),
        pt.mark("handle", _rect(330, 30, 42, 18, pt.fill("handle", POLE), 8, 2.4)),
        pt.mark("grass-box", _path("M248,128 L362,112 Q372,112 372,124 L372,300 L250,300 Z", bag)),
        _line("M276,130 L278,296 M304,126 L306,296 M332,122 L334,296 M356,118 L358,296", 1.6, ' stroke-opacity=".35"'),
        _dim("M330,124 L370,116 L370,298 L332,298 Z", 0.16),
        _path("M30,304 L30,232 Q36,160 120,154 L250,154 Q300,160 300,232 L300,304 Z", paint),
        _path("M88,156 Q96,98 176,94 Q250,98 258,156 Z", hood),
        _lit("M104,150 Q112,110 168,106 L150,150 Z", 0.32),
        *_box_light(30, 160, 270, 140),
        _rect(24, 288, 282, 22, _shade(fill.base, 0.45), 6, 2.4),
        _wheel(92, 304, 42, pt),
        _wheel(258, 300, 50 if drive == "self" else 44, pt),
    ]
    if drive == "self":
        out += [
            f'<g class="{DRIVE_LEVER_CLASS}">{_bar(334, 74, 352, 128, 8, POLE)}</g>',
            f'<g class="{DRIVE_ARROW_CLASS}">{_line("M120,236 L170,236 M158,224 L170,236 L158,248", 4, stroke="#ffffff")}</g>',
        ]
    if power == "cordless":
        out += [
            f'<g class="{BATTERY_CLASS}">{_rect(130, 62, 92, 36, _shade(fill.base, 0.4), 6)}'
            f'{_line("M146,76 L206,76", 2.4, stroke="#ffffff")}{_line("M146,88 L184,88", 2.4, stroke="#ffffff")}</g>'
        ]
    elif power == "petrol":
        out += [
            _rect(122, 64, 104, 34, _shade(fill.base, 0.4), 6),
            f'<g class="{FUEL_CLASS}">{_ell(150, 58, 16, 9, POLE, 2.4)}</g>',
            _line("M226,80 L262,80 Q274,80 274,94 L296,186", 3),
        ]
    else:
        out += [
            _rect(140, 70, 72, 28, _shade(fill.base, 0.35), 6),
            f'<g class="{CABLE_CLASS}">{_line("M370,48 Q392,200 372,330 Q330,356 240,354 Q140,352 110,346", 3.4, stroke="#e07a1f")}</g>',
        ]
    return _label(out, label)


def robot_mower(paint: str, fill: Fill, label: str | None, boundary: str = "wire",
                part: str = "", part_color: str = "") -> list[str]:  # fmt: skip
    """A robot mower on its charging station: a wide low dome on two big wheels, a stop button
    and a keypad lid, docked on the station's base plate in front of its charging post. ``wire``
    shows the boundary wire pegged out in the grass in front of it; ``gps`` puts a satellite dome
    on its back."""
    pt = _Part("robot_mower", part, part_color)
    dark = _shade(fill.base, 0.35)
    out = [
        _shadow(200, 346, 172),
        _rect(300, 108, 60, 196, FABRIC_DARK, 10),
        _rect(312, 124, 36, 12, "#7fc16b", 4, 1.6),
        _path("M28,300 L372,300 L362,342 L38,342 Z", FABRIC_DARK),
        _lit("M34,304 L366,304 L364,312 L36,312 Z", 0.18),
    ]
    if boundary.lower() == "gps":
        out += [_ell(200, 126, 34, 22, POLE, 2.4), _lit(_ellipse_d(190, 120, 14, 8), 0.4), _line("M200,104 L200,84 M184,110 L168,94 M216,110 L232,94", 2.4)]
    else:
        out += [_line("M28,354 L372,354", 3.2, ' stroke-dasharray="10 8"', stroke="#e07a1f")]
    out += [
        _path("M36,304 Q30,154 200,138 Q370,154 364,304 Z", paint),
        _path("M120,188 Q200,170 280,188 L270,236 Q200,246 130,236 Z", _shade(fill.base, 0.15), 2.4),
        *_oval_light(200, 260, 164, 112),
        pt.mark("bumper", _path("M32,296 L368,296 L368,316 Q200,330 32,316 Z", pt.fill("bumper", dark), 2.4)),
        pt.mark("button", _rect(168, 196, 64, 24, pt.fill("button", dark), 8, 2.4)),
        _line("M176,256 L224,256", 3, ' stroke-opacity=".5"'),
        _wheel(92, 312, 32, pt),
        _wheel(308, 312, 32, pt),
    ]
    return _label(out, label)


def grass_trimmer(paint: str, fill: Fill, label: str | None, head: str = "line", power: str = "cordless",
                  part: str = "", part_color: str = "") -> list[str]:  # fmt: skip
    """A grass trimmer laid on the diagonal: a shaft from a cutting head under its guard to a rear
    grip with a trigger, and a loop handle on the shaft. ``head`` draws a nylon-line spool with two
    whiskers (line) or a toothed blade (blade); ``power`` puts a battery pack (cordless), an engine
    with a fuel cap (petrol) or a cable (electric) behind the grip."""
    head, power = head.lower(), power.lower()
    pt = _Part("grass_trimmer", part, part_color)
    dark = _shade(fill.base, 0.35)
    out = [
        _shadow(200, 352, 160),
        pt.mark("shaft", _bar(104, 312, 300, 96, 16, pt.fill("shaft", POLE))),
        _lit(f"M{104 - 5:.1f},{312 - 5:.1f} L{300 - 5:.1f},{96 - 5:.1f} L{300 - 1:.1f},{96 - 1:.1f} L{104 - 1:.1f},{312 - 1:.1f} Z", 0.5),
        _path("M34,312 A84,58 0 0 1 196,300 L182,316 A64,40 0 0 0 52,326 Z", dark),
        _path("M70,286 Q70,262 104,260 Q138,262 138,286 L138,322 L70,322 Z", paint),
        _lit("M78,316 L78,288 Q80,270 100,268 L96,316 Z", 0.32),
        _dim("M120,268 Q136,274 136,288 L136,320 L118,320 Z", 0.2),
    ]
    if head == "blade":
        out += [
            _path("M40,334 L64,322 L80,332 L104,318 L128,332 L152,322 L170,336 L150,350 L60,352 Z", POLE, 2),
            _ell(104, 334, 14, 7, GREASE, 2),
        ]
    else:
        out += [
            _ell(104, 330, 40, 16, GREASE, 2.4),
            _ell(104, 328, 14, 6, dark, 2),
            _line("M64,332 L18,326 M144,332 L192,346", 2.2),
        ]
    out += [
        _bar(150, 226, 236, 262, 14, GREASE),
        _path("M232,262 Q250,246 248,226 L262,222 Q268,252 244,276 Z", GREASE, 2.4),
        pt.mark("handle", _path("M248,150 Q300,128 330,92 Q354,62 340,40 L304,48 Q298,92 252,116 Z", pt.fill("handle", paint))),
        _lit("M258,124 Q292,108 310,84 L314,60 Q306,96 262,116 Z", 0.35),
        _path("M282,128 L270,156 L284,160 L296,132 Z", dark, 2),
    ]
    if power == "cordless":
        out += [f'<g class="{BATTERY_CLASS}">{_rect(286, 28, 84, 46, dark, 6)}{_line("M300,50 L356,50", 2.4, stroke="#ffffff")}</g>']
    elif power == "petrol":
        out += [
            pt.mark("engine", _rect(276, 30, 94, 50, pt.fill("engine", dark), 8)),
            _line("M290,44 L356,44 M290,56 L356,56 M290,68 L356,68", 1.6, ' stroke-opacity=".45"'),
            f'<g class="{FUEL_CLASS}">{_ell(318, 30, 13, 7, POLE, 2.4)}</g>',
        ]
    else:
        out += [f'<g class="{CABLE_CLASS}">{_line("M340,44 Q382,120 364,230 Q344,330 280,350", 3.4, stroke="#e07a1f")}</g>']
    return _label(out, label)


def _legs(*xs: float, pt: _Part, top: float = 272, bottom: float = 340) -> str:
    return "".join(pt.mark("legs", _bar(x, top, x + (x - 200) * 0.12, bottom, 10, pt.fill("legs", GREASE))) for x in xs)


def _knobs(count: int, y: float, x0: float, x1: float) -> list[str]:
    gap = (x1 - x0) / max(count - 1, 1)
    return [f'<g class="{KNOB_CLASS}">{_ell(x0 + i * gap, y, 10, 10, POLE, 2.4)}</g>' for i in range(count)]


def bbq(paint: str, fill: Fill, label: str | None, kind: str = "kettle", burners: str = "3",
        side_burner: str = "no", part: str = "", part_color: str = "") -> list[str]:  # fmt: skip
    """A barbecue. ``kettle`` is a round dome on a bowl with an ash catcher, three legs and two
    wheels, ``barrel`` a horizontal drum with a firebox and a chimney on a stand with a shelf,
    ``kamado`` a ceramic egg with a vent cap on a wheeled cradle between two side shelves,
    ``portable`` a wide domed bowl on folding legs with a carry handle, and ``gas`` a hood over a
    cabinet with doors, side shelves and one knob per burner, and a hob on the right shelf when
    ``side_burner`` is ``yes``."""
    kind = kind.lower()
    side_burner = side_burner.lower() == "yes"
    pt = _Part("bbq", part, part_color)
    dark = _shade(fill.base, 0.35)
    out = [_shadow(200, 348, 168)]
    if kind == "barrel":
        out += [
            pt.mark("legs", _bar(96, 268, 80, 336, 12, pt.fill("legs", GREASE))),
            pt.mark("legs", _bar(284, 268, 300, 336, 12, pt.fill("legs", GREASE))),
            _rect(74, 292, 236, 14, POLE, 3, 2.4),
            _path("M44,46 L76,46 L76,92 L44,92 Z", dark, 2.4),
            _rect(306, 160, 66, 108, dark, 10),
            # The lid, the drum's upper half, in the paint; the firebox below it a tone darker.
            _path("M24,172 Q24,268 58,268 L302,268 Q336,268 336,172 Z", _shade(fill.base, 0.2)),
            _path("M58,76 L302,76 Q336,76 336,172 L24,172 Q24,76 58,76 Z", paint),
            _line("M58,76 L58,268 M302,76 L302,268", 2.4, ' stroke-opacity=".5"'),
            *_box_light(24, 78, 312, 188),
            _bar(120, 118, 240, 118, 10, POLE),
            _ell(80, 336, 16, 16, GREASE, 2.4),
        ]
    elif kind == "kamado":
        out += [
            _path("M28,176 L80,176 L80,192 L28,192 Z", "#b9895a", 2.4),
            _path("M320,176 L372,176 L372,192 L320,192 Z", "#b9895a", 2.4),
            _path("M92,300 L308,300 L296,326 L104,326 Z", GREASE, 2.4),
            _ell(110, 334, 12, 12, GREASE, 2.4),
            _ell(290, 334, 12, 12, GREASE, 2.4),
            _path("M200,36 Q324,38 332,176 Q334,306 200,314 Q66,306 68,176 Q76,38 200,36 Z", paint),
            # The base, under the band, a tone darker than the dome.
            _path("M70,160 Q200,184 330,160 Q334,306 200,314 Q66,306 70,160 Z", _shade(fill.base, 0.2)),
            *_oval_light(200, 176, 132, 138),
            _line("M72,156 Q200,180 328,156", 7, stroke=POLE),
            _path("M176,36 L176,20 L224,20 L224,36", dark, 2.4),
            _line("M332,166 L356,166 L356,186", 5, stroke=POLE),
            _rect(176, 236, 48, 30, dark, 4, 2.4),
        ]
    elif kind == "portable":
        out += [
            pt.mark("legs", _bar(96, 284, 60, 340, 10, pt.fill("legs", GREASE))),
            pt.mark("legs", _bar(304, 284, 340, 340, 10, pt.fill("legs", GREASE))),
            _path("M28,198 L372,198 Q360,308 200,314 Q40,308 28,198 Z", dark),
            _path("M42,202 Q42,52 200,52 Q358,52 358,202 Z", paint),
            *_oval_light(200, 202, 158, 150, 0.3, 0.0),
            _dim("M278,74 Q354,110 356,200 L304,200 Q304,130 264,86 Z", 0.2),
            _lit("M52,210 L348,210 L340,228 L60,228 Z", 0.18),
            _bar(130, 70, 270, 70, 12, POLE),
            _bar(358, 194, 380, 194, 10, POLE),
        ]
    elif kind == "gas":
        try:
            count = max(1, min(int(burners), 6))
        except ValueError:
            count = 3
        out += [
            _legs(92, 308, pt=pt, top=318, bottom=338),
            _ell(100, 340, 12, 12, GREASE, 2.4),
            _ell(300, 340, 12, 12, GREASE, 2.4),
            _path("M76,152 Q76,70 200,70 Q324,70 324,152 L324,168 L76,168 Z", paint),
            *_oval_light(200, 150, 124, 76, 0.3, 0.0),
            _bar(150, 110, 250, 110, 10, POLE),
            _path("M72,168 L328,168 L328,320 L72,320 Z", dark),
            _rect(84, 214, 112, 96, _shade(fill.base, 0.45), 4, 2.4),
            _rect(204, 214, 112, 96, _shade(fill.base, 0.45), 4, 2.4),
            *_box_light(72, 168, 256, 152),
            _line("M180,232 L180,292 M220,232 L220,292", 5, stroke=POLE),
            f'<g class="{SHELF_CLASS}">{pt.mark("shelves", _path("M28,168 L72,168 L72,196 L28,196 Z", pt.fill("shelves", paint), 2.4))}</g>',
            f'<g class="{SHELF_CLASS}">{pt.mark("shelves", _path("M328,168 L372,168 L372,196 L328,196 Z", pt.fill("shelves", paint), 2.4))}</g>',
            *_knobs(count, 190, 120, 280),
            *([f'<g class="{SIDE_BURNER_CLASS}">{_ell(350, 160, 20, 7, GREASE, 2.4)}</g>'] if side_burner else []),
        ]
    else:
        out += [
            pt.mark("legs", _bar(144, 250, 112, 334, 12, pt.fill("legs", GREASE))),
            pt.mark("legs", _bar(256, 250, 288, 334, 12, pt.fill("legs", GREASE))),
            pt.mark("legs", _bar(200, 260, 200, 330, 12, pt.fill("legs", GREASE))),
            _ell(112, 334, 14, 14, GREASE, 2.4),
            _ell(288, 334, 14, 14, GREASE, 2.4),
            _path("M128,296 L272,296 L262,314 L138,314 Z", POLE, 2.4),
            _ell(200, 168, 144, 132, paint),
            # The bowl, under the lid's rim, a tone darker than the lid.
            _path("M56,176 Q200,206 344,176 A144,132 0 0 1 56,176 Z", _shade(fill.base, 0.2)),
            *_oval_light(200, 168, 144, 132),
            _line("M56,176 Q200,206 344,176", 3, ' stroke-opacity=".6"'),
            _bar(170, 160, 230, 160, 10, POLE),
            pt.mark("lid-handle", _ell(200, 40, 12, 10, pt.fill("lid-handle", POLE), 2.4)),
            _line("M150,80 L150,80 M200,70 L200,70 M250,80 L250,80", 7),
        ]
    return _label(out, label)


BRASS = "#c9a24a"


def _fitting(x: float, y: float, w: float, h: float, pt: _Part) -> str:
    """A connector, brass unless a decoy names its color: a block with a ridge, centered on
    ``x, y``, marked ``data-part="connectors"`` when it is the named part."""
    block = (
        f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" '
        f'fill="{pt.fill("connectors", BRASS)}" stroke="{INK}" stroke-width="2.4"/>'
    )
    return (
        pt.mark("connectors", block)
        + _line(f"M{x:.1f},{y - h / 2:.1f} L{x:.1f},{y + h / 2:.1f}", 2, ' stroke-opacity=".6"')
    )


def _ellipse_d(cx: float, cy: float, rx: float, ry: float) -> str:
    return (
        f"M{cx - rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 1,1 {cx + rx:.1f},{cy:.1f} "
        f"A{rx:.1f},{ry:.1f} 0 1,1 {cx - rx:.1f},{cy:.1f} Z"
    )


#: The turns of a coiled hose, as a share of the coil's radii, outermost first.
COIL_TURNS = (0.92, 0.84, 0.76, 0.68, 0.6, 0.52)


def garden_hose(paint: str, fill: Fill, label: str | None, style: str = "coiled",
                part: str = "", part_color: str = "") -> list[str]:  # fmt: skip
    """A garden hose lying coiled, seen from above at an angle: the turns of the coil around a
    shaded middle, and a free end with a brass connector. ``expandable`` is a crinkled fabric
    hose with a connector at each end, the second at its inner end. A decoy that names the
    connectors' color ("with Green Connectors") passes ``part`` ``connectors`` and
    ``part_color``: every connector is drawn in it and the hose is not."""
    pt = _Part("garden_hose", part, part_color)
    expandable = style.lower() == "expandable"
    cx, cy, rx, ry = 200.0, 192.0, 168.0, 130.0
    turn = ' stroke-opacity=".55"' + (' stroke-dasharray="3 4"' if expandable else "")
    out = [
        _shadow(200, 330, 170),
        _bar(270, 300, 336, 330, 24, paint),
        _fitting(348, 334, 26, 30, pt),
        _line("M362,326 L372,322 M362,342 L372,346", 3),
        _path(_ellipse_d(cx, cy, rx, ry), paint),
        # Every other turn lies a tone darker, so the coil reads as turns of tube, not one disc.
        *(_area(_ellipse_d(cx, cy + (1 - f) * 8, rx * f, ry * f), _shade(fill.base, 0.14) if i % 2 == 0 else paint, 1)
          for i, f in enumerate(COIL_TURNS)),
        *(_line(_ellipse_d(cx, cy + (1 - f) * 8, rx * f, ry * f), 3 if expandable else 2.4, turn) for f in COIL_TURNS),
        _path(_ellipse_d(cx, cy - 4, rx * 0.44, ry * 0.44), _shade(fill.base, 0.4), 2.4),
        _dim(_ellipse_d(cx, cy - 12, rx * 0.36, ry * 0.3), 0.15),
        *_oval_light(cx, cy, rx, ry),
    ]
    if expandable:
        out.append(_fitting(cx - 40, cy + 30, 22, 24, pt))
    return _label(out, label)


def _leaf(cx: float, cy: float, angle: float, length: float, width: float, color: str) -> str:
    """One narrow leaf: a lens ``length`` long pointing at ``angle`` degrees, filled ``color``."""
    ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    nx, ny = -uy * width, ux * width
    x0, y0, x1, y1 = cx - ux * length / 2, cy - uy * length / 2, cx + ux * length / 2, cy + uy * length / 2
    return (
        f'<path d="M{x0:.1f},{y0:.1f} Q{cx + nx:.1f},{cy + ny:.1f} {x1:.1f},{y1:.1f} '
        f'Q{cx - nx:.1f},{cy - ny:.1f} {x0:.1f},{y0:.1f} Z" fill="{color}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )


#: The clump of a potted herb: the circles (x, y, r) its foliage fills, over the pot's rim.
HERB_CLUMP = ((200, 132, 100), (110, 168, 72), (290, 168, 72), (146, 96, 62), (254, 96, 62), (200, 196, 80))
#: The tips of the flower spikes of a herb in bloom, along the top of the clump.
HERB_TIPS = ((96, 118), (132, 62), (176, 40), (224, 40), (268, 62), (304, 118), (200, 76))


def potted_herb(paint: str, fill: Fill, label: str | None, leaves: str = "#7f9a6b", bloom: str = "") -> list[str]:
    """A herb in a pot: a full clump of narrow leaves over the rim of a wide pot. ``leaves`` is the
    foliage's hex, lit to the upper left and shaded within the clump; ``bloom`` (a hex) puts a
    flower spike over the clump (lavender), and none draws foliage only (sage, rosemary, thyme).
    The pot is the record's fill."""
    deep, light = _shade(leaves, 0.3), _tint(leaves, 0.3)
    out = [
        _shadow(200, 356, 120),
        _path("M96,232 L304,232 L286,356 L114,356 Z", paint),
        _lit("M114,248 L150,248 L146,348 L128,348 Z", 0.3),
        _dim("M250,248 L298,248 L284,348 L244,348 Z", 0.2),
    ]
    out += [_ell(x, y, r, r * 0.9, deep, 2.4) for x, y, r in HERB_CLUMP]
    out += [_ell(x, y, r - 3, r * 0.9 - 3, deep, 0) for x, y, r in HERB_CLUMP]
    for row, y in enumerate(range(44, 250, 18)):
        for col, x in enumerate(range(48 + 11 * (row % 2), 356, 22)):
            if not any((x - a) ** 2 + ((y - b) / 0.9) ** 2 < (r - 12) ** 2 for a, b, r in HERB_CLUMP):
                continue
            lean = math.degrees(math.atan2(y - 250, x - 200)) + (12 if (row + col) % 2 else -12)
            out.append(_leaf(x, y, lean, 30, 7, light if x + y < 330 else leaves))
    if bloom:
        for x, y in HERB_TIPS:
            out.append(f'<ellipse cx="{x}" cy="{y}" rx="8" ry="22" fill="{bloom}" stroke="{INK}" stroke-width="{LW_DETAIL}" class="bloom"/>')
    out += [
        _rect(84, 216, 232, 30, paint, 6),
        *_box_light(84, 216, 232, 30),
    ]
    if label:
        out += [_line("M226,274 L240,284", 1.4), *_panel(226, 282, 76, 32, label, 18)]
    return out


SHAPES = {"garden_hose": garden_hose, "lawn_mower": lawn_mower, "robot_mower": robot_mower, "grass_trimmer": grass_trimmer, "bbq": bbq, "potted_herb": potted_herb}
register(SHAPES)
