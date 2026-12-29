"""Tires (gen#1450): Automotive > Tires & Wheels > Tires.

Car, truck, motorcycle and trailer tires; the tire size is the SKU. ``derivable`` is False: one
row per ``tire_type``, and the type is the drawing (:func:`kit_vehicle_parts.vehicle_tire`).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import CORVANE, HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import DRAYFIELD, KESTROVA, _decoy
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Option, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED, RUBBER, TIRES, part


def _tire(code: str, title: str, brand: str, kind: str, vehicle: str, description: str,
          sizes: tuple[tuple[str, float], ...]) -> Row:  # fmt: skip
    return part(code, title, brand, TIRES, "Tire", "vehicle_tire", ("tire_type", "Tire type", kind),
                sizes[0][1], description, (RUBBER,), a("vehicle_type", "Vehicle type", vehicle),
                sizes=sizes, size_key="tire_size")  # fmt: skip


ROWS = (
    _tire("AUTALL", "All-Season Tire", KESTROVA, "All-Season", "Car",
          "An everyday tire for dry roads, rain and light snow, with a quiet ride and even wear.",
          (("195/65R15", 84.0), ("205/55R16", 96.0), ("215/60R16", 104.0), ("225/65R17", 128.0))),
    _tire("AUTWIN", "Studless Winter Tire", HOLTVANE, "Winter", "Car",
          "Soft rubber and hundreds of thin cuts hold the road on ice and packed snow.",
          (("195/65R15", 98.0), ("205/55R16", 112.0), ("225/65R17", 146.0))),
    _tire("AUTATR", "All-Terrain Truck Tire", CORVANE, "All-Terrain", "Truck",
          "Chunky blocks for gravel, mud and dirt tracks, on a pickup or a big SUV that still drives to work.",
          (("245/75R16", 158.0), ("265/70R17", 184.0), ("275/65R18", 212.0))),
    _tire("AUTPER", "Performance Summer Tire", DRAYFIELD, "Performance", "Car",
          "A low, wide tire that turns in sharply and stops short on warm, dry roads.",
          (("225/45R17", 132.0), ("235/40R18", 158.0), ("245/35R19", 189.0))),
    _tire("AUTMOT", "Motorcycle Rear Tire", KESTROVA, "Motorcycle", "Motorcycle",
          "A rounded tire that leans into a bend, with slanted grooves that push rain aside.",
          (("150/70R17", 118.0), ("160/60R17", 129.0), ("180/55R17", 144.0))),
    _tire("AUTTRL", "Radial Trailer Tire", DRAYFIELD, "Trailer", "Trailer",
          "A stiff sidewall for a boat, camper or cargo trailer, so the load does not sway.",
          (("ST175/80R13", 62.0), ("ST205/75R14", 78.0), ("ST225/75R15", 96.0))),
)  # fmt: skip

SPEC = TypeSpec(
    key="tire",
    department="Automotive",
    product_type="Tire",
    rows=ROWS,
    owners=OWNED,
    options=(Option("tire_size", "tire_size", "Tire size", None),),
    decoys=(
        Decoy(4, "snow tire", "vocabulary", _decoy("AUTDSC", "Snow Chain Kit with All-Season Tire",
              "An all-season tire that comes with a set of chains for the days the road freezes.", ROWS[0], DRAYFIELD)),
        Decoy(6, "mud tire", "generic", _decoy("AUTDMR", "Mud River Performance Summer Tire",
              "From the Mud River range: a low, wide tire for warm, dry roads.", ROWS[3], KESTROVA)),
    ),
)  # fmt: skip
