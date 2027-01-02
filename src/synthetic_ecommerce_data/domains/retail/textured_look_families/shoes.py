"""Brogues and running shoes, each a pair seen from the side (gen#1559), drawn by
:mod:`kit_textured_shoes`.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {("Brogues", "shoe"): "leather", ("Running Shoes", "shoe"): "mesh"}
#: The scale the smallest size of a look is drawn at (:data:`textured_looks.BOTTOMS`).
BOTTOMS = {"leather": 0.86, "mesh": 0.86}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_textured_shoes

    return (kit_textured_shoes.DRAWINGS,)
