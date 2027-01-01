"""Smartwatch stands (gen#1450): Electronics > Accessories > Smartwatch Stands.

Three styles, each the whole drawing (:func:`kit_device_cases.watch_stand`), so ``derivable`` is
False. A SKU per color; a stand holds the watch's own charger, so it names no watch.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _stand(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...], material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Smartwatch Stand", "watch_stand", ("watch_stand_style", "Smartwatch stand style", style),
                     price, description, colors, a("material", "Material", material))  # fmt: skip


ROWS = (
    _stand("SWSUPR", "Upright Smartwatch Stand", er.TORVANE, "Upright", 14.0,
           "A slim upright that holds the watch's charging puck, so the watch charges on its side with the strap open.", (dc.WHITE, dc.BLACK, dc.BLUE), "Silicone"),
    _stand("SWSTWO", "Two-Device Smartwatch Stand with Phone Holder", er.PELLIMAR, "Two-Device", 26.0,
           "A base with a phone rest in front and a post for the watch behind, both charging from one cable.", (dc.BLACK, dc.WHITE, dc.RED), "Aluminum"),
    _stand("SWSBED", "Bedside Smartwatch Stand", er.MERVANE, "Bedside", 18.0,
           "A low round pod for the night table, where the watch lies on its side as a clock.", (dc.GREEN, dc.YELLOW, dc.GREY, dc.PINK), "Silicone"),
)  # fmt: skip

SPEC = TypeSpec(
    key="smartwatch_stand",
    department=dc.DEPARTMENT,
    product_type="Smartwatch Stand",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "black smartwatch stand", "vocabulary", dc.decoy(ROWS[0], "SWSDBP", "Black Puck Upright Smartwatch Stand", er.CINDREL,
              "A white stand for the watch's black charging puck.", dc.WHITE)),
        Decoy(6, "green smartwatch stand", "generic", dc.decoy(ROWS[2], "SWSDGF", "Greenfield Bedside Smartwatch Stand", er.NIMBREL,
              "From the Greenfield range: a bedside pod in grey.", dc.GREY)),
    ),
)  # fmt: skip
