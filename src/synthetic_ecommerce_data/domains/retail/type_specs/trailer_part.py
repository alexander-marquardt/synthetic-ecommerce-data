"""Trailer parts (gen#1450): Automotive > Trailer Parts.

Trailer wiring harnesses and trailer roof vents. ``derivable`` is False: one row per style, and the
style is the drawing (:func:`kit_vehicle_parts.trailer_harness` and
:func:`kit_vehicle_parts.trailer_roof_vent`). One size and no color, so one SKU each.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import AMPWICK, HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import DRAYFIELD, OSTREL, _decoy
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import (
    HARNESSES,
    LID,
    METAL,
    OWNED,
    VENTS,
    part,
)

_TYPE = "Trailer Part"


def _harness(code: str, title: str, brand: str, connector: str, price: float,
             description: str, length: str) -> Row:  # fmt: skip
    return part(code, title, brand, HARNESSES, _TYPE, "trailer_harness",
                ("trailer_connector", "Trailer connector", connector), price, description, (METAL,),
                a("cable_length", "Cable length", length))  # fmt: skip


def _vent(code: str, title: str, brand: str, style: str, price: float, description: str) -> Row:
    return part(code, title, brand, VENTS, _TYPE, "trailer_roof_vent",
                ("vent_style", "Vent style", style), price, description, (LID,),
                a("roof_opening", "Roof opening", "14 x 14 in"))  # fmt: skip


ROWS = (
    _harness("AURH4F", "4-Way Flat Trailer Wiring Harness", AMPWICK, "4-Way Flat", 19.0,
             "Wires the tail, brake and turn lights of a small utility or boat trailer.", "25 ft"),
    _harness("AURH6R", "6-Way Round Trailer Wiring Harness", HOLTVANE, "6-Way Round", 34.0,
             "Adds a wire for electric brakes and one for a battery, for horse and stock trailers.", "20 ft"),
    _harness("AURH7B", "7-Way Blade Trailer Wiring Harness", AMPWICK, "7-Way Blade", 46.0,
             "The full set for a camper: lights, electric brakes, battery charge and reversing lights.", "8 ft"),
    _vent("AURVMC", "Manual Trailer Roof Vent", DRAYFIELD, "Manual Crank", 39.0,
          "Wind the handle to lift the lid and let hot air out of a camper or cargo trailer."),
    _vent("AURVPF", "Powered Fan Trailer Roof Vent", HOLTVANE, "Powered Fan", 129.0,
          "A 12 volt fan pulls stale air out through the roof, even with no wind."),
    _vent("AURVCV", "Covered Trailer Roof Vent", OSTREL, "Covered", 59.0,
          "A rounded rain cover keeps the vent working in a storm and on the road."),
)  # fmt: skip

SPEC = TypeSpec(
    key="trailer_part",
    department="Automotive",
    product_type=_TYPE,
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "fan trailer roof vent", "vocabulary", _decoy("AURDFR", "Fan-Ready Manual Trailer Roof Vent",
              "A vent you wind open by hand, with room in its frame to add a motor later.", ROWS[3], HOLTVANE)),
        Decoy(6, "solar trailer roof vent", "generic", _decoy("AURDSP", "Solar Plains Covered Trailer Roof Vent",
              "From the Solar Plains range: a vent under a rounded rain cover.", ROWS[5], DRAYFIELD)),
    ),
)  # fmt: skip
