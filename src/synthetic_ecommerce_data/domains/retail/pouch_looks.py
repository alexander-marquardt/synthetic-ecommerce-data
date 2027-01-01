"""Which drawing each product sold in the ``pouch`` shape gets (gen#1194).

Nine product types are sold in the one shape, and one type can hold unlike things: its Travel Cases
are a laptop sleeve, a card holder and a passport pouch among others. So the look is read from the
product's type and, within the type, from the words of its title. A derived style keeps the title of
the template it came from after its brand and range, so it keeps the look too. The last row of each
type names no word: it is the drawing of any other product of that type.

:func:`textured_looks.look` asks here for a pouch, and draws what :func:`drawings` holds. A type not
in :data:`LOOKS` keeps the flat pouch of :mod:`kit_round4`.
"""

from __future__ import annotations

from typing import Any

#: Product type -> its (words of the title, look) rows, read in order.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Dish Soap": (("", "salt bag"),),
    "Foot Cream": (("", "peel socks"),),
    "Gift Set": (("Velvet", "velvet set"), ("Summer", "beach set"), ("", "glow set")),
    "Hospital Bag": (("", "hospital kit"),),
    "Make-Up Bag": (
        ("Quilted", "quilted"),
        ("Lipstick", "lipstick case"),
        ("Brush", "brush bag"),
        ("", "make-up"),
    ),
    "Travel Cases": (
        ("White Bra", "bra case"),
        ("Bra Travel", "bra case, flat"),
        ("Gift Card", "gift card case"),
        ("Memory Card", "memory wallet"),
        ("Card Holder", "card case"),
        ("Computer Sleeve", "laptop sleeve"),
        ("Embroidered", "nightwear case"),
        ("Passport", "passport pouch"),
        ("Cosmetic", "cosmetic case"),
        ("", "organizer"),
    ),
    "Travel Set": (("", "travel minis"),),
    "Waist Bags": (
        ("Belt Bag", "belt pouch"),
        ("Armband", "armband"),
        ("Running", "running pack"),
        ("Canvas", "canvas waist"),
        ("", "festival"),
    ),
    "Wash Bag": (("Waffle", "waffle"), ("", "gym wash")),
}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def tables() -> tuple[dict[str, Any], ...]:
    """Each kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_pouch_bags,
        kit_pouch_cases,
        kit_pouch_sets,
    )

    return (kit_pouch_bags.DRAWINGS, kit_pouch_sets.DRAWINGS, kit_pouch_cases.DRAWINGS)


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    return {name: draw for table in tables() for name, draw in table.items()}
