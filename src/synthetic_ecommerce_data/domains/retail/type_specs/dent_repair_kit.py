"""Dent repair kits (gen#1450): Automotive > Exterior > Dent Repair Kits.

Three kit types, each the whole drawing (:func:`kit_car_accessories.dent_repair_kit`), so
``derivable`` is False. One kit each, with no color a shopper picks.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import GLOSSMERE, KESTROVA, OSTREL, _decoy
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED


def _kit(code: str, title: str, brand: str, kit_type: str, dents: str, price: float,
         description: str) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.DENT_KITS, "Dent Repair Kit", "dent_repair_kit", a("kit_type", "Kit type", kit_type),
                    brand, price, description, (ca.CASE,), a("dent_size", "Dent size", dents))  # fmt: skip


ROWS = (
    _kit("AUDSUC", "Suction Cup Dent Repair Kit", KESTROVA, "Suction Cup", "Large and shallow", 19.0,
         "Two suction cup pullers, 4.5 and 2.5 in, that lift a soft dent in a door or a hood with no paint work."),
    _kit("AUDGLU", "Glue Puller Dent Repair Kit", GLOSSMERE, "Glue Puller", "Small to medium", 39.0,
         "A glue gun, glue sticks, 18 tabs and a T-bar puller for hail and door dings, with no paint work."),
    _kit("AUDSLH", "Slide Hammer Dent Repair Kit", HOLTVANE, "Slide Hammer", "Deep and creased", 59.0,
         "A slide hammer with a sliding weight and glue tabs, to pull a deep dent out in short sharp tugs."),
)  # fmt: skip

SPEC = TypeSpec(
    key="dent_repair_kit",
    department="Automotive",
    product_type="Dent Repair Kit",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "magnetic dent repair kit", "vocabulary", _decoy("AUDDMG", "Magnetic Lid Suction Cup Dent Repair Kit",
              "A suction cup kit whose case lid shuts with a magnet; the pullers hold by suction.", ROWS[0], OSTREL)),
        Decoy(6, "silver dent repair kit", "generic", _decoy("AUDDSL", "Silver Line Glue Puller Dent Repair Kit",
              "From the Silver Line range: a glue puller kit in a black case.", ROWS[1], KESTROVA)),
    ),
)  # fmt: skip
