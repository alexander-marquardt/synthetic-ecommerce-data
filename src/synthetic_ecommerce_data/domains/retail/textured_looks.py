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

from synthetic_ecommerce_data.domains.retail import light_figure_looks, pouch_looks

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
    ("Kitten Heels", "shoe"): "court-kitten",
    ("Block Heels", "shoe"): "court-block",
    ("Mules", "shoe"): "mule",
    ("Jelly Shoes", "shoe"): "jelly",
    ("Sandals", "shoe"): "sandal",
    ("Espadrilles", "shoe"): "espadrille",
    ("Clogs", "shoe"): "clog",
    ("Slippers", "shoe"): "slipper",
    ("Loafers", "shoe"): "loafer",
    ("School Shoes", "shoe"): "school",
    ("Gin", "bottle"): "gin",
    ("Mead", "bottle"): "mead",
    ("Olive Oil", "bottle"): "olive_oil",
    ("Rum", "bottle"): "rum",
    ("Sauce", "bottle"): "sauce",
    ("Tequila", "bottle"): "tequila",
    ("Vinegar", "bottle"): "vinegar",
    ("Vodka", "bottle"): "vodka",
    ("Whisky", "bottle"): "whisky",
    ("Belt", "belt"): "coil",
    ("Co-ord Set", "outfit_set"): "coord",
    ("Outfit Set", "outfit_set"): "outfit",
    ("Hanger", "hanger"): "hung",
    ("Gift Set", "gift_bag"): "filled",
    ("Eyeliner", "eyeliner"): "kohl",
    ("Mattress Protector", "mattress_protector"): "protector",
    ("Mattress Topper", "mattress_topper"): "foam",
    ("Bath Mat", "bath_mat"): "pile",
    ("Towel", "bath_towel"): "terry",
    ("Pillow", "bed_pillow"): "plump",
    ("Sheet Set", "sheet_set"): "folded_sheets",
    ("Throws", "draped_throw"): "draped",
}
#: look -> the words of a title that name the kind drawn, the first found winning (gen#1194). A
#: title that names none is drawn as the look's own default.
KINDS = {
    "coil": (("Brogue", "brogue"), ("Slim", "slim")),
    "coord": (("Boat Neck", "boat"), ("Slash Neck", "slash"), ("Tie Neck", "tie")),
    "hung": (
        ("Scarf", "scarf"), ("Tea Towel", "towel"), ("Shorts", "shorts"), ("Trousers", "trousers"),
        ("Dress", "velvet"), ("Shirt", "shirt"),
    ),
    "filled": (("Skincare", "skin"), ("Haircare", "hair")),
}  # fmt: skip
#: The scale the smallest size of a look is drawn at (:data:`size_ladder.BOTTOMS`, by look).
BOTTOMS = {
    "jersey": 0.86, "fleece": 0.86, "knit": 0.88, "leather": 0.86, "mesh": 0.86, "paper": 0.84,
    "coord": 0.86,
    "protector": 0.86,
    "foam": 0.86,
    "pile": 0.86,
    "terry": 0.86,
    "plump": 0.86,
    "folded_sheets": 0.86,
    "draped": 0.86,
    **dict.fromkeys(
        ("court-kitten", "court-block", "mule", "jelly", "sandal", "espadrille", "clog",
         "slipper", "loafer", "school"),
        0.86,
    ),
}  # fmt: skip
#: The scale the smallest pack of a look is drawn at (:func:`pack_scale.factor`, by look).
PACK_BOTTOMS = {
    "glass": 0.92,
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


def look(rec: dict) -> str | None:
    """The textured look ``rec`` is drawn with, if its category has one. A pouch's is its own
    product's (:mod:`pouch_looks`), and so is a night light's, a toy figure's or a toy vehicle's
    (:mod:`light_figure_looks`)."""
    shape = rec.get("drawing", {}).get("shape", "")
    if shape == "pouch":
        return pouch_looks.look(rec)
    return LOOKS.get((rec.get("product_type", ""), shape)) or light_figure_looks.look(rec)


def params(rec: dict) -> dict[str, str]:
    """The look as a drawing param, with the kind the title names (:data:`KINDS`), the count of a
    pack that draws each of its items (hangers), and a night light's power or a toy's material
    (:mod:`light_figure_looks`); nothing for any other category."""
    own = look(rec)
    if not own:
        return {}
    out = {"look": own}
    kind = next((k for word, k in KINDS.get(own, ()) if word in rec["title"]), None)
    if kind:
        out["kind"] = kind
    if own == "hung":
        from synthetic_ecommerce_data.domains.retail import pack_copies  # deferred: draws with kit

        out["nested"] = str(pack_copies.count(rec, {}))
    return out | light_figure_looks.params(rec)


def tables() -> tuple[dict[str, Any], ...]:
    """Every kit's look -> drawing table, which :func:`drawing` merges. No two may name a look
    alike, or the later one draws both (``test_no_two_kits_name_a_look_alike``)."""
    # deferred: these draw with the kit, which imports this module
    from synthetic_ecommerce_data.domains.retail import (
        kit_spirits_oils,
        kit_textured,
        kit_textured_bedding,
        kit_textured_gifts,
        kit_textured_outfits,
        kit_textured_pairs,
        kit_textured_shoes,
    )

    return (
        kit_textured.DRAWINGS,
        kit_textured_bedding.DRAWINGS,
        kit_textured_gifts.DRAWINGS,
        kit_textured_outfits.DRAWINGS,
        kit_textured_pairs.DRAWINGS,
        kit_textured_shoes.DRAWINGS,
        kit_spirits_oils.DRAWINGS,
        *light_figure_looks.tables(),
        *pouch_looks.tables(),
    )


def drawing(params: dict | None) -> Any:
    """The drawing of the look ``params`` names, or None where it names none."""
    own = (params or {}).get("look")
    if not own:
        return None
    return {name: draw for table in tables() for name, draw in table.items()}[own]
