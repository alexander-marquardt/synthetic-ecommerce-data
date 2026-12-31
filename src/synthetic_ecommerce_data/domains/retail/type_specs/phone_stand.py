"""Phone stands (gen#1450): Electronics > Accessories > Phone Stands, beside the phone cases.

Three styles, each the whole drawing (:func:`kit_device_cases.phone_stand`), so ``derivable`` is
False. A SKU per color; a stand takes any phone, so it names none.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _stand(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...], material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Phone Stand", "phone_stand", ("phone_stand_style", "Phone stand style", style),
                     price, description, colors, a("material", "Material", material))  # fmt: skip


ROWS = (
    _stand("PHSFLD", "Folding Phone Stand", er.NIMBREL, "Folding", 11.0,
           "A plate on a hinged leg that holds a phone upright or on its side, and folds flat into a pocket.", (dc.SILVER, dc.BLACK, dc.RED, dc.BLUE), "Aluminum"),
    _stand("PHSARM", "Adjustable Arm Phone Stand", er.MARRICK, "Adjustable", 21.0,
           "A weighted base with a bending arm and a sprung cradle, for video calls and recipes.", (dc.BLACK, dc.WHITE, dc.GREEN), "Steel and ABS"),
    _stand("PHSWGT", "Weighted Desk Phone Stand", er.HALVERN, "Weighted", 16.0,
           "A heavy wedge with a slot for the phone and a gap behind for its charging cable.", (dc.YELLOW, dc.WHITE, dc.GREY), "Zinc Alloy"),
)  # fmt: skip

SPEC = TypeSpec(
    key="phone_stand",
    department=dc.DEPARTMENT,
    product_type="Phone Stand",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "black phone stand", "vocabulary", dc.decoy(ROWS[0], "PHSDBF", "Black Foot Folding Phone Stand", er.DASKEL,
              "A silver folding stand with black rubber feet that keep it still.", dc.SILVER)),
        Decoy(6, "yellow phone stand", "generic", dc.decoy(ROWS[2], "PHSDYS", "Yellowstone Weighted Desk Phone Stand", er.WEXMOOR,
              "From the Yellowstone range: a weighted stand in white.", dc.WHITE)),
    ),
)  # fmt: skip
