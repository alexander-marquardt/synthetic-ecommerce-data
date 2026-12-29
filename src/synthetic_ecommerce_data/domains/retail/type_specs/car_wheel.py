"""Car wheels (gen#1450): Automotive > Tires & Wheels > Car Wheels.

Alloy and steel wheels, sold one at a time; the diameter in inches and the color are the SKU.
``derivable`` is False: one row per ``wheel_style``, and the style is the drawing
(:func:`kit_vehicle_parts.car_wheel`).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import CORVANE, HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    BLACK,
    BLUE,
    DRAYFIELD,
    GREEN,
    KESTROVA,
    RED,
    WHITE,
    YELLOW,
    _decoy,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Option, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import METAL, OWNED, WHEELS, part


def _wheel(code: str, title: str, brand: str, style: str, material: str, price: float,
           description: str, colors: tuple[tuple, ...], diameters: tuple[str, ...]) -> Row:  # fmt: skip
    return part(code, title, brand, WHEELS, "Car Wheel", "car_wheel", ("wheel_style", "Wheel style", style),
                price, description, colors, a("material", "Material", material),
                a("bolt_pattern", "Bolt pattern", "5x114.3"), colorless=False,
                sizes=tuple((d, price + 18.0 * i) for i, d in enumerate(diameters)),
                size_key="wheel_diameter_in")  # fmt: skip


ROWS = (
    _wheel("AUWFIV", "Five-Spoke Alloy Car Wheel", KESTROVA, "Five-Spoke", "Aluminum Alloy", 139.0,
           "Five wide spokes in a light alloy, easy to wash and strong enough for daily roads.", (METAL, BLACK, RED), ("16", "17", "18")),
    _wheel("AUWTEN", "Ten-Spoke Alloy Car Wheel", HOLTVANE, "Ten-Spoke", "Aluminum Alloy", 149.0,
           "Ten slim spokes that let plenty of air reach the brakes.", (METAL, BLACK, WHITE), ("17", "18", "19")),
    _wheel("AUWSPL", "Split-Spoke Alloy Car Wheel", CORVANE, "Split-Spoke", "Aluminum Alloy", 169.0,
           "Paired spokes under a powder coat that shrugs off road salt.", (BLACK, BLUE, METAL), ("17", "18", "19")),
    _wheel("AUWMSH", "Mesh Alloy Car Wheel", DRAYFIELD, "Mesh", "Aluminum Alloy", 179.0,
           "Fine crossed spokes in the style of an old rally car.", (METAL, WHITE, GREEN, YELLOW), ("15", "16", "17")),
    _wheel("AUWSTL", "Steel Car Wheel", KESTROVA, "Steel", "Steel", 69.0,
           "A plain pressed-steel wheel for a spare or a set of winter tires.", (BLACK, WHITE), ("15", "16")),
)  # fmt: skip

SPEC = TypeSpec(
    key="car_wheel",
    department="Automotive",
    product_type="Car Wheel",
    rows=ROWS,
    owners=OWNED,
    options=(Option("wheel_diameter_in", "wheel_diameter", "Wheel diameter", "INH"),),
    decoys=(
        Decoy(4, "red car wheel", "vocabulary", replace(_decoy("AUWDRP", "Red Pinstripe Kit with Ten-Spoke Alloy Car Wheel",
              "A ten-spoke wheel in black, with a roll of red tape to line the rim.", ROWS[1]), colors=(BLACK,))),
        Decoy(6, "blue car wheel", "generic", replace(_decoy("AUWDBM", "Blue Mesa Five-Spoke Alloy Car Wheel",
              "From the Blue Mesa range: a five-spoke wheel in silver.", ROWS[0], DRAYFIELD), colors=(METAL,))),
    ),
)  # fmt: skip
