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

from synthetic_ecommerce_data.domains.retail import pouch_looks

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
    ("Eyeliner", "eyeliner"): "kohl",
    ("Mattress Protector", "mattress_protector"): "quilted",
    ("Mattress Topper", "mattress_topper"): "foam",
    ("Bath Mat", "bath_mat"): "pile",
    ("Towel", "bath_towel"): "terry",
    ("Pillow", "bed_pillow"): "plump",
    ("Sheet Set", "sheet_set"): "folded_sheets",
    ("Throws", "draped_throw"): "draped",
    ("Curtains", "curtains"): "pleated",
    ("Shower Curtain", "shower_curtain"): "hung",
    ("Blind", "blind"): "fitted",
    ("Duvet", "duvet"): "lofted",
    ("Duvet Cover", "duvet"): "buttoned",
    ("Pillow", "pillow"): "paired",
    ("Pillowcase", "pillow"): "cased",
    ("Beach Towel", "beach_towel"): "rolled",
}
#: The scale the smallest size of a look is drawn at (:data:`size_ladder.BOTTOMS`, by look).
BOTTOMS = {
    "jersey": 0.86,
    "fleece": 0.86,
    "knit": 0.88,
    "leather": 0.86,
    "mesh": 0.86,
    "paper": 0.84,
    "quilted": 0.86,
    "foam": 0.86,
    "pile": 0.86,
    "terry": 0.86,
    "plump": 0.86,
    "folded_sheets": 0.86,
    "draped": 0.86,
    "pleated": 0.86,
    "hung": 0.86,
    "fitted": 0.86,
    "lofted": 0.86,
    "buttoned": 0.86,
    "cased": 0.86,
    "paired": 0.86,
    "rolled": 0.86,
}
#: The scale the smallest pack of a look is drawn at (:func:`pack_scale.factor`, by look).
PACK_BOTTOMS = {"glass": 0.92}


def look(rec: dict) -> str | None:
    """The textured look ``rec`` is drawn with, if its category has one. A pouch's is its own
    product's (:mod:`pouch_looks`)."""
    shape = rec.get("drawing", {}).get("shape", "")
    if shape == "pouch":
        return pouch_looks.look(rec)
    return LOOKS.get((rec.get("product_type", ""), shape))


def params(rec: dict) -> dict[str, str]:
    """The look as a drawing param; nothing for any other category."""
    own = look(rec)
    return {"look": own} if own else {}


def drawing(params: dict | None) -> Any:
    """The drawing of the look ``params`` names, or None where it names none."""
    own = (params or {}).get("look")
    if not own:
        return None
    # deferred: these draw with the kit, which imports this module
    from synthetic_ecommerce_data.domains.retail import (
        kit_textured,
        kit_textured_bedding,
        kit_textured_gifts,
        kit_textured_linens,
        kit_textured_shoes,
    )

    drawings = (
        kit_textured.DRAWINGS
        | kit_textured_bedding.DRAWINGS
        | kit_textured_gifts.DRAWINGS
        | kit_textured_linens.DRAWINGS
        | kit_textured_shoes.DRAWINGS
    )
    return (drawings | pouch_looks.drawings())[own]
