"""Which drawing each tray of food, festive bake and cup holder gets (gen#1195).

Cheese, meat, fish, ready meals, potatoes and a car cup holder were one black tray in the record's
color, and a panettone was the tiered cake of :mod:`kit`. They are unlike products, so the look is
read from the product type and from the words of the title: the cheese, the cut of meat, the fish,
the dish or the bake. The last row of a type names no word: it is the drawing of any other product
of that type.

:func:`textured_looks.look` asks here for the shapes of :data:`SHAPES`, and draws what
:func:`drawings` holds. A type not in :data:`LOOKS` keeps the shape's own drawing: a Meat
Alternative its flat tray, and a Cake its own look.
"""

from __future__ import annotations

from typing import Any

#: The shapes this module picks a look for.
SHAPES = frozenset({"tray", "steak_tray", "cake"})
#: Product type -> its (words of the title, look) rows, read in order.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Cheese": (
        ("Vegan Cheddar Style", "vegan block"),
        ("Red Leicester", "leicester block"),
        ("Wensleydale & Cranberry", "cranberry wedge"),
        ("Blue Stilton", "stilton wedge"),
        ("Smoked Applewood", "applewood block"),
        ("", "cheddar block"),
    ),
    "Meat": (
        ("Sirloin Steak", "sirloin"),
        ("Ribeye Steak", "ribeye"),
        ("Rump Steak", "rump"),
        ("Fillet Steak", "fillet"),
        ("Chuck Steak", "chuck"),
        ("T-Bone Steak", "t-bone"),
        ("Flank Steak", "flank"),
        ("Skirt Steak", "skirt"),
        ("Chicken Breast Fillets", "chicken breasts"),
        ("Chicken Thighs", "chicken thighs"),
        ("Pork Sausages", "sausages"),
        ("Smoked Bacon", "bacon"),
        ("", "mince"),
    ),
    "Fish": (
        ("Baked Cod Fillets", "baked cod"),
        ("Cod Loins", "cod loins"),
        ("Smoked Mackerel", "mackerel"),
        ("Haddock", "haddock"),
        ("", "salmon"),
    ),
    "Ready Meal": (
        ("Beef in Red Wine Casserole", "casserole"),
        ("Chickpea Dhal", "dhal"),
        ("Chicken Tikka Masala", "tikka"),
        ("Beef Lasagne", "lasagne"),
        ("Macaroni Cheese", "macaroni"),
        ("Thai Green Curry", "green curry"),
        ("Lemon Chicken", "lemon chicken"),
        ("", "chilli"),
    ),
    "Potatoes": (
        ("Jacket Potatoes", "jacket potatoes"),
        ("Baking Potatoes", "baking potatoes"),
        ("New Potatoes", "new potatoes"),
        ("", "maris pipers"),
    ),
    "Cup Holder": (("", "cup holder"),),
    "Festive Bake": (
        ("Christmas Pudding", "christmas pudding"),
        ("Cranberry & Orange Panettone", "cranberry panettone"),
        ("Lemon & Orange Panettone", "lemon panettone"),
        ("", "chocolate panettone"),
    ),
}
#: Look -> (an ingredient it shows, the look of a product whose ingredients do not list it).
WITHOUT = {"green curry": ("green beans", "plain green curry")}
#: The scale the smallest pack of each look is drawn at (:func:`pack_scale.factor`).
PACK_BOTTOMS = {name: 0.8 for rows in LOOKS.values() for _, name in rows}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    own = next((name for words, name in rows if words in rec.get("title", "")), None)
    shown, other = WITHOUT.get(own or "", ("", own))
    return own if shown in rec.get("ingredients", [shown]) else other


def params(rec: dict) -> dict[str, str]:
    """``trim``, the band of the brand's own color on the label of a pack that has one."""
    from synthetic_ecommerce_data.domains.retail import house_styles  # deferred: it reads the kit

    if not look(rec) or not rec["drawing"].get("label"):
        return {}
    return {"trim": house_styles.HOUSE_STYLES[rec["brand"]].color}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_cheese_packs,
        kit_festive_bakes,
        kit_fish_trays,
        kit_meal_trays,
        kit_meat_trays,
        kit_steak_trays,
        kit_tray_goods,
    )

    return (
        kit_cheese_packs.DRAWINGS
        | kit_meat_trays.DRAWINGS
        | kit_steak_trays.DRAWINGS
        | kit_fish_trays.DRAWINGS
        | kit_meal_trays.DRAWINGS
        | kit_tray_goods.DRAWINGS
        | kit_festive_bakes.DRAWINGS
    )
