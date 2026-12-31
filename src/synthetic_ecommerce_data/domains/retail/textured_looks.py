"""Which categories of a shared shape are drawn in a textured look of their own (gen#1559).

A shape can be shared by several product types, and one of them can get a new drawing before the
others are redrawn: a T-Shirt is drawn in its own look while a Tee keeps ``kit``'s flat
``tshirt``, Brogues while the other shoes keep ``shoe``, and a Foundation while a Body Lotion
keeps ``bottle``. The shape's name stays the same, so what is keyed by it (a named part, a print's
place, a film's emblem) still applies.

:data:`LOOKS` names the look of each (product type, shape). :func:`params` puts it in the
drawing's params as its image is drawn, as :mod:`snack_packs` does a bag's brand, and
``kit.render`` draws what :func:`drawing` returns in place of the shape's drawing.
"""

from __future__ import annotations

from typing import Any

from synthetic_ecommerce_data.domains.retail import jar_goods_looks, pouch_looks

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("T-Shirt", "tshirt"): "jersey",
    ("Cake", "cake"): "iced",
    ("Socks", "socks"): "knit",
    ("Sweatshirt", "sweatshirt"): "fleece",
    ("Foundation", "bottle"): "glass",
    ("Brogues", "shoe"): "leather",
    ("Running Shoes", "shoe"): "mesh",
    ("Lipstick", "lipstick"): "satin",
    ("Gift Bag", "gift_bag"): "paper",
}
#: The scale the smallest size of a look is drawn at (:data:`size_ladder.BOTTOMS`, by look).
BOTTOMS = {
    "jersey": 0.86, "fleece": 0.86, "knit": 0.88, "leather": 0.86, "mesh": 0.86, "paper": 0.84,
    **jar_goods_looks.BOTTOMS,
}
#: The scale the smallest pack of a look is drawn at (:func:`pack_scale.factor`, by look).
PACK_BOTTOMS = {"glass": 0.92} | jar_goods_looks.PACK_BOTTOMS


def look(rec: dict) -> str | None:
    """The textured look ``rec`` is drawn with, if its category has one. A pouch's and some jars'
    looks are their own product's (:mod:`pouch_looks`, :mod:`jar_goods_looks`)."""
    shape = rec.get("drawing", {}).get("shape", "")
    if shape == "pouch":
        return pouch_looks.look(rec)
    own = jar_goods_looks.look(rec) if shape == "jar" else None
    return own or LOOKS.get((rec.get("product_type", ""), shape))


def params(rec: dict) -> dict[str, str]:
    """The look as a drawing param; nothing for any other category."""
    own = look(rec)
    if rec.get("drawing", {}).get("shape") == "jar" and own in jar_goods_looks.LEVEL:
        return {"look": own} | jar_goods_looks.params(rec)
    return {"look": own} if own else {}


def drawing(params: dict | None) -> Any:
    """The drawing of the look ``params`` names, or None where it names none."""
    own = (params or {}).get("look")
    if not own:
        return None
    # deferred: these draw with the kit, which imports this module
    from synthetic_ecommerce_data.domains.retail import (
        kit_textured,
        kit_textured_gifts,
        kit_textured_shoes,
    )

    drawings = kit_textured.DRAWINGS | kit_textured_shoes.DRAWINGS | kit_textured_gifts.DRAWINGS
    return (drawings | jar_goods_looks.drawings() | pouch_looks.drawings())[own]
