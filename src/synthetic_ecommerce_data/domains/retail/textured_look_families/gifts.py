"""A lipstick and an empty paper gift bag (gen#1559), drawn by :mod:`kit_textured_gifts`."""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {("Lipstick", "lipstick"): "satin", ("Gift Bag", "gift_bag"): "paper"}
#: The scale the smallest size of a look is drawn at (:data:`textured_looks.BOTTOMS`).
BOTTOMS = {"paper": 0.84}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_textured_gifts

    return (kit_textured_gifts.DRAWINGS,)
