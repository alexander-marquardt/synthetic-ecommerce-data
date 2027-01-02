"""Spirits, mead, olive oil, vinegar and bottled sauce (gen#1196), drawn by
:mod:`kit_spirits_oils`. A bottle beside its carton fills more than one that stands alone.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Gin", "bottle"): "gin",
    ("Mead", "bottle"): "mead",
    ("Olive Oil", "bottle"): "olive_oil",
    ("Rum", "bottle"): "rum",
    ("Sauce", "bottle"): "sauce",
    ("Tequila", "bottle"): "tequila",
    ("Vinegar", "bottle"): "vinegar",
    ("Vodka", "bottle"): "vodka",
    ("Whisky", "bottle"): "whisky",
}
#: The scale the smallest pack of a look is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {
    "gin": 0.92,
    "mead": 0.96,
    "olive_oil": 0.92,
    "rum": 0.92,
    "sauce": 0.96,
    "tequila": 0.92,
    "vinegar": 0.96,
    "vodka": 0.92,
    "whisky": 0.92,
}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_spirits_oils

    return (kit_spirits_oils.DRAWINGS,)
