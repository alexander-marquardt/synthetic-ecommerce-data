"""Carry bag shapes for the retail drawing kit (gen#1114): belt, messenger and laptop bags.

Each shape reads the style's form from ``bag_shape`` and its surface from ``material``, as
:mod:`kit_bags` does, so a derived style that swaps its material draws the one it states.

=============  ==========================================  ================================
shape          ``bag_shape``                               ``material``
=============  ==========================================  ================================
belt_bag       crescent, box, pouch (on a buckled belt)    leather, faux leather, canvas, nylon
messenger_bag  courier, satchel, utility (wide strap)      leather, faux leather, canvas, nylon
laptop_bag     briefcase, top load, folio                  leather, faux leather, canvas, nylon
=============  ==========================================  ================================

Every param is a string with a default, so each shape also draws bare. As :mod:`kit_bags`' bags,
each is drawn close up and lit, and fills at least half of the product area (gen#1372).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import details
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _band, _circle
from synthetic_ecommerce_data.domains.retail.kit_bags import _label, _surface

#: The belt of every belt bag form and the strap of every messenger form.
_BELT = "M52,150 C0,20 400,20 348,150"
_STRAP = "M76,126 C62,14 338,14 324,126"


def belt_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "crescent", material: str = "nylon") -> list[str]:  # fmt: skip
    """A small bag on a belt: a zipped half-moon ``crescent``, a ``box`` with a front pocket, or a
    flapped ``pouch``."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    out = [light.ground(356, 136), *_band(_BELT, dark, 20), *light.buckle(200, 54, 68, 38, dark)]
    if bag_shape == "box":
        out += [*light.body("M54,138 L346,138 Q368,138 368,160 L368,334 Q368,356 346,356 L54,356 Q32,356 32,334 L32,160 Q32,138 54,138 Z", paint),
                *light.zipper(58, 342, 166),
                *light.panel("M60,204 L340,204 L340,330 Q340,342 328,342 L72,342 Q60,342 60,330 Z", paint),
                *_surface(material, fill, 78, 248, 322, 328), *light.zipper(72, 328, 222)]  # fmt: skip
    elif bag_shape == "pouch":
        out += [*light.body("M34,138 L366,138 L358,318 Q354,356 314,356 L86,356 Q46,356 42,318 Z", paint),
                *_surface(material, fill, 92, 286, 308, 342),
                *light.panel("M34,138 L366,138 L361,232 Q200,304 39,232 Z", paint),
                light.stitch("M46,150 L50,225 Q200,291 350,225 L354,150", ink),
                *light.lock(200, 262)]  # fmt: skip
    else:
        out += [*light.body("M30,142 Q200,124 370,142 C388,290 310,356 200,356 C90,356 12,290 30,142 Z", paint),
                *_surface(material, fill, 100, 208, 300, 326),
                _line("M44,176 Q200,158 356,176", 9), _line("M44,176 Q200,158 356,176", 4, light.ZIP, HARDWARE),
                *light.pull(324, 173),
                light.stitch("M44,206 C58,300 122,344 200,344 C278,344 342,300 356,206", ink)]  # fmt: skip
    return _label(out, label)


def messenger_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "courier", material: str = "canvas") -> list[str]:  # fmt: skip
    """A wide bag on a shoulder strap: a ``courier`` bag whose deep flap clips shut, a ``satchel``
    with one tongue and lock, or a ``utility`` bag with two front pockets."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    out = [light.ground(356, 150), *_band(_STRAP, dark, 18),
           *light.body("M44,132 L356,132 Q368,132 368,144 L368,338 Q368,356 350,356 L50,356 Q32,356 32,338 L32,144 Q32,132 44,132 Z", paint)]  # fmt: skip
    if bag_shape == "utility":
        out += [*_surface(material, fill, 50, 190, 350, 222), *light.zipper(52, 348, 174)]
        for x in (46, 208):
            out += [*light.panel(f"M{x},232 L{x + 146},232 L{x + 146},332 Q{x + 146},342 {x + 136},342 L{x + 10},342 Q{x},342 {x},332 Z", paint),
                    *light.panel(f"M{x - 3},226 L{x + 149},226 L{x + 149},262 Q{x + 73},284 {x - 3},262 Z", paint),
                    light.stitch(f"M{x + 6},256 Q{x + 73},275 {x + 140},256", ink),
                    _circle(x + 73, 262, 7, HARDWARE, 1.8)]  # fmt: skip
    elif bag_shape == "satchel":
        out += [*_surface(material, fill, 50, 292, 350, 344),
                *light.panel("M44,132 L356,132 Q368,132 368,144 L368,226 Q360,274 312,274 L88,274 Q40,274 32,226 L32,144 Q32,132 44,132 Z", paint),
                light.stitch("M42,144 L42,224 Q50,264 90,264 L310,264 Q350,264 358,224 L358,144", ink),
                _path("M174,214 L226,214 L226,296 L200,314 L174,296 Z", dark, 2.6), _highlight("M183,222 L183,258", 3, 0.3),
                *light.lock(200, 278, 38, 26)]  # fmt: skip
    else:
        out += [*light.panel("M40,128 L360,128 Q372,128 372,140 L372,306 Q372,318 360,318 L40,318 Q28,318 28,306 L28,140 Q28,128 40,128 Z", paint),
                *_surface(material, fill, 122, 150, 278, 296),
                light.stitch("M40,140 L40,306 L360,306 L360,140", ink)]  # fmt: skip
        for x in (86, 314):
            out += [_path(f"M{x - 17},236 L{x + 17},236 L{x + 17},346 L{x - 17},346 Z", dark, 2.4),
                    _highlight(f"M{x - 9},244 L{x - 9},276", 3, 0.3), *light.buckle(x, 296, 48, 34, dark)]  # fmt: skip
    return _label(out + light.anchor(76, 132, dark) + light.anchor(324, 132, dark), label)


def laptop_bag(paint: str, fill: Fill, label: str | None, bag_shape: str = "briefcase", material: str = "leather") -> list[str]:  # fmt: skip
    """A padded bag for a laptop: a ``briefcase`` with two handles and a front pocket, a ``top load``
    bag with one flat handle and a full flap pocket, or a slim ``folio`` zipped round three sides."""
    dark, ink = _shade(fill.base, 0.3), _shade(fill.base, 0.45)
    if bag_shape == "folio":
        zip_line = "M356,86 L64,86 Q44,86 44,106 L44,304 Q44,324 64,324 L356,324"
        out = [light.ground(338, 158),
               *light.body("M52,72 L348,72 Q370,72 370,94 L370,316 Q370,338 348,338 L52,338 Q30,338 30,316 L30,94 Q30,72 52,72 Z", paint),
               *_surface(material, fill, 72, 116, 328, 296),
               _line(zip_line, 9), _line(zip_line, 4, light.ZIP, HARDWARE), *light.pull(340, 86)]  # fmt: skip
    elif bag_shape == "top load":
        out = [light.ground(356, 154),
               _path("M124,128 L124,62 Q124,40 146,40 L254,40 Q276,40 276,62 L276,128 L250,128 L250,66 L150,66 L150,128 Z", dark),
               _highlight("M140,50 L256,50", 4, 0.3),
               *light.body("M48,116 L352,116 Q370,116 370,134 L370,338 Q370,356 352,356 L48,356 Q30,356 30,338 L30,134 Q30,116 48,116 Z", paint),
               *light.zipper(50, 350, 140),
               *light.panel("M50,172 L350,172 L350,330 Q350,342 338,342 L62,342 Q50,342 50,330 Z", paint),
               *_surface(material, fill, 68, 252, 332, 330),
               *light.panel("M46,168 L354,168 L354,226 Q354,238 342,238 L58,238 Q46,238 46,226 Z", paint),
               light.stitch("M56,178 L56,228 L344,228 L344,178", ink), *light.lock(200, 236, 50, 30)]  # fmt: skip
    else:
        out = [light.ground(356, 154), *_band("M122,136 C122,8 278,8 278,136", dark, 18), _highlight("M130,92 C142,34 200,38 212,39", 4, 0.3),
               *light.body("M42,124 L358,124 Q371,124 370,138 L362,340 Q361,356 346,356 L54,356 Q39,356 38,340 L30,138 Q29,124 42,124 Z", paint),
               *light.zipper(48, 352, 148),
               *light.panel("M58,190 L342,190 L338,342 L62,342 Z", paint),
               *_surface(material, fill, 82, 232, 318, 328), *light.zipper(68, 332, 206)]  # fmt: skip
        for x in (122, 278):
            out += [_path(f"M{x - 15},124 L{x + 15},124 L{x + 15},184 L{x},196 L{x - 15},184 Z", dark, 2.4),
                    _circle(x, 174, 6, HARDWARE, 1.6)]  # fmt: skip
    return _label(out, label)


SHAPES = {"belt_bag": belt_bag, "messenger_bag": messenger_bag, "laptop_bag": laptop_bag}
register(SHAPES)
#: The belt of a belt bag, either side of its buckle, and the strap of a messenger: each is drawn on
#: the very path the shape draws it on, so "with Red Strap" colors all of it.
details.register_parts(
    "belt_bag",
    {
        "strap": details.free(
            ("M52,150 C29.1,92.8 93.8,60.8 168.9,53.9", 20.0),
            ("M348,150 C370.9,92.8 306.2,60.8 231.1,53.9", 20.0),
        )
    },
)
details.register_parts("messenger_bag", {"strap": details.free((_STRAP, 18.0))})
