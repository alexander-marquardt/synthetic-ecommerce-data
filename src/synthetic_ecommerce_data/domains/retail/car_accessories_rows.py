"""Car accessories and care (gen#1450, slice 3): paths, colors and the row helper.

A car seat organizer, a cup holder coaster, a car sticker, tail light repair tape, a dent repair
kit, a windshield water repellent and a motorcycle cover each have a spec of their own in
``type_specs`` and a leaf of their own under ``Automotive``, and :mod:`kit_car_accessories` draws
them. There is one row per drawn value, so no two styles share a picture, and a decoy that copies a
row takes another brand, so its brand mark tells the two apart (gen#1023). Every brand is an
invented Automotive brand of :mod:`automotive_rows` and :mod:`automotive_fluids_rows`.

A dent repair kit and a windshield water repellent carry no color: no shopper picks one by it. Tail
light repair tape is sold in the colors of the lens it mends, so it lacks the main colors
(``main_colors.EXCEPTIONS``).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_car_accessories,  # noqa: F401 -- registers the seven shapes
)
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    BLACK,
    BLUE,
    DEPARTMENT,
    DRAYFIELD,
    GREEN,
    KESTROVA,
    OSTREL,
    RED,
    WHITE,
    YELLOW,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a
from synthetic_ecommerce_data.domains.retail.variants import cw
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import part

#: The department's colors and brands the types sold by color share: their specs read them here.
__all__ = ["BLACK", "BLUE", "DRAYFIELD", "GREEN", "HOLTVANE", "KESTROVA", "OSTREL", "RED", "WHITE",
           "YELLOW"]  # fmt: skip

SEAT_ORGANIZERS = (DEPARTMENT, "Interior", "Car Seat Organizers")
COASTERS = (DEPARTMENT, "Interior", "Cup Holder Coasters")
STICKERS = (DEPARTMENT, "Exterior", "Car Stickers")
LENS_TAPE = (DEPARTMENT, "Exterior", "Tail Light Repair Tape")
DENT_KITS = (DEPARTMENT, "Exterior", "Dent Repair Kits")
REPELLENTS = (DEPARTMENT, "Car Care", "Windshield Water Repellents")
MOTORCYCLE_COVERS = (DEPARTMENT, "Motorcycle", "Motorcycle Covers")

GREY = cw("Grey", "#7d8187")
BEIGE = cw("Beige", "#cdb991")
SILVER = cw("Silver", "#b9bdc4")
#: The four colors a tail light lens comes in.
LENS_RED = cw("Red", "#d0242b")
AMBER = cw("Amber", "#e8902a")
CLEAR = cw("Clear", "#e3eef0", "solid", "#7a7d82")
#: A smoked lens is sold as grey, the color word a shopper uses (``colorwords``).
SMOKE = cw("Grey", "#5d5a58")
#: What a kit's case and a repellent's bottle are drawn in: they carry no color of their own.
CASE = cw("Black", "#34363c")
BOTTLE = cw("Blue", "#2f6db5")


def goods(code: str, title: str, path: tuple[str, ...], product_type: str, shape: str,
          drawn: tuple[str, str, str], brand: str, price: float, description: str,
          colors: tuple[tuple, ...], *attrs: tuple) -> Row:  # fmt: skip
    """One style, sold by color unless its colors are the bare :data:`CASE` or :data:`BOTTLE`.
    ``drawn`` is the attribute the picture shows, and its key is the shape's param; ``attrs`` are
    the ones no picture shows."""
    return part(code, title, brand, path, product_type, shape, drawn, price, description, colors,
                *attrs, colorless=colors in ((CASE,), (BOTTLE,)))  # fmt: skip


def material(value: str) -> tuple[str, str, str]:
    return a("material", "Material", value)
