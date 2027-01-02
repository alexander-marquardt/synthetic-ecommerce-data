"""A belt, a co-ord set, an outfit set, a pack of hangers and a filled gift bag (gen#1194), drawn
by :mod:`kit_textured_outfits`.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Belt", "belt"): "coil",
    ("Co-ord Set", "outfit_set"): "coord",
    ("Outfit Set", "outfit_set"): "outfit",
    ("Hanger", "hanger"): "hung",
    ("Gift Set", "gift_bag"): "filled",
}
#: look -> the words of a title that name the kind drawn (:data:`textured_looks.KINDS`).
KINDS = {
    "coil": (("Brogue", "brogue"), ("Slim", "slim")),
    "coord": (("Boat Neck", "boat"), ("Slash Neck", "slash"), ("Tie Neck", "tie")),
    "hung": (
        ("Scarf", "scarf"), ("Tea Towel", "towel"), ("Shorts", "shorts"), ("Trousers", "trousers"),
        ("Dress", "velvet"), ("Shirt", "shirt"),
    ),
    "filled": (("Skincare", "skin"), ("Haircare", "hair")),
}  # fmt: skip
#: The scale the smallest size of a look is drawn at (:data:`textured_looks.BOTTOMS`).
BOTTOMS = {"coord": 0.86}


def params(rec: dict) -> dict[str, str]:
    """The count of a pack of hangers, which draws each of them; nothing for any other product."""
    shape = rec.get("drawing", {}).get("shape", "")
    if LOOKS.get((rec.get("product_type", ""), shape)) != "hung":
        return {}
    from synthetic_ecommerce_data.domains.retail import pack_copies  # deferred: draws with kit

    return {"nested": str(pack_copies.count(rec, {}))}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    from synthetic_ecommerce_data.domains.retail import kit_textured_outfits

    return (kit_textured_outfits.DRAWINGS,)
