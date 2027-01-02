"""A T-shirt, a sweatshirt, socks, a celebration cake and a foundation (gen#1559), drawn by
:mod:`kit_textured`.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("T-Shirt", "tshirt"): "jersey",
    ("Cake", "cake"): "iced",
    ("Socks", "socks"): "knit",
    ("Sweatshirt", "sweatshirt"): "fleece",
    ("Foundation", "bottle"): "glass",
}
#: The scale the smallest size of a look is drawn at (:data:`textured_looks.BOTTOMS`).
BOTTOMS = {"jersey": 0.86, "fleece": 0.86, "knit": 0.88}
#: The scale the smallest pack of a look is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {"glass": 0.92}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_textured

    return (kit_textured.DRAWINGS,)
