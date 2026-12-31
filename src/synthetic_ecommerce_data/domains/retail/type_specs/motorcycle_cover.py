"""Motorcycle covers (gen#1450): Automotive > Motorcycle > Motorcycle Covers.

Three styles, each the whole drawing (:func:`kit_car_accessories.motorcycle_cover`), so
``derivable`` is False. One size each, sold by color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    BLACK,
    BLUE,
    DRAYFIELD,
    GREEN,
    OSTREL,
    RED,
    WHITE,
    YELLOW,
    _decoy,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED


def _cover(code: str, title: str, brand: str, style: str, material: str, fits: str, price: float,
           description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.MOTORCYCLE_COVERS, "Motorcycle Cover", "motorcycle_cover",
                    a("style", "Style", style), brand, price, description, colors, ca.material(material),
                    a("fits", "Fits", fits))  # fmt: skip


ROWS = (
    _cover("AUMOUT", "Outdoor Waterproof Motorcycle Cover", HOLTVANE, "Outdoor", "Polyester Oxford", "Motorcycles up to 96 in long", 49.0,
           "A loose waterproof cover with a vent, a reflective strip and a lock hole by the front wheel.", (BLACK, ca.SILVER, ca.GREY)),
    _cover("AUMSTR", "Indoor Stretch Motorcycle Cover", OSTREL, "Indoor Stretch", "Spandex", "Motorcycles up to 90 in long", 69.0,
           "A soft fitted cover that keeps dust off a bike in the garage and shows its lines.", (RED, BLUE, GREEN, YELLOW, BLACK, WHITE)),
    _cover("AUMSCT", "Scooter-Size Motorcycle Cover", DRAYFIELD, "Scooter", "Polyester Oxford", "Scooters and mopeds up to 76 in long", 35.0,
           "A waterproof cover cut tall at the front to go over a scooter's leg shield and screen.", (BLACK, ca.GREY)),
)  # fmt: skip

SPEC = TypeSpec(
    key="motorcycle_cover",
    department="Automotive",
    product_type="Motorcycle Cover",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "leather motorcycle cover", "vocabulary", replace(_decoy("AUMDLS", "Leather Seat Safe Indoor Stretch Motorcycle Cover",
              "A spandex cover, soft on a leather seat.", ROWS[1], HOLTVANE), colors=(BLACK,))),
        Decoy(6, "orange motorcycle cover", "generic", replace(_decoy("AUMDOG", "Orange Grove Outdoor Motorcycle Cover",
              "From the Orange Grove range: an outdoor cover in black.", ROWS[0], DRAYFIELD), colors=(BLACK,))),
    ),
)  # fmt: skip
