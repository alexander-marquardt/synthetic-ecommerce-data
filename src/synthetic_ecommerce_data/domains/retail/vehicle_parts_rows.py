"""The Automotive department's tires, wheels, car and trailer parts (gen#1450): paths, rows.

A tire, a car wheel, a car part and a trailer part each have a spec of their own
(``type_specs/tire.py``, ``car_wheel.py``, ``car_part.py``, ``trailer_part.py``), and
:mod:`kit_vehicle_parts` draws them. There is one row per style, and a decoy that copies a row
takes another brand, so its brand mark tells the two pictures apart (gen#1023). Every brand is an
invented Automotive brand of :mod:`automotive_rows` and :mod:`automotive_fluids_rows`.

A tire, an alternator, a radiator, brake pads, a bulb, a wiring harness and a roof vent carry no
color: no shopper picks one by it. A wheel and a shock absorber are sold by color.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_vehicle_parts,  # noqa: F401 -- registers the nine part shapes
)
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import (
    ELECTRICS_OWNERS,
    FLUIDS_OWNERS,
)
from synthetic_ecommerce_data.domains.retail.automotive_rows import AUTOMOTIVE_OWNERS, DEPARTMENT
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a
from synthetic_ecommerce_data.domains.retail.variants import cw

#: A row's document reads its brand's owner, so ``brand_owners.table()`` reads these too: a row
#: may be read before any spec builds (gen#956, gen#1039).
OWNED = tuple(dict((*AUTOMOTIVE_OWNERS, *FLUIDS_OWNERS, *ELECTRICS_OWNERS)).items())

TIRES = (DEPARTMENT, "Tires & Wheels", "Tires")
WHEELS = (DEPARTMENT, "Tires & Wheels", "Car Wheels")
ALTERNATORS = (DEPARTMENT, "Car Parts", "Alternators")
RADIATORS = (DEPARTMENT, "Car Parts", "Radiators")
BRAKE_PADS = (DEPARTMENT, "Car Parts", "Brake Pads")
SHOCKS = (DEPARTMENT, "Car Parts", "Shock Absorbers")
BULBS = (DEPARTMENT, "Car Parts", "Headlight Bulbs")
HARNESSES = (DEPARTMENT, "Trailer Parts", "Trailer Wiring Harnesses")
VENTS = (DEPARTMENT, "Trailer Parts", "Trailer Roof Vents")

#: What a part with no color of its own is drawn in: rubber, bare metal or a white lid.
RUBBER = cw("Black", "#2a2a2e")
METAL = cw("Silver", "#b9bdc4")
LID = cw("White", "#ffffff", "solid", "#9a9ca0")


def part(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str, shape: str,
         style: tuple[str, str, str], price: float, description: str, colors: tuple[tuple, ...],
         *attrs: tuple[str, str, str], colorless: bool = True,
         sizes: tuple[tuple[str, float], ...] = (), size_key: str = "size",
         count: int = 1) -> Row:  # fmt: skip
    """One style. ``style`` is the attribute the drawing shows, ``(key, name, value)``, and its
    key is the shape's param; ``attrs`` are the ones no picture shows. ``count`` is
    how many items a set's title states, for a shape that draws its own set."""
    key, _, value = style
    counted = (("count", str(count)),) if count > 1 else ()
    return Row(code, title, brand, DEPARTMENT, path, product_type, price, shape, description,
               colors, (a(*style), *attrs), sizes, colorless=colorless, size_key=size_key,
               params=((key, value.lower()), *counted))  # fmt: skip
