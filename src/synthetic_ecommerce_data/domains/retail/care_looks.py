"""Which drawing each body, bath, face and fragrance product in a bottle gets (gen#1196).

Eight product types shared two shapes, ``bottle`` and ``fragrance``. One type can be sold in unlike
packs: a hand wash comes in a pump bottle, a foamer, a refillable glass bottle or a refill with a
screw cap. So the look is read from the product's type and, within the type, from the words of its
title. A derived style keeps the title of the template it came from, so it keeps the look too. The
last row of each type names no word: it is the drawing of any other product of the type.

:func:`textured_looks.look` asks here for a category it does not name itself.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> its (words of the title, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Body Lotion", "bottle"): (
        ("SPF", "sun lotion"),
        ("Strawberries", "strawberry lotion"),
        ("Milk", "body milk"),
        ("", "coconut lotion"),
    ),
    ("Shower Gel", "bottle"): (("", "shower gel"),),
    ("Hand Wash", "bottle"): (
        ("Refill", "wash refill"),
        ("Foam", "wash foamer"),
        ("Rose & Geranium", "wash in glass"),
        ("", "wash pump"),
    ),
    ("Skin Tint", "bottle"): (("", "skin tint"),),
    ("Face Oil", "bottle"): (("", "face oil"),),
    ("Body Oil", "fragrance"): (("", "body oil"),),
    ("Perfume", "fragrance"): (("Eau de Toilette", "eau de toilette"), ("", "perfume")),
    ("Eau de Parfum", "fragrance"): (("", "black parfum"),),
}
#: The scale the smallest pack of a look is drawn at: lower for one that stands beside its carton,
#: which fills more of the area than a bottle alone.
PACK_BOTTOMS = {
    "body milk": 0.96,
    "shower gel": 0.96,
    "wash pump": 0.96,
    "skin tint": 0.92,
    "face oil": 0.92,
    "body oil": 0.92,
    "eau de toilette": 0.92,
    "perfume": 0.92,
}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    category = (rec.get("product_type", ""), rec.get("drawing", {}).get("shape", ""))
    rows = LOOKS.get(category, ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_care_bottles, kit_scent_bottles

    return kit_care_bottles.DRAWINGS | kit_scent_bottles.DRAWINGS
