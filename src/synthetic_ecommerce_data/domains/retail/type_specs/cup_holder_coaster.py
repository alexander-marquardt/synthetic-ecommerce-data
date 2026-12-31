"""Cup holder coasters (gen#1450): Automotive > Interior > Cup Holder Coasters.

Three styles, each the whole drawing (:func:`kit_car_accessories.cup_holder_coaster`), so
``derivable`` is False. One size each, sold by color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_rows import _decoy
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED

_FITS = a("fits", "Fits", "Cup holders 2.5 to 2.75 in across")


def _coaster(code: str, title: str, brand: str, style: str, price: float, description: str,
             colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.COASTERS, "Cup Holder Coaster", "cup_holder_coaster",
                    a("style", "Style", style), brand, price, description, colors, ca.material("Silicone"), _FITS)  # fmt: skip


ROWS = (
    _coaster("AUCPLN", "Plain Silicone Cup Holder Coaster", ca.OSTREL, "Plain", 9.0,
             "A soft disc that sits in the bottom of a cup holder and catches drips, crumbs and coins.", (ca.BLACK, ca.GREY, ca.RED, ca.BLUE)),
    _coaster("AUCTAB", "Finger-Tab Cup Holder Coaster", ca.DRAYFIELD, "Finger-Tab", 11.0,
             "A tab on the edge lifts the coaster out of a deep cup holder to rinse it.", (ca.BLACK, ca.WHITE, ca.GREEN, ca.YELLOW)),
    _coaster("AUCPAT", "Patterned Cup Holder Coaster", ca.HOLTVANE, "Patterned", 10.0,
             "A raised diamond grid stops a wet can from sticking to the coaster.", (ca.RED, ca.BLUE, ca.BLACK, ca.WHITE)),
)  # fmt: skip

SPEC = TypeSpec(
    key="cup_holder_coaster",
    department="Automotive",
    product_type="Cup Holder Coaster",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "rubber cup holder coaster", "vocabulary", replace(_decoy("AUCDRM", "Rubber Mat Match Plain Cup Holder Coaster",
              "A silicone coaster in the black of most rubber floor mats.", ROWS[0], ca.KESTROVA), colors=(ca.BLACK,))),
        Decoy(6, "yellow cup holder coaster", "generic", replace(_decoy("AUCDYP", "Yellow Pine Patterned Cup Holder Coaster",
              "From the Yellow Pine range: a patterned coaster in blue.", ROWS[2], ca.OSTREL), colors=(ca.BLUE,))),
    ),
)  # fmt: skip
