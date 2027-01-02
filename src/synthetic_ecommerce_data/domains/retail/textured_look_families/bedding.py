"""An eyeliner, mattress protectors and toppers, bath mats, towels, bed pillows, sheet sets and
throws (gen#1191), drawn by :mod:`kit_textured_bedding`.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Eyeliner", "eyeliner"): "kohl",
    ("Mattress Protector", "mattress_protector"): "protector",
    ("Mattress Topper", "mattress_topper"): "foam",
    ("Bath Mat", "bath_mat"): "pile",
    ("Towel", "bath_towel"): "terry",
    ("Pillow", "bed_pillow"): "plump",
    ("Sheet Set", "sheet_set"): "folded_sheets",
    ("Throws", "draped_throw"): "draped",
}
#: The scale the smallest size of a look is drawn at (:data:`textured_looks.BOTTOMS`).
BOTTOMS = {
    "protector": 0.86,
    "foam": 0.86,
    "pile": 0.86,
    "terry": 0.86,
    "plump": 0.86,
    "folded_sheets": 0.86,
    "draped": 0.86,
}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_textured_bedding

    return (kit_textured_bedding.DRAWINGS,)
