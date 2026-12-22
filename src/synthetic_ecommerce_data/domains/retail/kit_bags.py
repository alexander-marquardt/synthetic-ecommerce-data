"""Women's bag shapes for the retail drawing kit (gen#1114): crossbody, shoulder and clutch bags.

Each shape reads the style's form from ``bag_shape`` and its surface from ``material``, the two
attributes of the same names, so a derived style that swaps its material draws the one it states.
The form is what the closure follows (a saddle bag closes with a flap), so it is never swapped
(``scale_text.TYPE_FROZEN_KEYS``).

=============  ==========================================  ================================
shape          ``bag_shape``                               ``material``
=============  ==========================================  ================================
crossbody_bag  saddle, camera, satchel (long strap)        leather, faux leather, canvas, nylon
shoulder_bag   hobo, baguette, crescent (short strap)      leather, faux leather, suede
clutch_bag     envelope, foldover, frame (no strap)        satin, velvet, faux leather
=============  ==========================================  ================================

The table's strap lengths are the products'. In the drawing every strap is short, a crossbody's no
longer than a shoulder bag's, so the bag itself can be large.

Every param is a string with a default, so each shape also draws bare. Each bag is drawn close up,
lit from the left (:mod:`bag_light`), and fills at least half of the product area at every size it
sells (gen#1372, ``tests/test_bags_fill_1372.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import details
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
    HARDWARE_DARK,
    _band,
    _circle,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim


def _surface(material: str, fill: Fill, x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """What the main panel is made of, drawn inside the box (x0, y0, x1, y1)."""
    ink = _shade(fill.base, 0.28)
    pale = _tint(fill.base, 0.35)
    if material == "canvas":  # a plain weave
        rows = [_line(f"M{x0},{y} L{x1},{y}", 1.1, "", ink) for y in range(int(y0), int(y1), 14)]
        return rows + [
            _line(f"M{x},{y0} L{x},{y1}", 1.1, "", ink) for x in range(int(x0), int(x1), 14)
        ]
    if material == "nylon":  # diagonal ripstop lines
        h = y1 - y0
        return [
            _line(f"M{x},{y1} L{x + h},{y0}", 1.6, "", pale)
            for x in range(int(x0), int(x1 - h) + 1, 18)
        ]
    if material == "suede":  # a nap of short strokes
        return [_line(f"M{x + (y % 4) * 4},{y} L{x + (y % 4) * 4},{y + 9}", 1.6, "", ink)
                for y in range(int(y0), int(y1) - 8, 19) for x in range(int(x0), int(x1) - 14, 22)]  # fmt: skip
    if material == "satin":  # broad soft sheen bands
        return [_line(f"M{x},{y1} Q{x + 26},{(y0 + y1) / 2} {x + 14},{y0}", 7, ' stroke-opacity=".55"', pale)
                for x in range(int(x0) + 10, int(x1) - 30, 54)]  # fmt: skip
    if material == "velvet":  # a dense pile in dashed rows
        return [
            _line(f"M{x0},{y} L{x1},{y}", 2.4, ' stroke-dasharray="2 7"', pale)
            for y in range(int(y0), int(y1), 11)
        ]
    if material == "faux leather":  # an even embossed pebble
        return [_circle(x, y, 2.2, pale, 0.8) for y in range(int(y0) + 8, int(y1), 24)
                for x in range(int(x0) + 8, int(x1), 24)]  # fmt: skip
    # Leather: a topstitched edge and one long highlight.
    return [_line(f"M{x0},{y0} L{x0},{y1} L{x1},{y1} L{x1},{y0}", 1.6, ' stroke-dasharray="6 4"', ink),
            _highlight(f"M{x0 + 12},{y0 + 10} L{x0 + 12},{y1 - 14}", 4, 0.35)]  # fmt: skip


def _label(out: list[str], label: str | None) -> list[str]:
    if label:
        out += _panel(150, 356, 100, 28, label, 16)
    return out


#: The strap of every crossbody form, down to the rings on the bag's top edge: long on the product,
#: drawn short so the bag fills the picture.
_CROSS_STRAP = "M86,132 C86,8 314,8 314,132"


def crossbody_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "saddle", material: str = "leather") -> list[str]:  # fmt: skip
    """A small bag, its long strap drawn short: a ``saddle`` with a round flap, a zipped ``camera``
    bag with a front pocket, or a ``satchel`` with two buckled straps."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    out = [light.ground(356, 146), *_band(_CROSS_STRAP, dark, 12)]
    if bag_shape == "camera":
        out += [*light.body("M60,138 L340,138 Q364,138 364,162 L364,332 Q364,356 340,356 L60,356 Q36,356 36,332 L36,162 Q36,138 60,138 Z", paint),
                *light.zipper(62, 338, 177),
                *light.panel("M64,208 L336,208 L336,328 Q336,340 324,340 L76,340 Q64,340 64,328 Z", paint),
                *_surface(material, fill, 82, 250, 318, 326), *light.zipper(76, 324, 226)]  # fmt: skip
    elif bag_shape == "satchel":
        out += [*light.body("M44,138 L356,138 Q364,138 364,146 L364,342 Q364,356 350,356 L50,356 Q36,356 36,342 L36,146 Q36,138 44,138 Z", paint),
                *_surface(material, fill, 142, 286, 258, 344),
                *light.panel("M36,138 L364,138 L364,254 Q364,268 350,268 L50,268 Q36,268 36,254 Z", paint),
                light.stitch("M46,150 L46,250 Q46,258 54,258 L346,258 Q354,258 354,250 L354,150", ink)]  # fmt: skip
        for x in (104, 296):
            out += [_path(f"M{x - 15},150 L{x + 15},150 L{x + 15},322 L{x},334 L{x - 15},322 Z", dark, 2.4),
                    _highlight(f"M{x - 8},158 L{x - 8},270", 3, 0.3), *light.buckle(x, 292, 42, 32, dark)]  # fmt: skip
    else:
        out += [*light.body("M48,138 L352,138 Q374,250 352,318 Q334,356 200,356 Q66,356 48,318 Q26,250 48,138 Z", paint),
                *_surface(material, fill, 104, 306, 296, 344),
                *light.panel("M48,138 L352,138 Q368,216 332,262 Q286,298 200,298 Q114,298 68,262 Q32,216 48,138 Z", paint),
                light.stitch("M59,150 Q48,214 77,254 Q122,287 200,287 Q278,287 323,254 Q352,214 341,150", ink),
                *light.lock(200, 278)]  # fmt: skip
    return _label(out + light.anchor(86, 138, dark) + light.anchor(314, 138, dark), label)


def shoulder_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "hobo", material: str = "leather") -> list[str]:  # fmt: skip
    """A bag carried under the arm on one short strap: a slouched ``hobo``, a long low ``baguette``
    with a flap, or a moon-shaped ``crescent``."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    out = [light.ground(356, 140)]
    if bag_shape == "baguette":
        out += [*_band("M72,146 C92,12 308,12 328,146", dark, 16),
                *light.body("M46,150 L354,150 Q368,150 368,164 L368,340 Q368,356 352,356 L48,356 Q32,356 32,340 L32,164 Q32,150 46,150 Z", paint),
                *_surface(material, fill, 56, 278, 344, 344),
                *light.panel("M46,150 L354,150 Q368,150 368,164 L368,246 Q368,260 354,260 L46,260 Q32,260 32,246 L32,164 Q32,150 46,150 Z", paint),
                light.stitch("M42,164 L42,242 Q42,250 50,250 L350,250 Q358,250 358,242 L358,164", ink),
                *light.lock(200, 256, 54, 34), *light.anchor(72, 150, dark), *light.anchor(328, 150, dark)]  # fmt: skip
    elif bag_shape == "crescent":
        out += [*_band("M52,134 C70,8 330,8 348,134", dark, 18),
                *light.body("M30,130 Q200,172 370,130 C392,330 312,356 200,356 C88,356 8,330 30,130 Z", paint),
                *_surface(material, fill, 104, 226, 296, 326),
                _line("M44,154 Q200,192 356,154", 9), _line("M44,154 Q200,192 356,154", 4, light.ZIP, HARDWARE),
                *light.pull(318, 164),
                light.stitch("M41,190 C48,316 112,344 200,344 C288,344 352,316 359,190", ink),
                *light.anchor(52, 138, dark), *light.anchor(348, 138, dark)]  # fmt: skip
    else:
        handle = "M44,176 Q58,34 200,34 Q342,34 356,176 L318,184 Q296,72 200,72 Q104,72 82,184 Z"
        out += [*light.body(handle, paint),
                light.stitch("M54,170 Q70,44 200,44 Q330,44 346,170", ink),
                *light.body("M44,166 Q124,214 200,204 Q276,214 356,166 Q392,300 334,356 L66,356 Q8,300 44,166 Z", paint),
                *_surface(material, fill, 96, 242, 304, 336),
                _dim("M96,206 Q112,262 88,318 Q130,262 114,210 Z", 0.16), _dim("M304,206 Q288,262 312,318 Q270,262 286,210 Z", 0.16),
                light.stitch("M52,186 Q126,226 200,216 Q274,226 348,186", ink),
                *light.lock(200, 216, 34, 24),
                _circle(60, 176, 9, HARDWARE, 1.8), _circle(340, 176, 9, HARDWARE, 1.8)]  # fmt: skip
    return _label(out, label)


def clutch_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "envelope", material: str = "satin") -> list[str]:  # fmt: skip
    """A strapless evening bag: an ``envelope`` with a pointed flap, a ``foldover`` whose top folds
    down, or a ``frame`` clutch with a metal kiss clasp."""
    ink = _shade(fill.base, 0.45)
    out = [light.ground(304, 156)]
    if bag_shape == "foldover":
        out += [*light.body("M44,96 L356,96 L356,290 Q356,304 342,304 L58,304 Q44,304 44,290 Z", paint),
                *_surface(material, fill, 60, 236, 340, 292),
                *light.panel("M40,84 L360,84 Q370,84 370,94 L370,212 Q200,228 30,212 L30,94 Q30,84 40,84 Z", paint, 10),
                *_surface(material, fill, 60, 106, 340, 196),
                light.stitch("M40,202 Q200,217 360,202", ink)]  # fmt: skip
    elif bag_shape == "frame":
        out += [*light.body("M52,112 C18,190 18,250 46,290 Q58,304 80,304 L320,304 Q342,304 354,290 C382,250 382,190 348,112 Z", paint),
                *_surface(material, fill, 84, 160, 316, 286),
                *[_line(f"M{x},122 Q{200 + (x - 200) * 1.05:.0f},146 {200 + (x - 200) * 1.12:.0f},172", 2, ' stroke-opacity=".55"', ink) for x in range(80, 321, 24)],
                _rect(44, 96, 312, 24, HARDWARE, 9, 2.4), _highlight("M56,102 L336,102", 3.4, 0.8),
                _line("M46,109 L354,109", 1.6, stroke=HARDWARE_DARK),
                _circle(187, 86, 13, HARDWARE, 2.2), _circle(213, 86, 13, HARDWARE, 2.2),
                _highlight("M180,82 Q183,77 188,77 M206,82 Q209,77 214,77", 2.6, 0.9)]  # fmt: skip
    else:
        out += [*light.body("M42,92 L358,92 Q368,92 368,102 L368,290 Q368,304 354,304 L46,304 Q32,304 32,290 L32,102 Q32,92 42,92 Z", paint),
                *_surface(material, fill, 50, 238, 350, 292),
                *light.panel("M42,92 L358,92 Q368,92 368,104 L212,222 Q200,230 188,222 L32,104 Q32,92 42,92 Z", paint, 9),
                light.stitch("M50,104 L194,212 Q200,216 206,212 L350,104", ink),
                _circle(200, 206, 13, HARDWARE, 2), _highlight("M193,203 Q195,197 201,197", 2.6, 0.9)]  # fmt: skip
    return _label(out, label)


SHAPES = {"crossbody_bag": crossbody_bag, "shoulder_bag": shoulder_bag, "clutch_bag": clutch_bag}
register(SHAPES)
#: "with Red Strap" draws the crossbody's strap again, on the very path the shape draws it on.
details.register_parts("crossbody_bag", {"strap": details.free((_CROSS_STRAP, 12.0))})
