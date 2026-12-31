"""Windshield water repellents (gen#1450): Automotive > Car Care > Windshield Water Repellents.

Three forms, each the whole drawing (:func:`kit_car_accessories.water_repellent`), so
``derivable`` is False. One size each, with no color a shopper picks.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_rows import GLOSSMERE, KESTROVA, OSTREL, _decoy
from synthetic_ecommerce_data.domains.retail.tableware_rows import _ml
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED


def _repellent(code: str, title: str, brand: str, form: str, price: float, description: str,
               *attrs: tuple) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.REPELLENTS, "Windshield Water Repellent", "water_repellent",
                    a("form", "Form", form), brand, price, description, (ca.BOTTLE,),
                    a("protection_lasts", "Protection lasts", "Up to 3 months"), *attrs)  # fmt: skip


ROWS = (
    _repellent("AUWRSP", "Windshield Water Repellent Spray", GLOSSMERE, "Spray", 12.0,
               "Spray on clean dry glass and buff off: rain beads and blows away at road speed.", _ml(200)),
    _repellent("AUWRWO", "Wipe-On Windshield Water Repellent", KESTROVA, "Wipe-On", 10.0,
               "A bottle with a felt pad on its neck that wipes an even coat on the windshield and the side windows.", _ml(100)),
    _repellent("AUWRWP", "Windshield Water Repellent Wipes", OSTREL, "Wipes", 9.0,
               "Twenty-five wipes in a resealable pack, each enough for one windshield, for the glove box."),
)  # fmt: skip

SPEC = TypeSpec(
    key="windshield_water_repellent",
    department="Automotive",
    product_type="Windshield Water Repellent",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "anti-fog windshield water repellent", "vocabulary", _decoy("AUWRDF", "Anti-Fog Cloth and Windshield Water Repellent Spray",
              "A repellent for the outside of the glass and a dry cloth to wipe it in; it does not stop fog inside.", ROWS[0], KESTROVA)),
        Decoy(6, "blue windshield water repellent", "generic", _decoy("AUWRDB", "Blue Coast Windshield Water Repellent Wipes",
              "From the Blue Coast range: twenty-five repellent wipes in a resealable pack.", ROWS[2], GLOSSMERE)),
    ),
)  # fmt: skip
